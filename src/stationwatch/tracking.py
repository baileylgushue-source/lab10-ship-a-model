import json
import subprocess
from pathlib import Path


def code_version():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def log_run(run, runs_dir):
    folder = Path(runs_dir)
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / "runs.jsonl"

    with path.open("a") as file:
        file.write(json.dumps(run) + "\n")


def read_runs(runs_dir):
    path = Path(runs_dir) / "runs.jsonl"

    if not path.exists():
        return []

    with path.open() as file:
        return [json.loads(line) for line in file]


def best_run(runs_dir):
    runs = read_runs(runs_dir)

    if not runs:
        raise ValueError("No runs have been recorded")

    return max(runs, key=lambda run: run["metrics"]["f1"])
