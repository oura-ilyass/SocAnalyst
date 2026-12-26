# Mini AI SOC Analyst: Network Intrusion Detection on UNSW-NB15

Machine Learning Techniques module project.

A Security Operations Center (SOC) receives thousands of alerts per day. This project builds a small AI analyst that decides whether a network connection is normal or an attack, names the attack type, detects unknown attacks and explains each alert.

**Final result:** one notebook with all the code, `UNSW_NB15_Intrusion_Detection.ipynb`.

## Project plan

```mermaid
flowchart TD
    S["Setup: data + shared code"] --> P1["Part 1: exploration, preprocessing, baseline models"]
    S --> P2["Part 2: stronger models and tuning"]
    S --> P3["Part 3: attack types, anomaly detection, explainability"]
    P1 --> P4["Part 4: summary and conclusion"]
    P2 --> P4
    P3 --> P4
    P4 --> F["Final notebook: UNSW_NB15_Intrusion_Detection.ipynb"]
```

| Part | Sections | Content |
|---|---|---|
| Setup | - | Data, requirements, shared code (`soc_common.py`) |
| 1 | 1-5 | Data loading, exploratory analysis, preprocessing, Logistic Regression, Decision Tree, Random Forest |
| 2 | 6 | SVM, XGBoost, MLP, PCA, feature selection, hyperparameter tuning, decision threshold |
| 3 | 7-9 | Multi-class classification, anomaly detection (autoencoder, Gaussian mixture), SHAP explanations |
| 4 | 10-11 | Comparison of all models, conclusion |
| Final | 1-11 | All parts merged into one notebook, run from start to end, exported to PDF |

Each part is developed in its own notebook, then all parts are merged into the final one.

## Progress

- [x] Setup
- [x] Part 1
- [x] Part 2
- [ ] Part 3
- [ ] Part 4
- [ ] Final notebook

## Setup

```
git clone https://github.com/oura-ilyass/SocAnalyst.git
cd SocAnalyst
pip install -r requirements.txt
jupyter notebook
```

Keep `data/` and `soc_common.py` next to the notebooks. Every part starts with `from soc_common import *`, so all parts use the same data, preprocessing and evaluation.

## Evaluation

Models are trained on the official training set and compared on the official test set with accuracy, precision, recall, F1 and ROC AUC. Results will be added here when the final notebook is ready.

## Data source

UNSW-NB15, UNSW Canberra Cyber Range Lab (Moustafa and Slay, 2015), official training/testing partition.
