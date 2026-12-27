"""Shared code for the SOC intrusion-detection project (written by Ilyasse Younes).

Every notebook starts with:  from soc_common import *
It loads the data, builds the preprocessing pipeline and gives the shared
evaluation helper, so each team member can work in their own notebook.
"""
import os
import time
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.decomposition import PCA
from sklearn.feature_selection import mutual_info_classif
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, ConfusionMatrixDisplay,
                             classification_report, roc_curve)
from xgboost import XGBClassifier
import shap

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")
plt.rcParams["figure.dpi"] = 100
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# ---------------------------------------------------------------- data
train = pd.read_csv("../data/UNSW_NB15_training-set.csv")
test = pd.read_csv("../data/UNSW_NB15_testing-set.csv")
num_cols = train.drop(columns=["id", "proto", "service", "state", "attack_cat", "label"]).columns.tolist()

# ---------------------------------------------------------------- preprocessing
CAT_COLS = ["proto", "service", "state"]
NUM_COLS = num_cols

X_train_raw = train[CAT_COLS + NUM_COLS]
X_test_raw = test[CAT_COLS + NUM_COLS]
y_train = train["label"].values
y_test = test["label"].values

assert (X_train_raw[NUM_COLS].min() >= 0).all(), "log1p needs non-negative values"

preprocess = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=200,
                          sparse_output=False), CAT_COLS),
    ("num", Pipeline([("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                      ("scale", StandardScaler())]), NUM_COLS),
])

X_train = preprocess.fit_transform(X_train_raw)
X_test_raw = X_test_raw.copy()
X_test_raw[NUM_COLS] = X_test_raw[NUM_COLS].clip(lower=0)   # safety for log1p, no effect if already >= 0
X_test = preprocess.transform(X_test_raw)
feature_names = [n.split("__", 1)[1] for n in preprocess.get_feature_names_out()]


# ---------------------------------------------------------------- evaluation helper
results = []

def evaluate(name, model, X_tr, y_tr, X_te, y_te, fit=True, note=""):
    t0 = time.time()
    if fit:
        model.fit(X_tr, y_tr)
    fit_time = time.time() - t0
    y_pred = model.predict(X_te)
    if hasattr(model, "predict_proba"):
        score = model.predict_proba(X_te)[:, 1]
    else:
        score = model.decision_function(X_te)
    row = {"model": name,
           "accuracy": accuracy_score(y_te, y_pred),
           "precision": precision_score(y_te, y_pred),
           "recall": recall_score(y_te, y_pred),
           "f1": f1_score(y_te, y_pred),
           "roc_auc": roc_auc_score(y_te, score),
           "fit_time_s": fit_time,
           "note": note}
    results.append(row)
    return row, y_pred

def show_results(last=None):
    df = pd.DataFrame(results)
    if last:
        df = df.tail(last)
    return df.style.format({c: "{:.3f}" for c in ["accuracy", "precision", "recall", "f1", "roc_auc"]} | {"fit_time_s": "{:.1f}"}) \
             .background_gradient(subset=["f1"], cmap="Greens")

def save_results(part):
    """Save this notebook's evaluate() rows to results/<part>.csv for the final summary."""
    os.makedirs("results", exist_ok=True)
    pd.DataFrame(results).to_csv(f"results/{part}.csv", index=False)
    print(f"Saved {len(results)} rows to results/{part}.csv")

# ---------------------------------------------------------------- shared model settings
def make_level1_models():
    """Level 1 models (same settings in every notebook)."""
    return {
        "Logistic regression": LogisticRegression(max_iter=2000, C=1.0),
        "Decision tree": DecisionTreeClassifier(max_depth=12, random_state=RANDOM_STATE),
        "Random Forest": RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=RANDOM_STATE),
    }

def make_xgboost():
    """XGBoost binary model (same settings in every notebook)."""
    return XGBClassifier(n_estimators=400, max_depth=8, learning_rate=0.1, subsample=0.9,
                         colsample_bytree=0.8, n_jobs=-1, random_state=RANDOM_STATE, eval_metric="logloss")
