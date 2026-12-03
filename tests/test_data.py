from stationwatch.config import Config
from stationwatch.data import data_fingerprint, split_data


def test_split_sizes():
    train, validation, test = split_data(Config())

    assert len(train) == 3600
    assert len(validation) == 1200
    assert len(test) == 1200


def test_no_overlap():
    train, validation, test = split_data(Config())

    assert set(train.index).isdisjoint(validation.index)
    assert set(train.index).isdisjoint(test.index)
    assert set(validation.index).isdisjoint(test.index)


def test_same_seed_fingerprint():
    train1, _, _ = split_data(Config(seed=42))
    train2, _, _ = split_data(Config(seed=42))

    assert data_fingerprint(train1) == data_fingerprint(train2)


def test_different_seed_fingerprint():
    train1, _, _ = split_data(Config(seed=42))
    train2, _, _ = split_data(Config(seed=7))

    assert data_fingerprint(train1) != data_fingerprint(train2)
