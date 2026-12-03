import math
import os

import gradio as gr
import pandas as pd

from bike_data import FEATURES
from stationwatch.registry import load_model


def predict(
    model,
    metadata,
    hour,
    weekday,
    temp_c,
    rain_mm,
    capacity,
    bikes_now,
    event_nearby,
    minutes_since_restock,
):
    values = [
        hour,
        weekday,
        temp_c,
        rain_mm,
        capacity,
        bikes_now,
        event_nearby,
        minutes_since_restock,
    ]

    for name, value in zip(FEATURES, values, strict=True):
        if value is None:
            return f"Error: {name} is required."

        if not math.isfinite(value):
            return f"Error: {name} must be a valid number."

    if not 5 <= hour <= 22 or hour != int(hour):
        return "Error: Hour must be a whole number from 5 to 22."

    if weekday not in range(7):
        return "Error: Weekday must be between 0 and 6."

    if rain_mm < 0:
        return "Error: Rainfall cannot be negative."

    if capacity not in [15, 19, 23, 27, 35]:
        return "Error: Invalid station capacity."

    if not 0 <= bikes_now <= capacity or bikes_now != int(bikes_now):
        return "Error: Bikes available must be a whole number within capacity."

    if event_nearby not in [0, 1]:
        return "Error: Event nearby must be 0 or 1."

    if not 0 <= minutes_since_restock <= 719 or minutes_since_restock != int(
        minutes_since_restock
    ):
        return "Error: Minutes since restock must be between 0 and 719."

    row = pd.DataFrame([values], columns=FEATURES)

    probability = float(model.predict_proba(row)[0, 1])
    threshold = metadata["settings"]["threshold"]

    if probability >= threshold:
        warning = "Warning: Station may run out of bikes."
    else:
        warning = "No warning: Station is less likely to run out of bikes."

    return (
        f"Chance of running empty: {probability:.2%}\n"
        f"{warning}\n"
        f"Model version: {metadata['version']}"
    )


def main():
    root = os.environ.get("MODEL_ROOT", "registry")
    version = os.environ.get("MODEL_VERSION", "latest")

    try:
        model, metadata = load_model(root, version)
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(
            f"Error: Cannot load model version {version}: {error}"
        ) from None

    print(f"StationWatch started with model {metadata['version']}", flush=True)

    def predict_station(*values):
        return predict(model, metadata, *values)

    app = gr.Interface(
        fn=predict_station,
        inputs=[
            gr.Number(label="Hour (5-22)", value=8),
            gr.Number(label="Weekday (0=Monday, 6=Sunday)", value=0),
            gr.Number(label="Temperature (Celsius)", value=20),
            gr.Number(label="Rainfall (mm)", value=0),
            gr.Number(label="Station capacity", value=23),
            gr.Number(label="Bikes currently available", value=3),
            gr.Number(label="Event nearby (0=No, 1=Yes)", value=1),
            gr.Number(label="Minutes since restock", value=360),
        ],
        outputs=gr.Textbox(label="Prediction"),
        title="StationWatch",
        description=(
            "Estimate the chance that a bike station will run out "
            "of bikes during the next hour."
        ),
    )

    app.launch(server_port=7860)


if __name__ == "__main__":
    main()
