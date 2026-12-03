import os
from dataclasses import dataclass, fields

import yaml


@dataclass(frozen=True)
class Config:
    seed: int = 42
    model_type: str = "logistic"
    C: float = 1.0
    max_depth: int = 6
    threshold: float = 0.5
    runs_dir: str = "runs"
    registry_dir: str = "registry"

    def __post_init__(self):
        if type(self.seed) is not int or not 0 <= self.seed < 2**32:
            raise ValueError("seed must be a valid non-negative integer")

        if self.model_type not in ("logistic", "forest"):
            raise ValueError("model_type must be logistic or forest")

        if type(self.C) not in (int, float) or not 0 < self.C < float("inf"):
            raise ValueError("C must be a positive finite number")

        if type(self.max_depth) is not int or self.max_depth < 1:
            raise ValueError("max_depth must be a positive integer")

        if type(self.threshold) not in (int, float) or not 0 < self.threshold < 1:
            raise ValueError("threshold must be between 0 and 1")

        for name in ("runs_dir", "registry_dir"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty folder name")


def load_config(path=None, overrides=None):
    settings = {}
    allowed = {field.name for field in fields(Config)}

    def update(values):
        for key, value in values.items():
            if key not in allowed:
                raise ValueError(f"Unknown setting: {key}")
            settings[key] = value

    if path is not None:
        with open(path) as file:
            values = yaml.safe_load(file)
        if not isinstance(values, dict):
            raise ValueError("YAML configuration must contain settings")
        update(values)

    env_names = {name.upper(): name for name in allowed}

    for key, value in os.environ.items():
        if key.startswith("STATIONWATCH_"):
            name = key.removeprefix("STATIONWATCH_")

            if name not in env_names:
                raise ValueError(f"Unknown setting: {key}")

            update({env_names[name]: yaml.safe_load(value)})

    if overrides is not None:
        update(overrides)

    return Config(**settings)
