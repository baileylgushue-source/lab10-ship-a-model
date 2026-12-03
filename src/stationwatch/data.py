import hashlib

import pandas as pd
from sklearn.model_selection import train_test_split

from bike_data import TARGET, make_station_hours
from stationwatch.config import Config


def split_data(config: Config):
    df = make_station_hours()

    train, remaining = train_test_split(
        df,
        test_size=0.4,
        random_state=config.seed,
        stratify=df[TARGET],
    )

    validation, test = train_test_split(
        remaining,
        test_size=0.5,
        random_state=config.seed,
        stratify=remaining[TARGET],
    )

    return train, validation, test


def data_fingerprint(train):
    hashed = pd.util.hash_pandas_object(train, index=True)
    return hashlib.sha256(hashed.values.tobytes()).hexdigest()
