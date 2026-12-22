"""Train-only preprocessing, model fitting and held-out evaluation."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    auc, average_precision_score, confusion_matrix, precision_recall_curve,
    roc_auc_score, roc_curve,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler


def make_model(features, learner, seed):
    numerical = features.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = features.columns.difference(numerical, sort=False).tolist()
    if learner == "LR":
        encoder = OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=20, max_categories=128)
        classifier = LogisticRegression(C=1, solver="lbfgs", max_iter=1000, random_state=seed)
    else:
        encoder = OrdinalEncoder(
            handle_unknown="use_encoded_value", unknown_value=np.nan, min_frequency=20, max_categories=128
        )
        classifier = HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.08, max_leaf_nodes=15, l2_regularization=1,
            early_stopping=False, categorical_features=list(range(len(numerical), features.shape[1])),
            random_state=seed,
        )
    processor = ColumnTransformer([
        ("numerical", make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler()), numerical),
        ("categorical", make_pipeline(SimpleImputer(strategy="most_frequent", keep_empty_features=True), encoder), categorical),
    ])
    return make_pipeline(processor, classifier)


def threshold_candidates(labels, probabilities):
    fpr, tpr, thresholds = roc_curve(labels, probabilities, drop_intermediate=False)
    # Including 0.5 makes the policy explicit when its predictions tie with a ROC cutoff.
    positive = labels == 1
    at_half = probabilities >= 0.5
    scores = np.r_[(1 + tpr - fpr) / 2, (at_half[positive].mean() + (~at_half[~positive]).mean()) / 2]
    thresholds = np.r_[thresholds, 0.5]
    tied = thresholds[np.isclose(scores, scores.max(), rtol=1e-5, atol=1e-8)]
    return thresholds, scores, tied


def choose_threshold(labels, probabilities):
    _, _, tied = threshold_candidates(labels, probabilities)
    return float(min(tied, key=lambda threshold: (abs(threshold - 0.5), threshold)))


def measure(labels, probabilities, threshold):
    tn, fp, fn, tp = confusion_matrix(labels, probabilities >= threshold, labels=[0, 1]).ravel()
    precision, recall, _ = precision_recall_curve(labels, probabilities)
    return {
        "threshold": threshold, "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "precision": tp / max(1, tp + fp), "recall": tp / (tp + fn),
        "f1": 2 * tp / (2 * tp + fp + fn),
        "balanced_accuracy": (tp / (tp + fn) + tn / (tn + fp)) / 2,
        "roc_auc": roc_auc_score(labels, probabilities),
        "ap": average_precision_score(labels, probabilities),
        "pr_auc": auc(recall, precision), "prevalence": labels.mean(),
    }


def paired_auc_interval(labels, raw, full, seed, repetitions):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 3]))
    negative, positive = (np.flatnonzero(labels == value) for value in (0, 1))
    deltas = []
    for _ in range(repetitions):
        sample = np.r_[rng.choice(negative, len(negative)), rng.choice(positive, len(positive))]
        deltas.append(roc_auc_score(labels[sample], full[sample]) - roc_auc_score(labels[sample], raw[sample]))
    lower, upper = np.quantile(deltas, [0.025, 0.975])
    return {
        "delta_auc": roc_auc_score(labels, full) - roc_auc_score(labels, raw),
        "lower_95": lower, "upper_95": upper,
    }
