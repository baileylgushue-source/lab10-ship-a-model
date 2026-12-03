import argparse
import json
from pathlib import Path

import pandas as pd

from stationwatch.config import load_config
from stationwatch.data import split_data
from stationwatch.tracking import read_runs
from stationwatch.train import train_baseline, train_model


def sweep():
    base = load_config("configs/base.yaml")
    split_seed = base.seed
    train, validation, _ = split_data(base)

    start = len(read_runs(base.runs_dir))

    train_baseline(base, train, validation, split_seed)

    for c in [1.0, 0.1, 10.0]:
        config = load_config("configs/base.yaml", {"C": c})
        train_model(config, train, validation, split_seed)

    for depth in [3, 6, 10]:
        config = load_config("configs/forest.yaml", {"max_depth": depth})
        train_model(config, train, validation, split_seed)

    for seed in [7, 21, 42]:
        for path, settings in [
            ("configs/base.yaml", {"C": 10.0}),
            ("configs/forest.yaml", {"max_depth": 6}),
        ]:
            config = load_config(path, {**settings, "seed": seed})
            train_model(config, train, validation, split_seed)

    rows = []

    for run in read_runs(base.runs_dir)[start:]:
        rows.append(
            {
                **run["settings"],
                "split_seed": run["split_seed"],
                "data_fingerprint": run["data_fingerprint"],
                "code_version": run["code_version"],
                **run["metrics"],
            }
        )

    results = pd.DataFrame(rows)

    Path("reports").mkdir(exist_ok=True)
    results.to_csv("reports/results.csv", index=False)

    metadata_path = Path(base.registry_dir) / "v0002" / "metadata.json"
    metadata = json.loads(metadata_path.read_text())

    final = {
        "version": metadata["version"],
        "settings": metadata["settings"],
        "split_seed": metadata["split_seed"],
        "data_fingerprint": metadata["data_fingerprint"],
        "validation_metrics": metadata["metrics"],
        "test_metrics": metadata["test_metrics"],
    }

    Path("reports/final.json").write_text(json.dumps(final, indent=2) + "\\n")

    print(results[["model_type", "seed", "C", "max_depth", "f1"]])
    print("Saved", len(results), "runs")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("sweep")

    for command in ["train", "config"]:
        options = commands.add_parser(command)
        options.add_argument("--config", default="configs/base.yaml")
        options.add_argument("--seed", type=int)
        options.add_argument("--model-type", choices=["logistic", "forest"])
        options.add_argument("--C", type=float)
        options.add_argument("--max-depth", type=int)
        options.add_argument("--threshold", type=float)
        options.add_argument("--runs-dir")
        options.add_argument("--registry-dir")

    args = parser.parse_args()

    try:
        if args.command == "sweep":
            sweep()
            return

        overrides = {
            key: value
            for key, value in vars(args).items()
            if key not in ("command", "config") and value is not None
        }

        config = load_config(args.config, overrides)

        if args.command == "config":
            print(config)
        elif args.command == "train":
            train, validation, _ = split_data(config)
            _, metrics = train_model(config, train, validation, config.seed)
            print(metrics)

    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
