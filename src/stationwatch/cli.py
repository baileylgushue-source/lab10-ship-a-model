import argparse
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

    print(results[["model_type", "seed", "C", "max_depth", "f1"]])
    print("Saved", len(results), "runs")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["sweep"])
    args = parser.parse_args()

    if args.command == "sweep":
        sweep()


if __name__ == "__main__":
    main()
