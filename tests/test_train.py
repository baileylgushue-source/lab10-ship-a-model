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
