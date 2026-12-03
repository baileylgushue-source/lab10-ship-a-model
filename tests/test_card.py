import json
from pathlib import Path

from stationwatch.card import write_model_card


def test_model_card(tmp_path):
    source = Path("registry/v0002/metadata.json")
    metadata = json.loads(source.read_text())

    (tmp_path / "metadata.json").write_text(json.dumps(metadata))

    path = write_model_card(tmp_path)
    content = path.read_text()

    for heading in [
        "Intended use",
        "Model",
        "Data",
        "Results",
        "Limits",
    ]:
        assert f"## {heading}\n" in content

    assert "Baseline validation F1: 0.0000" in content
    assert "Model validation F1: 0.6500" in content
    assert "The test rows were scored once" in content
