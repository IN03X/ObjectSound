"""Build the ObjectSound explorer for static hosting from the 256-band data."""

import argparse
import json
from pathlib import Path
import re
import shutil

import numpy as np

from viewer.serve import Dataset


VIEWER = Path(__file__).resolve().parent


def write_json(path, data):
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")


def build(data, output, repository):
    dataset = Dataset(data)
    output.mkdir()
    shutil.copytree(VIEWER / "assets", output / "assets")
    for name in ("style.css", "listen.mjs", "world.mjs", "static-data.mjs"):
        shutil.copyfile(VIEWER / name, output / name)
    script = (VIEWER / "explorer.mjs").read_text(encoding="utf-8")
    script, edits = re.subn(
        r"async function request\(name, query = \{\}\) \{.*?\n\}",
        "import {request} from './static-data.mjs';",
        script, flags=re.DOTALL,
    )
    if edits != 1:
        raise ValueError("Expected one measurement transport in the explorer.")
    (output / "explorer.mjs").write_text(script, encoding="utf-8")
    page = (VIEWER / "index.html").read_text(encoding="utf-8")
    page = page.replace("../README.md", repository)
    page = page.replace("../docs/benchmarks.md", repository + "/blob/main/docs/benchmarks.md")
    page = page.replace("</footer>", f' · <a href="{repository}/blob/main/docs/visualization.md#credits">'
                       "Audio credits</a></footer>")
    (output / "index.html").write_text(page, encoding="utf-8")

    index = dataset.index()
    total = 0
    for spec in index["configurations"]:
        config = spec["id"]
        field = dataset.field(config)
        directory = output / "data" / config
        directory.mkdir(parents=True)
        hz = field["centers_hz"].tolist()
        if hz != index.setdefault("frequency", hz):
            raise ValueError("The 256-band frequency grid differs between configurations.")
        angles = field["angles_deg"]
        incidences, group_by_row = np.unique(angles[:, :2], axis=0, return_inverse=True)
        groups = []
        for group, incident in enumerate(incidences):
            rows = np.flatnonzero(group_by_row == group)
            rows_and_angles = [[int(row), *angles[row, 2:].tolist()] for row in rows]
            groups.append(dict(incident=incident.tolist(), rows=rows_and_angles))
            spectra = field["y256"][rows].astype("<f4", copy=False)
            spectra.tofile(directory / f"{group}.f32")
            total += len(rows)
        write_json(directory / "index.json", groups)
    if total != index["pairs"]:
        raise ValueError("The static explorer does not cover all expected pairs.")
    write_json(output / "data/index.json", index)
    print(f"{len(index['configurations'])} configurations and {total} direction pairs exported.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("dataset"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", default="https://github.com/IN03X/ObjectSound")
    args = parser.parse_args()
    build(args.data_dir, args.output, args.repository.rstrip("/"))
