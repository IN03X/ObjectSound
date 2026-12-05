"""Command-line and Python entry points for ObjectSound."""

import argparse
import csv
import json
import sys

from reader.responses import read_response
from train.baseline import train_baseline
from viewer.serve import serve as view


__all__ = ["read_response", "train_baseline", "train_model", "view"]


def train_model(*args, **kwargs):
    """Train a representation and predictor from the benchmark matrix."""
    from train.matrix import train_model as fit_matrix_model

    return fit_matrix_model(*args, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data-dir", default="dataset", help="Downloaded dataset directory")

    read = commands.add_parser("read", parents=[common], help="Read one measured response as CSV")
    read.add_argument("configuration")
    read.add_argument("--incident", type=float, nargs=2, metavar=("ELEVATION", "AZIMUTH"), required=True)
    read.add_argument("--receiver", type=float, nargs=2, metavar=("ELEVATION", "AZIMUTH"), required=True)
    read.add_argument("--resolution", type=int, choices=(256, 2048), default=256)
    read.add_argument("--measurement-id", help="Select a measurement when multiple rows share the direction pair")

    train = commands.add_parser("train", parents=[common], help="Train and evaluate ExtraTrees-PCA")
    train.add_argument("configuration")
    train.add_argument("--task", default="sparse20", choices=["heldincident", "heldreceiver", "sparse10", "sparse20", "sparse40"])
    train.add_argument("--fold", default=0, type=int, choices=range(3))
    train.add_argument("--representation", choices=("raw", "pca", "dct", "kernel-pca"))
    train.add_argument("--predictor", choices=("extra-trees", "random-forest", "catboost", "kernel-ridge"))
    train.add_argument("--catboost-device", choices=("CPU", "GPU"), default="CPU")

    explorer = commands.add_parser("view", parents=[common], help="Start the local 3D explorer")
    explorer.add_argument("--port", default=8059, type=int)
    args = parser.parse_args()

    try:
        if args.command == "read":
            hz, db = read_response(
                args.configuration, incident=args.incident, receiver=args.receiver,
                data_dir=args.data_dir, resolution=args.resolution, measurement_id=args.measurement_id,
            )
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(("frequency_hz", "response_db"))
            writer.writerows(zip(hz.tolist(), db.tolist()))
        elif args.command == "train":
            options = dict(task=args.task, fold=args.fold, data_dir=args.data_dir)
            if args.representation or args.predictor:
                result = train_model(
                    args.configuration, **options, representation=args.representation or "pca",
                    predictor=args.predictor or "extra-trees", catboost_device=args.catboost_device,
                )
            else:
                result = train_baseline(args.configuration, **options)
            print(json.dumps(result, indent=2))
        else:
            view(args.data_dir, args.port)
    except (FileNotFoundError, ValueError) as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
