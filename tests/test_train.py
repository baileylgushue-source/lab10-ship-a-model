import pytest

from stationwatch.config import Config
from stationwatch.data import split_data
from stationwatch.train import train_model


@pytest.mark.parametrize("model_type", ["logistic", "forest"])
def test_reproducibility(tmp_path, model_type):
    config = Config(
        model_type=model_type,
        seed=42,
        runs_dir=str(tmp_path),
    )

    train, validation, _ = split_data(config)

    _, metrics1 = train_model(config, train, validation)
    _, metrics2 = train_model(config, train, validation)

    assert metrics1 == metrics2


def test_model_beats_baseline(tmp_path):
    from stationwatch.train import train_baseline

    config = Config(
        model_type="logistic",
        C=10.0,
        seed=42,
        runs_dir=str(tmp_path),
    )

    train, validation, _ = split_data(config)

    _, baseline = train_baseline(config, train, validation)
    _, metrics = train_model(config, train, validation)

    assert metrics["f1"] > baseline["f1"]
