import joblib
import pytest

from stationwatch.registry import load_model, save_model


def test_save_two_versions(tmp_path):
    first = save_model({"value": 1}, {}, tmp_path)
    second = save_model({"value": 2}, {}, tmp_path)

    assert first == "v0001"
    assert second == "v0002"

    model, metadata = load_model(tmp_path, "v0001")

    assert model == {"value": 1}
    assert metadata["version"] == "v0001"

    model, metadata = load_model(tmp_path, "latest")

    assert model == {"value": 2}
    assert metadata["version"] == "v0002"


def test_damaged_model(tmp_path):
    version = save_model({"value": 1}, {}, tmp_path)

    path = tmp_path / version / "model.joblib"
    joblib.dump({"value": 999}, path)

    with pytest.raises(ValueError, match="hash mismatch"):
        load_model(tmp_path, version)


def test_missing_version(tmp_path):
    save_model({"value": 1}, {}, tmp_path)

    with pytest.raises(ValueError, match="v9999.*v0001"):
        load_model(tmp_path, "v9999")
