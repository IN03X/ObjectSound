"""Serve the ObjectSound preview from an existing verified completion package."""

import argparse
import csv
from functools import lru_cache
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import numpy as np

from reader.responses import _load_field, _response_directory


ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    'absorbing-cotton': 'Absorber panel', 'cube': 'PLA cube', 'ironboard': 'Steel plate',
    'ironsphere_d200': 'Steel sphere · 200 mm', 'ironsphere_d360': 'Steel sphere · 360 mm',
    'paperbox': 'Rectangular cardboard box', 'paperbox_triangle': 'Triangular cardboard box',
}


class Dataset:
    def __init__(self, root):
        root = _response_directory(root)
        self.root = root
        self.manifest = json.loads((root / 'release_manifest.json').read_text(encoding='utf-8'))
        self.configs = {e['configuration_id']: e for e in self.manifest['configurations']}
        with (root / 'configuration_coverage.csv').open(encoding='utf-8', newline='') as stream:
            self.coverage = {r['configuration_id']: r for r in csv.DictReader(stream)}

    @lru_cache(maxsize=2)
    def field(self, config):
        if config not in self.configs:
            raise ValueError('Unknown configuration')
        return _load_field(self.root, config)

    def index(self):
        return dict(configurations=[
            dict(id=key, name=NAMES[item['physical_object_id']], distance=item['distance_m'], pairs=item['pairs'],
                 accepted=int(self.coverage[key]['accepted_matched_rows']),
                 incidents=int(self.coverage[key]['nominal_physical_incident_directions']))
            for key, item in self.configs.items()
        ], pairs=self.manifest['exported_pairs'], accepted=self.manifest['accepted_matched_rows'])

    def incidences(self, config):
        field = self.field(config)
        return np.unique(field['angles_deg'][field['valid_mask'], :2], axis=0).tolist()

    def receivers(self, config, elevation, azimuth, frequency):
        field = self.field(config)
        angles = field['angles_deg']
        rows = np.flatnonzero(field['valid_mask'] & (angles[:, 0] == elevation) & (angles[:, 1] == azimuth))
        if not len(rows):
            raise ValueError('This incident direction has no measured response')
        centers = field['centers_hz']
        band = int(np.argmin(np.abs(np.log(centers / frequency))))
        return dict(frequency=float(centers[band]), source=field['inc_xyz'][rows[0]].tolist(), points=[
            dict(row=int(i), xyz=field['out_xyz'][i].tolist(), angle=angles[i, 2:].tolist(),
                 db=float(field['y256'][i, band])) for i in rows
        ])

    def response(self, config, row):
        field = self.field(config)
        if not 0 <= row < len(field['row_index']) or not field['valid_mask'][row]:
            raise ValueError('Unknown response')
        return dict(hz=field['centers_hz'].tolist(), db=field['y256'][row].tolist(),
                    angle=field['angles_deg'][row].tolist(), id=str(field['row_uid'][row]))


def handler(dataset):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args):
            super().__init__(*args, directory=str(ROOT))

        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == '/':
                self.send_response(HTTPStatus.FOUND)
                self.send_header('Location', '/viewer/')
                self.end_headers()
                return
            if not url.path.startswith('/api/'):
                return super().do_GET()
            query = parse_qs(url.query)

            def key(name):
                return query[name][0]

            try:
                if url.path == '/api/configurations':
                    payload = dataset.index()
                elif url.path == '/api/incidences':
                    payload = dataset.incidences(key('config'))
                elif url.path == '/api/receivers':
                    hz = float(key('hz'))
                    if not 100 <= hz <= 20000:
                        raise ValueError('Frequency outside preview range')
                    payload = dataset.receivers(key('config'), float(key('el')), float(key('az')), hz)
                elif url.path == '/api/response':
                    payload = dataset.response(key('config'), int(key('row')))
                else:
                    return self.send_error(HTTPStatus.NOT_FOUND)
            except (KeyError, ValueError):
                return self.send_error(HTTPStatus.BAD_REQUEST, 'Unknown data selection')
            body = json.dumps(payload, allow_nan=False, separators=(',', ':')).encode('utf-8')
            self.send_response(HTTPStatus.OK)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def serve(data_dir='dataset', port=8059):
    """Start the local 3D explorer with a downloaded 256-band package."""
    with ThreadingHTTPServer(('127.0.0.1', port), handler(Dataset(data_dir))) as server:
        print(f'ObjectSound preview at http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True, help='Existing physical completion release directory')
    parser.add_argument('--port', type=int, default=8059)
    args = parser.parse_args()
    serve(args.data, args.port)
