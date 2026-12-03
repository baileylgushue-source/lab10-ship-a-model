import json
from pathlib import Path


def write_model_card(folder):
    folder = Path(folder)

    metadata = json.loads((folder / "metadata.json").read_text())

    settings = metadata["settings"]
    metrics = metadata["metrics"]
    baseline = metadata["baseline_metrics"]
    matrix = metrics["confusion_matrix"]

    lines = [
        "# StationWatch Model Card",
        "",
        "## Intended use",
        "Predict whether a bike station will run out of bikes "
        "within the next hour to support restocking decisions.",
        "",
        "## Model",
        f"- Version: {metadata['version']}",
        f"- Model type: {settings['model_type']}",
        f"- Settings: {settings}",
        "",
        "## Data",
        "The dataset contains 6,000 invented station-hour records.",
        "The data was split into 60% training, 20% validation and 20% testing.",
        f"- Training fingerprint: {metadata['data_fingerprint']}",
        "",
        "## Results",
        f"- Baseline validation F1: {baseline['f1']:.4f}",
        f"- Model validation F1: {metrics['f1']:.4f}",
        f"- Validation accuracy: {metrics['accuracy']:.4f}",
        f"- Validation precision: {metrics['precision']:.4f}",
        f"- Validation recall: {metrics['recall']:.4f}",
        f"- Validation ROC-AUC: {metrics['roc_auc']:.4f}",
        f"- Missed empty stations on validation: {matrix[1][0]}",
        f"- False alarms on validation: {matrix[0][1]}",
        "",
    ]

    test = metadata.get("test_metrics")

    if test is not None:
        lines.extend(
            [
                "The test rows were scored once after model selection.",
                f"- Test F1: {test['f1']:.4f}",
                f"- Test accuracy: {test['accuracy']:.4f}",
                f"- Test precision: {test['precision']:.4f}",
                f"- Test recall: {test['recall']:.4f}",
                f"- Test ROC-AUC: {test['roc_auc']:.4f}",
                f"- Test missed empty stations: {test['confusion_matrix'][1][0]}",
                f"- Test false alarms: {test['confusion_matrix'][0][1]}",
            ]
        )
    else:
        lines.append("This version was not evaluated on the test rows.")

    lines.extend(
        [
            "",
            "## Limits",
            "The model was trained on invented data, not real bike stations.",
            "It has not been tested on real station activity, "
            "unexpected disruptions or changing travel patterns.",
            "Predictions should support, not replace, the operations team's judgment.",
        ]
    )

    path = folder / "MODEL_CARD.md"
    path.write_text("\n".join(lines) + "\n")

    return path
