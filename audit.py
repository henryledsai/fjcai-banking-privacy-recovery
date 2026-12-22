"""Verify reported scores against saved test predictions and paper diagnostics."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics import balanced_accuracy_score

from evaluation import choose_threshold, measure, threshold_candidates
from protocol import CONDITIONS

REFERENCE = Path(__file__).resolve().parent / "paper_reference" / "confusion.csv"
KEY = ["task", "model", "seed", "fit_condition"]
COUNTS = ["tn", "fp", "fn", "tp"]


def test_classification(labels, probabilities, published):
    """Diagnostic of whether a cutoff could explain the paper's confusion counts."""
    n_positive = int(published["tp"] + published["fp"])
    ordered = np.sort(probabilities)[::-1]
    highest = ordered[n_positive - 1] if n_positive else np.inf
    lowest_exclusive = ordered[n_positive] if n_positive < len(ordered) else -np.inf
    result = measure(labels, probabilities, highest)
    same_counts = all(result[column] == published[column] for column in COUNTS)
    threshold_tolerance = 0.5e-5
    return {
        "same_counts_possible_with_a_cutoff": same_counts,
        "paper_printed_cutoff_compatible": bool(
            same_counts and highest >= published["threshold"] - threshold_tolerance
            and lowest_exclusive < published["threshold"] + threshold_tolerance
        ),
    }


def audit_validation(run, scores, splits, paper):
    data = pd.read_csv(run / "validation_probabilities.csv.gz", float_precision="round_trip")
    groups = data.groupby(KEY)
    expected = scores.groupby(KEY).threshold.first()
    if set(groups.groups) != set(expected.index) or groups.size().sum() != len(data):
        raise ValueError("Unexpected validation fit keys")
    rows = splits[splits.partition.eq("validation")].groupby("seed")
    diagnostics = []
    for key, group in groups:
        task, model, seed, fit = key
        y, p = group.label.to_numpy(), group.probability.to_numpy()
        if not np.array_equal(group.row_index, rows.get_group(seed).row_index):
            raise ValueError(f"Misaligned validation partition: {key}")
        if not group.probability.between(0, 1).all() or set(y) != {0, 1}:
            raise ValueError(f"Invalid validation data: {key}")
        chosen = choose_threshold(y, p)
        if chosen != expected.loc[key] or not group.threshold.eq(chosen).all():
            raise ValueError(f"Validation threshold mismatch: {key}")
        if fit not in ("raw", "full"):
            continue
        candidates, ba, tied = threshold_candidates(y, p)
        best = ba.max()
        # Allow only floating-point roundoff when reporting exact maximizers.
        exact = candidates[np.isclose(ba, best, rtol=0, atol=1e-15)]
        record = dict(zip(KEY, key))
        record.update(
            selected_threshold=chosen, selected_ba=balanced_accuracy_score(y, p >= chosen),
            max_ba=best, optimal_thresholds=json.dumps(np.unique(exact).tolist()),
            tied_thresholds=json.dumps(np.unique(tied).tolist()),
        )
        if task == "geography" and (model, seed, fit) in paper.index:
            printed = paper.loc[(model, seed, fit), "threshold"]
            printed_ba = balanced_accuracy_score(y, p >= printed)
            record.update(published_threshold=printed, published_threshold_ba=printed_ba,
                          ba_loss_vs_max=best - printed_ba,
                          published_ba_tied=np.isclose(printed_ba, best, rtol=1e-5, atol=1e-8),
                          changed_predictions=np.count_nonzero((p >= printed) != (p >= chosen)))
        diagnostics.append(record)
    pd.DataFrame(diagnostics).to_csv(run / "validation_threshold_diagnostics.csv", index=False)
    print(f"Verified {len(groups)} validation fits and {len(data)} predictions.")


def audit(run):
    scores = pd.read_csv(run / "metrics.csv", float_precision="round_trip")
    test = pd.read_csv(run / "test_probabilities.csv.gz", float_precision="round_trip")
    splits = pd.read_csv(run / "split_indices.csv")
    paper = pd.read_csv(REFERENCE).pivot(
        index=["model", "seed", "condition"], columns="metric", values="published"
    )
    groups = test.groupby(KEY)
    expected = set(map(tuple, scores[KEY].drop_duplicates().to_numpy()))
    if expected != set(groups.groups):
        raise ValueError("Metrics and saved probabilities have different fit keys.")
    test_rows = {
        seed: subset.row_index.to_numpy()
        for seed, subset in splits[splits.partition.eq("test")].groupby("seed")
    }
    diagnostics = []
    for key, entries in scores.groupby(KEY):
        task, model, seed, fit = key
        group = groups.get_group(key)
        if not np.array_equal(group.row_index.to_numpy(), test_rows[seed]):
            raise ValueError(f"Saved predictions are misaligned with test partition: {key}")
        if set(entries.condition) != {condition for condition, (canonical, _) in CONDITIONS.items() if canonical == fit}:
            raise ValueError(f"Missing or unknown aliases for {key}")
        if entries.condition.duplicated().any() or entries.threshold.nunique(dropna=False) != 1:
            raise ValueError(f"Duplicate conditions or inconsistent thresholds for {key}")
        probabilities, labels = group.probability.to_numpy(), group.label.to_numpy()
        if not np.isfinite(probabilities).all() or not ((0 <= probabilities) & (probabilities <= 1)).all():
            raise ValueError(f"Invalid probabilities for {key}")
        recalculated = measure(labels, probabilities, entries.threshold.iloc[0])
        for metric, value in recalculated.items():
            tolerance = 0 if metric in COUNTS or metric == "threshold" else 1e-12
            if not np.isclose(entries[metric], value, rtol=0, atol=tolerance).all():
                raise ValueError(f"Saved {metric} differs from predictions for {key}")
        if task == "geography" and (model, seed, fit) in paper.index:
            published = paper.loc[model, seed, fit]
            diagnostics.append({
                "model": model, "seed": seed, "condition": fit,
                "test_class_totals_match": bool(
                    labels.sum() == published.tp + published.fn
                    and (labels == 0).sum() == published.tn + published.fp
                ),
                "counts_match_using_validation_cutoff": all(
                    recalculated[column] == published[column] for column in COUNTS
                ),
                **test_classification(labels, probabilities, published),
            })
    pd.DataFrame(diagnostics).to_csv(run / "threshold_diagnostics.csv", index=False)
    if (run / "validation_probabilities.csv.gz").exists():
        audit_validation(run, scores, splits, paper)
    print(f"Verified {len(groups)} sets of predictions and {len(scores)} metric records.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    audit(parser.parse_args().run)
