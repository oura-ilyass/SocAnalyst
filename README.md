# 🛡️ Mini AI SOC Analyst

**Detecting and explaining network attacks with machine learning, on the UNSW-NB15 dataset**

*Machine Learning Techniques module project*

**[📓 Open the full notebook](UNSW_NB15_Intrusion_Detection.ipynb)**

| Attacks caught | F1 score | Models compared | Connections tested |
|:---:|:---:|:---:|:---:|
| **98.6%** | **0.894** | **12** | **82,332** |

*Attacks caught and F1 are for the best model, Random Forest, on the official test set.*

**Contents**

1. [The idea](#1-the-idea)
2. [The project](#2-the-project)
3. [Exploring the data](#3-exploring-the-data)
4. [Preparing the data](#4-preparing-the-data)
5. [First models](#5-first-models)
6. [Stronger models](#6-stronger-models)
7. [Which type of attack?](#7-which-type-of-attack)
8. [Spotting unusual traffic](#8-spotting-unusual-traffic)
9. [Explaining an alert](#9-explaining-an-alert)
10. [Comparing all the models](#10-comparing-all-the-models)
11. [Conclusion](#11-conclusion)
12. [Run it yourself](#12-run-it-yourself)

---

## 1. The idea

Companies protect their networks with a **Security Operations Center (SOC)**: a team that watches the traffic and investigates every alert. It receives thousands of alerts per day, and most of them are harmless. Analysts lose time on false alarms, and a real attack can be missed.

**Can machine learning do the first investigation?** For each network connection, a useful assistant should answer four questions:

1. Is it normal traffic or an attack?
2. If it is an attack, which type?
3. Could it be something never seen before?
4. **Why** was it flagged?

The notebook answers them one by one.

## 2. The project

```mermaid
flowchart LR
    A["🌐 Network connection"] --> B["⚙️ Preprocessing"]
    B --> C["🚨 Normal or attack?<br/>10 supervised models"]
    B --> D["🏷️ Which attack?<br/>10 classes"]
    B --> E["❓ Unusual traffic?<br/>2 anomaly detectors"]
    C --> F["🔍 SHAP explanation"]
    F --> G["📄 Report for the analyst"]
```

| Part | What we do | Methods |
|---|---|---|
| **1. Explore and start simple** | Study the data, prepare it, train the first models | Logistic Regression, Decision Tree, Random Forest |
| **2. Go further** | Stronger models, fewer features, tuning | SVM, XGBoost, neural network (MLP), PCA, mutual information, grid search |
| **3. Think like an analyst** | Name the attack, spot unusual traffic, explain alerts | Multi-class XGBoost, autoencoder, Gaussian mixture, SHAP |
| **4. Conclude** | Compare all the models | Precision, recall, F1, ROC AUC |

## 3. Exploring the data

**UNSW-NB15** mixes real normal traffic with attacks generated in a lab. Each row is one connection, described by 42 features such as duration, bytes sent and protocol. We keep the official split: 175,341 connections for training and 82,332 for testing.

### Normal traffic and attacks

![Number of normal and attack connections, and of each attack type](images/classes.png)

The training set has 68% attacks and 32% normal traffic. The attack types are very unbalanced: 40,000 *Generic* attacks, but only 130 *Worms*. There are no missing values, but about 67,600 rows are duplicates. We keep them to respect the official split.

### Text features

![Most frequent protocols, services and connection states](images/categories.png)

There are 133 different protocols, and most of them are very rare, so we group the rare ones together.

### Numeric features

![Distribution of four numeric features for normal traffic and attacks](images/distributions.png)

A few connections are far larger than the others, so we use a log scale. Some features already separate the two classes well, such as `sttl` (the packets' time-to-live).

### Correlations

![Features most correlated with the label, and with each other](images/correlations.png)

Several features carry almost the same information: 12 pairs have a correlation above 0.95. This is why we later try to use fewer features.

## 4. Preparing the data

```mermaid
flowchart LR
    R["42 raw features"] --> T["3 text features"]
    R --> N["39 numeric features"]
    T --> O["Group rare values,<br/>then 0/1 columns"]
    N --> L["log(1 + x),<br/>then standard scale"]
    O --> X["68 columns<br/>ready for the models"]
    L --> X
```

Everything is fitted **on the training set only**, so the test set stays unseen until the evaluation.

We measure each model with:

- **Precision:** how many alerts are real attacks.
- **Recall:** how many attacks are caught.
- **F1:** the balance between the two.
- **ROC AUC:** how well the model ranks attacks above normal traffic.

## 5. First models

![Confusion matrices of the three first models](images/level1_confusion.png)

| Model | Precision | Recall | F1 |
|---|:---:|:---:|:---:|
| Logistic Regression | 0.782 | 0.977 | 0.868 |
| Decision Tree | 0.809 | 0.964 | 0.880 |
| **Random Forest** | **0.818** | **0.986** | **0.894** |

Random Forest misses only 641 of the 45,332 attacks. The weak point is false alarms: it wrongly flags 9,913 of the 37,000 normal connections, about one in four.

## 6. Stronger models

### SVM, XGBoost and a neural network

![ROC curves of four models](images/roc_curves.png)

XGBoost (F1 0.893) and the neural network (0.886) reach the same level as Random Forest, and their curves almost overlap. The SVM (0.872) is trained on 20,000 rows only, because it is slow on large data, but it catches the most attacks: 99.3%.

![Training of the neural network](images/mlp_training.png)

The neural network stops by itself after 33 epochs, when its validation score no longer improves. This limits overfitting.

### Fewer features: PCA or selection?

**PCA** combines the features into new ones. Only 12 components keep 95% of the information in the 68 columns:

![Variance explained by the PCA components](images/pca_variance.png)

![Connections projected on the first two PCA components](images/pca_projection.png)

**Feature selection** keeps the 20 original features that tell the most about the label:

![Top 20 features by mutual information](images/top_features.png)

| Random Forest with | Features | F1 |
|---|:---:|:---:|
| All features | 68 | 0.894 |
| The 20 best features | 20 | 0.889 |
| PCA | 12 | 0.883 |

Selection is the better choice here: almost no loss, and the features keep their meaning, which helps to explain alerts.

### Tuning

We tested 16 settings of Random Forest with 3-fold cross-validation. The best one scores **0.964 in cross-validation but 0.893 on the test set**, no better than the default settings. The test traffic is different from the training traffic, and tuning cannot fix that.

### Catching attacks or avoiding false alarms?

XGBoost gives each connection an attack probability. The **threshold** decides when to raise an alert:

![Animation: a higher threshold gives fewer false alarms but more missed attacks](images/threshold.gif)

A low threshold misses almost nothing but floods the analyst. A high threshold gives cleaner alerts but lets more attacks through. In practice, it should be chosen on validation data, not on the test set.

## 7. Which type of attack?

The model now chooses between 10 classes: normal traffic and 9 attack types. The animation shows its answers for each true type:

![Animation: predictions of the model for each true type of traffic](images/attack_types.gif)

- *Generic*, *Shellcode* and *Reconnaissance* are found most of the time.
- *Analysis*, *Backdoor* and *DoS* are often confused with each other, because their connections look almost the same in this dataset.

Giving more weight to the rare classes helps them, but costs some accuracy:

| XGBoost | Accuracy | Macro-F1 (all classes count equally) |
|---|:---:|:---:|
| Without weights | **0.762** | 0.512 |
| With balanced weights | 0.703 | **0.531** |

## 8. Spotting unusual traffic

The models above learn from known attacks. Here we do the opposite: two models learn **normal traffic only**, then flag whatever looks different.

- **Autoencoder:** a neural network that learns to copy normal connections. When it copies one badly, the connection is suspicious.
- **Gaussian mixture:** it learns where normal connections are concentrated. A connection far from there is suspicious.

![Animation: share of each traffic type flagged by the autoencoder and by XGBoost](images/detection.gif)

| | Autoencoder | Gaussian mixture | XGBoost |
|---|:---:|:---:|:---:|
| Attacks caught | 82.5% | 65.0% | **98.1%** |
| Normal traffic wrongly flagged | 10.6% | **9.6%** | 26.6% |

The autoencoder never saw an attack, but it still catches 82.5% of them with far fewer false alarms than XGBoost. It misses most *Shellcode* and *Reconnaissance* attacks, which look like normal traffic. The two approaches complete each other.

## 9. Explaining an alert

An analyst cannot trust an alert without a reason. **SHAP** measures how much each feature pushed the decision towards "attack" or "normal". Here is a real example from the test set:

```
ALERT INVESTIGATION REPORT
  Connection   : proto=tcp, service=-, state=FIN
  Verdict      : ATTACK (probability 99.8%)
  Ground truth : Exploits
```

The animation adds the reasons one by one, and the attack probability rises:

![Animation: each feature pushes the score of this connection towards attack](images/alert.gif)

The same method shows what drives the model in general:

![SHAP summary on 2,000 connections](images/shap_summary.png)

Each dot is one connection. On the right, the feature pushes towards "attack"; on the left, towards "normal". `sttl` has the strongest effect.

## 10. Comparing all the models

![Animation: F1 score of the 12 models, from weakest to best](images/models.gif)

| Model | Accuracy | Precision | Recall | F1 | ROC AUC |
|---|:---:|:---:|:---:|:---:|:---:|
| **Random Forest** | **0.872** | 0.818 | 0.986 | **0.894** | 0.979 |
| Random Forest (tuned) | 0.870 | 0.815 | 0.988 | 0.893 | **0.983** |
| XGBoost | 0.870 | 0.819 | 0.981 | 0.893 | 0.982 |
| Random Forest, top 20 features | 0.866 | 0.817 | 0.974 | 0.889 | 0.974 |
| MLP | 0.862 | 0.810 | 0.979 | 0.886 | 0.980 |
| Random Forest + PCA | 0.857 | 0.805 | 0.976 | 0.883 | 0.969 |
| Decision Tree | 0.855 | 0.809 | 0.964 | 0.880 | 0.964 |
| SVM (20,000-row sample) | 0.840 | 0.778 | **0.993** | 0.872 | 0.970 |
| Logistic Regression | 0.837 | 0.782 | 0.977 | 0.868 | 0.965 |
| Autoencoder (normal traffic only) | 0.856 | **0.905** | 0.825 | 0.863 | 0.931 |
| Logistic Regression + PCA | 0.795 | 0.746 | 0.951 | 0.836 | 0.886 |
| Gaussian mixture (normal traffic only) | 0.764 | 0.892 | 0.650 | 0.752 | 0.841 |

Very different models stop at almost the same score, which suggests that the limit comes from the data more than from the algorithm.

## 11. Conclusion

- **It works as a first filter:** the best model catches 98.6% of attacks.
- **False alarms are the weak point:** about one normal connection in four is flagged.
- **Two layers are better than one:** a supervised model for known attacks, plus an autoencoder for unusual traffic.
- **Every alert can be explained**, which is what an analyst needs.

**Limits**

- The data comes from a 2015 lab, so results on a real network would probably be lower.
- The training and test sets are different, which explains part of the false alarms.
- Some attack types are too similar in this dataset to be separated.
- The SVM and the tuning use a sample of the data, to save time.

## 12. Run it yourself

```
git clone https://github.com/oura-ilyass/SocAnalyst.git
cd SocAnalyst
pip install -r requirements.txt
jupyter notebook UNSW_NB15_Intrusion_Detection.ipynb
```

Then choose **Run All**. It takes about 10 minutes.

| File | Content |
|---|---|
| `UNSW_NB15_Intrusion_Detection.ipynb` | **The final notebook, with all the code and results** |
| `data/` | UNSW-NB15 training and test sets |
| `parts/` | The four parts developed separately, their shared code and scores, and the script that merges them |
| `images/` | Charts of this page |

---

**Data source:** UNSW-NB15, UNSW Canberra Cyber Range Lab (Moustafa and Slay, 2015).
