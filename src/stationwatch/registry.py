import hashlib
import json
from importlib.metadata import version as library_version
from pathlib import Path

import joblib


def model_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def available_versions(root):
    root = Path(root)

    return sorted(
        folder.name
        for folder in root.glob("v[0-9]*")
        if folder.is_dir() and folder.name[1:].isdigit()
    )


def save_model(model, metadata, root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)

    versions = available_versions(root)

    number = (
        max(
            (int(version[1:]) for version in versions),
            default=0,
        )
        + 1
    )

    version = f"v{number:04d}"
    folder = root / version
    folder.mkdir(exist_ok=False)

    path = folder / "model.joblib"
    joblib.dump(model, path)

    metadata = {
        **metadata,
        "version": version,
        "library_versions": {
            name: library_version(name)
            for name in (
                "numpy",
                "pandas",
                "scikit-learn",
                "joblib",
                "PyYAML",
                "gradio",
            )
        },
        "model_hash": model_hash(path),
    }

    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2))

    return version


def load_model(root, version="latest"):
    versions = available_versions(root)

    if version == "latest" and versions:
        version = versions[-1]

    if version not in versions:
        raise ValueError(
            f"Version {version} not found. "
            f"Available versions: {', '.join(versions) or 'none'}"
        )

    folder = Path(root) / version

    metadata = json.loads((folder / "metadata.json").read_text())

    path = folder / "model.joblib"

    if model_hash(path) != metadata["model_hash"]:
        raise ValueError(f"Model hash mismatch for {version}")

    return joblib.load(path), metadata
