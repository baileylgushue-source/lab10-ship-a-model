# StationWatch Model Card

## Intended use
Predict whether a bike station will run out of bikes within the next hour to support restocking decisions.

## Model
- Version: v0002
- Model type: logistic
- Settings: {'seed': 42, 'model_type': 'logistic', 'C': 10.0, 'max_depth': 6, 'threshold': 0.5, 'runs_dir': 'runs', 'registry_dir': 'registry'}

## Data
The dataset contains 6,000 invented station-hour records.
The data was split into 60% training, 20% validation and 20% testing.
- Training fingerprint: 556070d848212e2da87976755ae989b18e4d6225089e7308218867871cb8434c

## Results
- Baseline validation F1: 0.0000
- Model validation F1: 0.6500
- Validation accuracy: 0.8367
- Validation precision: 0.7054
- Validation recall: 0.6026
- Validation ROC-AUC: 0.8926
- Missed empty stations on validation: 120
- False alarms on validation: 76

The test rows were scored once after model selection.
- Test F1: 0.6837
- Test accuracy: 0.8558
- Test precision: 0.7633
- Test recall: 0.6192
- Test ROC-AUC: 0.9147
- Test missed empty stations: 115
- Test false alarms: 58

## Limits
The model was trained on invented data, not real bike stations.
It has not been tested on real station activity, unexpected disruptions or changing travel patterns.
Predictions should support, not replace, the operations team's judgment.
