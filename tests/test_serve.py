import pytest

from stationwatch.registry import load_model
from stationwatch.serve import main, predict


def test_valid_prediction():
    model, metadata = load_model("registry", "v0002")

    result = predict(model, metadata, 8, 0, 20, 0, 23, 3, 1, 360)

    assert "Chance of running empty:" in result
    assert "Model version: v0002" in result


def test_invalid_bike_count():
    result = predict(None, None, 8, 0, 20, 0, 23, 300, 1, 360)

    assert result.startswith("Error:")


def test_missing_model_version(monkeypatch):
    monkeypatch.setenv("MODEL_ROOT", "registry")
    monkeypatch.setenv("MODEL_VERSION", "v9999")

    with pytest.raises(SystemExit, match="Cannot load model"):
        main()


def test_missing_input():
    result = predict(None, None, 8, 0, 20, 0, 23, None, 1, 360)

    assert result == "Error: bikes_now is required."
