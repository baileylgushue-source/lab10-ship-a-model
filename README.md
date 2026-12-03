# stationwatch: will this station run out of bikes?

Model card: [Version v0002](registry/v0002/MODEL_CARD.md)

Run: `MODEL_ROOT=registry MODEL_VERSION=v0002 python -m stationwatch.serve`

## What it does

StationWatch predicts the chance that a bike station will run
out of bikes within the next hour. This can help the operations
team decide which stations may need more bikes.

## How to run it

Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate lab10-ship-a-model
```

Run the experiments:

```bash
python -m stationwatch.cli sweep
```

Start the application:

```bash
MODEL_ROOT=registry MODEL_VERSION=v0002 python -m stationwatch.serve
```

Open http://127.0.0.1:7860 in your browser.

Run the tests:

```bash
python -m pytest
```

All commands should be run from the main project folder.

## Configuration

The settings are kept separate from the model code so they can
be changed without rewriting the code.

Settings are applied in this order:

1. Default settings
2. YAML configuration file
3. Environment variables
4. Command-line overrides

Command-line settings have the highest priority.

The .env.example file shows which environment variables can
be used. It does not contain any passwords or secret information.

## Data and split

The dataset contains 6,000 invented bike station records.

The data was divided into three groups:

- Training: 3,600 records (60%)
- Validation: 1,200 records (20%)
- Testing: 1,200 records (20%)

The training data was used to teach the models. The validation
data was used to compare the models and choose which one to use.
The test data was used once after the final model was chosen.

The data split used seed 42. A fingerprint was also recorded
to help confirm that the same training data was being used.

## Experiments

I compared a baseline, logistic regression and random forest.

The baseline always predicted the most common answer.
I used F1 to compare the models because accuracy alone
does not show how well the model identifies empty stations.

| Model | Setting | Validation F1 |
| --- | --- | --- |
| Baseline | Most common answer | 0.0000 |
| Logistic regression | C = 0.1 | 0.6387 |
| Logistic regression | C = 1.0 | 0.6476 |
| Logistic regression | C = 10.0 | 0.6500 |
| Random forest | Depth = 3 | 0.4874 |
| Random forest | Depth = 6 | 0.6569 |
| Random forest | Depth = 10 | 0.6548 |

I also compared the models using three model seeds while
keeping the data split the same.

| Seed | Logistic regression | Random forest |
| --- | --- | --- |
| 7 | 0.6500 | 0.6618 |
| 21 | 0.6500 | 0.6403 |
| 42 | 0.6500 | 0.6569 |

Although the random forest achieved a slightly higher F1
score in some experiments, logistic regression produced
the same score across all three seeds.

I chose logistic regression with C = 10.0 because its
results were more consistent in these experiments.
| Model | Mean F1 | Minimum F1 | Maximum F1 |
| --- | --- | --- | --- |
| Logistic regression | 0.6500 | 0.6500 | 0.6500 |
| Random forest | 0.6530 | 0.6403 | 0.6618 |

The two models are effectively tied because their average
scores are very close. The logistic regression score also
falls within the range of the random forest scores.
I chose logistic regression because its results were more
consistent across the three seeds tested.

The final model achieved the following test results:

| Metric | Result |
| --- | --- |
| Accuracy | 85.58% |
| Precision | 76.33% |
| Recall | 61.92% |
| F1 | 0.6837 |
| ROC-AUC | 0.9147 |
| Missed empty stations | 115 |
| False alarms | 58 |

All 13 experiment runs are recorded in reports/results.csv.

## Versions

Two versions of the model are saved:

- v0001: Logistic regression with C = 1.0.
- v0002: Logistic regression with C = 10.0.

Each version has a saved model, metadata and a model card.

A hash is used to check whether a saved model file has
been changed or damaged.

Joblib model files should only be loaded from trusted
sources because loading these files can run harmful code.
Do not load model files from other people.

## Running the app

MODEL_ROOT tells the application where the saved models
are located.

MODEL_VERSION tells the application which version to use.

The final version being shipped is v0002.

The application takes eight inputs and returns the chance
that a station will run out of bikes within the next hour.

It also gives a clear error message when incorrect
information is entered or a model version does not exist.

The application checks are recorded in reports/app_check.txt.

## Tests

The tests check the configuration, data splitting,
experiment tracking, model training, model registry
and application.

Run the following commands to check the project:

```bash
python -m ruff format --check .
python -m ruff check .
python -m pytest
```

All 18 tests passed during local testing.

## Limitations

The model was trained using invented data rather than
information from real bike stations.

It has not been tested on real customer behaviour,
unexpected disruptions or changing travel patterns.

The model also missed 115 empty stations and raised
58 false alarms on the test data.

The operations team should use the predictions to help
make decisions rather than allowing the model to make
all restocking decisions on its own.
