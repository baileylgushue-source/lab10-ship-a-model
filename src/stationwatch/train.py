from dataclasses import asdict

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from bike_data import FEATURES, TARGET
from stationwatch.data import data_fingerprint
from stationwatch.tracking import code_version, log_run


def build_model(config):
    if config.model_type == "logistic":
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    LogisticRegression(
                        C=config.C,
                        random_state=config.seed,
                        max_iter=1000,
                    ),
                ),
            ]
        )

    return RandomForestClassifier(
        max_depth=config.max_depth,
        random_state=config.seed,
    )


def evaluate(model, data, threshold):
    X = data[FEATURES]
    y = data[TARGET]

    probabilities = model.predict_proba(X)[:, 1]
    predictions = (probabilities >= threshold).astype(int)

    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "precision": float(precision_score(y, predictions, zero_division=0)),
        "recall": float(recall_score(y, predictions, zero_division=0)),
        "f1": float(f1_score(y, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, probabilities)),
        "confusion_matrix": confusion_matrix(y, predictions, labels=[0, 1]).tolist(),
    }


def train_baseline(config, train, validation, split_seed=None):
    model = DummyClassifier(strategy="most_frequent")
    model.fit(train[FEATURES], train[TARGET])

    metrics = evaluate(model, validation, config.threshold)

    settings = asdict(config)
    settings["model_type"] = "baseline"

    log_run(
        {
            "settings": settings,
            "split_seed": config.seed if split_seed is None else split_seed,
            "data_fingerprint": data_fingerprint(train),
            "code_version": code_version(),
            "metrics": metrics,
        },
        config.runs_dir,
    )

    return model, metrics


def train_model(config, train, validation, split_seed=None):
    model = build_model(config)
    model.fit(train[FEATURES], train[TARGET])

    metrics = evaluate(model, validation, config.threshold)

    log_run(
        {
            "settings": asdict(config),
            "split_seed": config.seed if split_seed is None else split_seed,
            "data_fingerprint": data_fingerprint(train),
            "code_version": code_version(),
            "metrics": metrics,
        },
        config.runs_dir,
    )

    return model, metrics
