"""Read measured ObjectSound responses."""

import hashlib
import json
from pathlib import Path

import numpy as np


__all__ = ["read_response"]

_SCHEMAS = {
    256: "physical-formal256-completion-subset-v1",
    2048: "objectsound-responses-2048-v1",
}


def read_response(configuration, *, incident, receiver, data_dir="dataset",
                  resolution=256, measurement_id=None):
    """Return frequency in Hz and magnitude response in dB for one measured pair.

    Directions are entered as (elevation, azimuth), in degrees. Use
    resolution=2048 for the full measurements and a measurement_id to select
    among repeated measurements of the same physical direction pair.
    """
    if resolution == 256:
        field = _load_field(data_dir, configuration)
        frequency, responses = field["centers_hz"], field["y256"]
    elif resolution == 2048:
        field = _load_native_field(data_dir, configuration)
        frequency, responses = field["frequency_hz"], field["delta_db"]
    else:
        raise ValueError("Resolution must be 256 or 2048.")
    coordinates = np.asarray((incident, receiver), dtype=np.float64)
    if coordinates.shape != (2, 2) or not np.isfinite(coordinates).all():
        raise ValueError("Enter each direction as a finite elevation and azimuth.")
    coordinates = coordinates.ravel()
    coordinates[1::2] %= 360
    coordinates[1::2][np.abs(coordinates[::2]) == 90.0] = 0
    matches = (field["angles_deg"] == coordinates).all(axis=1)
    if measurement_id is not None:
        matches &= field["object_case_id"] == measurement_id
    rows = np.flatnonzero(matches)
    if len(rows) == 0:
        raise ValueError(f"No measurement matches this query in the {resolution} spectrum.")
    if len(rows) > 1:
        ids = ", ".join(field["object_case_id"][rows])
        raise ValueError(f"Multiple measurements match. Choose a measurement_id from {ids}.")
    return frequency, responses[rows[0]]


def _digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def _direction_keys(elevation, azimuth):
    azimuth = np.mod(azimuth, 360.).copy()
    azimuth[np.isclose(np.abs(elevation), 90., atol=1e-9)] = 0.
    return np.array([f'{e:.8f}|{a:.8f}' for e, a in zip(elevation, azimuth)])


def _locate_manifest(root, resolution):
    """Locate the requested manifest from the download root or a package directory."""
    root = Path(root).resolve()
    directories = [root / f"responses_{resolution}", root]
    if resolution == 256:
        directories.append(root / "completion")
    for directory in directories:
        path = directory / "release_manifest.json"
        if path.is_file():
            manifest = json.loads(path.read_text(encoding="utf-8"))
            if manifest["schema_version"] == _SCHEMAS[resolution]:
                return directory, manifest
    raise FileNotFoundError(f"No {resolution} response manifest under {root}.")


def _response_directory(root):
    return _locate_manifest(root, 256)[0]


def _read_configuration(root, configuration_id, resolution):
    root, manifest = _locate_manifest(root, resolution)
    entries = [e for e in manifest['configurations'] if e['configuration_id'] == configuration_id]
    if len(entries) != 1:
        raise ValueError('Unknown or ambiguous configuration')
    entry = entries[0]
    path = (root/entry['field_path']).resolve()
    if not path.is_relative_to(root) or _digest(path) != entry['field_sha256']:
        raise ValueError('Invalid field path or checksum')
    with np.load(path, allow_pickle=False) as archive:
        field = {k: archive[k] for k in archive.files}
    if field['representation'].item() != _SCHEMAS[resolution] or field['configuration_id'].item() != configuration_id:
        raise ValueError('Representation/configuration mismatch')
    return entry, field


def _load_native_field(root, configuration_id):
    entry, field = _read_configuration(root, configuration_id, 2048)
    n = entry["measurement_rows"]
    for name, shape, dtype in (
        ("frequency_hz", (2048,), np.float32),
        ("delta_db", (n, 2048), np.float32),
        ("angles_deg", (n, 4), np.float64),
        ("recorded_R_deg", (n,), np.float64),
        ("recorded_B_deg", (n,), np.float64),
        ("eligible_256", (n,), np.bool_),
    ):
        values = field[name]
        if values.shape != shape or values.dtype != dtype or not np.isfinite(values).all():
            raise ValueError("Invalid native response array: " + name)
    for name in ("object_case_id", "empty_case_id"):
        if field[name].shape != (n,) or field[name].dtype.kind != "U":
            raise ValueError("Invalid native measurement identity: " + name)
    return field


def _load_field(root, configuration_id):
    """Hash-check and load one 256-band configuration."""
    entry, field = _read_configuration(root, configuration_id, 256)
    n = entry['pairs']
    shapes = {'y256': (n,256), 'centers_hz': (256,), 'frequency_hz': (2048,),
              'angles_deg': (n,4), 'recorded_angles_deg': (n,4), 'inc_xyz': (n,3), 'out_xyz': (n,3),
              'recorded_R_deg': (n,), 'recorded_B_deg': (n,), 'row_index': (n,), 'valid_mask': (n,)}
    for name, shape in shapes.items():
        if field[name].shape != shape or not np.isfinite(field[name]).all():
            raise ValueError('Invalid shape/values: '+name)
    for name in ['y256','centers_hz','frequency_hz']:
        if field[name].dtype != np.float32:
            raise ValueError('Expected frozen float32 '+name)
    for name in ['angles_deg','recorded_angles_deg','recorded_R_deg','recorded_B_deg','inc_xyz','out_xyz']:
        if field[name].dtype != np.float64:
            raise ValueError('Expected float64 '+name)
    if field['row_index'].dtype != np.int64 or not np.array_equal(field['row_index'],np.arange(n)):
        raise ValueError('Row order/type mismatch')
    if field['valid_mask'].dtype != np.bool_ or not field['valid_mask'].all():
        raise ValueError('Unexpected ineligible row')
    identities = ['row_uid','physical_pair_key','inc_physical_key','out_physical_key',
                  'legacy_control_pair_key','legacy_inc_control_key','legacy_out_control_key','object_case_id','empty_case_id']
    for name in identities:
        if field[name].shape != (n,) or field[name].dtype.kind != 'U':
            raise ValueError('Expected Unicode identity '+name)
    expected_uid = np.array([f'{configuration_id}:{i}' for i in range(n)])
    if not np.array_equal(expected_uid,field['row_uid']):
        raise ValueError('Stable row identity mismatch')
    if len(set(field['physical_pair_key'])) != n or len(set(field['object_case_id'])) != n:
        raise ValueError('Duplicate pair or case')
    R,B = field['recorded_R_deg'],field['recorded_B_deg']
    recorded = field['recorded_angles_deg']
    angles = field['angles_deg']
    expected = np.column_stack((recorded[:,0],R%360,recorded[:,2],(B+R)%360))
    if not np.array_equal(recorded[:,1],R) or not np.array_equal(recorded[:,3],B) or not np.array_equal(angles,expected):
        raise ValueError('Recorded-to-physical angle mismatch')
    for prefix, cols in [('inc',(0,1)),('out',(2,3))]:
        e,a = np.deg2rad(angles[:,cols[0]]),np.deg2rad(angles[:,cols[1]])
        xyz = np.column_stack((np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)))
        if not np.allclose(xyz,field[prefix+'_xyz'],rtol=0,atol=2e-14):
            raise ValueError('XYZ mapping mismatch')
        if not np.array_equal(_direction_keys(angles[:,cols[0]],angles[:,cols[1]]),field[prefix+'_physical_key']):
            raise ValueError('Direction key mismatch')
    pair = np.array([i+'>'+o for i,o in zip(field['inc_physical_key'],field['out_physical_key'])])
    if not np.array_equal(pair,field['physical_pair_key']):
        raise ValueError('Physical pair composition mismatch')
    expected_centers = np.exp(np.log(field['frequency_hz'].astype(np.float64).reshape(256,8)).mean(axis=1)).astype(np.float32)
    if not np.array_equal(expected_centers,field['centers_hz']):
        raise ValueError('Frozen center identity mismatch')
    for name, expected_sha in entry['unchanged_array_sha256'].items():
        if hashlib.sha256(field[name].tobytes()).hexdigest() != expected_sha:
            raise ValueError('Frozen array checksum mismatch: '+name)
    return field
