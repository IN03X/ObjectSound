# ObjectSound data

| Download folder | Contents |
| --- | --- |
| `responses_2048/` | 88,258 processed magnitude responses at 2,048 frequency points |
| `responses_256/` | 256-band responses for 76,835 benchmark direction pairs |

Both folders store one NPZ per object configuration. A response is the change in received magnitude in dB relative to a matched measurement without the object.

- In `responses_2048/data/fields2048/`, `delta_db` stores the spectra on the `frequency_hz` grid. `angles_deg` stores incident elevation and azimuth followed by receiver elevation and azimuth. `object_case_id` and `empty_case_id` identify the paired measurements. `recorded_R_deg` and `recorded_B_deg` preserve the recorded turntable angles.
- In `responses_256/data/fields256/`, `y256` stores the benchmark spectra on the `centers_hz` grid. Each band averages the power ratios of eight adjacent frequency points before conversion to dB. `data/rows/` provides optional CSVs for inspecting the benchmark rows.

The full package retains all accepted recordings at the 90° receiver pole. These recordings share a physical direction and keep separate measurement IDs. The benchmark excludes duplicate-pole groups, and `eligible_256` in the full package marks the rows it uses. Match the packages by `object_case_id`.

Use `resolution=2048` with `read_response()` to read the full spectrum. If an angle query matches multiple recordings, the reader lists the corresponding IDs. Pass one as `measurement_id` to select it. The CLI accepts `--resolution 2048` and `--measurement-id`.

`train/benchmark-splits.npz` stores the train, validation, and test indices and baseline settings for each benchmark split. The indices select rows from the corresponding response NPZ in `responses_256/`.

[Measurement coverage](coverage.md)
