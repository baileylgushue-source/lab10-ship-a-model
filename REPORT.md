# StationWatch - Operations Handover Report

## Model and purpose

StationWatch predicts the chance that a bike station will run out of bikes within the next hour. This can help the operations team decide which stations need to be restocked. I chose logistic regression with C = 10.0, saved as version v0002.

The application can be started using:

MODEL_ROOT=registry MODEL_VERSION=v0002 python -m stationwatch.serve

## Model selection

I used F1 to compare the models because it considers both missed empty stations and false alarms. The baseline achieved 74.83% accuracy but an F1 score of 0 because it never predicted that a station would run out of bikes.

I compared logistic regression and random forest using three model seeds while keeping the data split the same.

| Model | Mean F1 | Minimum | Maximum |
| --- | --- | --- | --- |
| Logistic regression | 0.6500 | 0.6500 | 0.6500 |
| Random forest | 0.6530 | 0.6403 | 0.6618 |

The models were effectively tied. I chose logistic regression because its results were more consistent across the three seeds tested.

## Final results

The test data was evaluated once after the final model was chosen.

- Accuracy: 85.58%
- Precision: 76.33%
- Recall: 61.92%
- F1: 0.6837
- ROC-AUC: 0.9147

Despite its high accuracy, the model missed 115 empty stations and raised 58 false alarms.

## Reproducing the results

The configuration settings are stored in configs/base.yaml and configs/forest.yaml. The final model settings, training data fingerprint and library versions are recorded in registry/v0002/metadata.json.

Run the following command to recreate the experiment table and export the saved final scores:

python -m stationwatch.cli sweep

The application checks are separately recorded in reports/app_check.txt.

## Limitations

The model was trained using invented data rather than real bike station records. It has not been tested on real customer behaviour, unexpected disruptions or changing travel patterns.

Missed warnings could leave customers without bikes, while false alarms could result in unnecessary restocking trips. I recommend using the model to help the operations team make decisions rather than allowing it to make all restocking decisions on its own.
