import pytest

from stationwatch.config import Config, load_config


@pytest.mark.parametrize(
    "env_value, overrides, expected",
    [
        (None, {}, 10),
        ("20", {}, 20),
        ("20", {"seed": 30}, 30),
    ],
)
def test_config_precedence(tmp_path, monkeypatch, env_value, overrides, expected):
    path = tmp_path / "config.yaml"
    path.write_text("seed: 10\n")

    monkeypatch.delenv("STATIONWATCH_SEED", raising=False)

    if env_value is not None:
        monkeypatch.setenv("STATIONWATCH_SEED", env_value)

    config = load_config(path, overrides)
    assert config.seed == expected


def test_invalid_settings():
    with pytest.raises(ValueError, match="threshold"):
        Config(threshold=1.5)


def test_misspelled_setting(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("threshhold: 0.5\n")

    with pytest.raises(ValueError, match="Unknown setting"):
        load_config(path)
