"""CLI entry point for the banking privacy attribute-inference benchmark."""
import argparse
import json
import platform
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from evaluation import choose_threshold, make_model, measure, paired_auc_interval
from protocol import CONDITIONS, DATASET, fetch_data, load_data, make_split, release_features

MODELS = ("LR", "HGB")
PAPER_SEEDS = (42, 43, 44)
PARTITIONS = ("train", "validation", "test")
SUMMARY_METRICS = ("roc_auc", "ap", "pr_auc", "precision", "recall", "f1", "balanced_accuracy")


def load_partitions(path, labels, seeds):
    """Read archive split indices in their original order and validate coverage."""
    split = pd.read_csv(path, dtype={"seed": "int64", "row_index": "int64"})
    if not {"seed", "partition", "row_index"}.issubset(split.columns):
        raise ValueError("Split CSV must contain seed, partition, and row_index.")
    if not split["partition"].isin(PARTITIONS).all():
        raise ValueError("Expected train, validation and test partition names.")
    result = {}
    n = len(labels)
    held = int(np.ceil(0.4 * n))
    test = int(np.ceil(0.5 * held))
    sizes = (n - held, held - test, test)
    for seed in seeds:
        rows = split[split["seed"].eq(seed)]
        ordered = tuple(
            rows.loc[rows["partition"].eq(name), "row_index"].to_numpy()
            for name in PARTITIONS
        )
        if tuple(map(len, ordered)) != sizes:
            raise ValueError(f"Seed {seed} has wrong partition sizes. Expected {sizes}.")
        if not np.array_equal(np.sort(np.concatenate(ordered)), np.arange(n)):
            raise ValueError(f"Seed {seed} must cover all valid row indices exactly once.")
        if any(not labels.iloc[indices].nunique().eq(2).all() for indices in ordered):
            raise ValueError(f"Both tasks need both classes in each partition of seed {seed}.")
        result[seed] = ordered
    return result


def run(args):
    frame, labels, fingerprint = load_data(args.data)
    archived_splits = load_partitions(args.split_indices, labels, args.seeds) if args.split_indices else {}
    args.output.mkdir(parents=True, exist_ok=False)
    metrics, predictions, split_rows, intervals = [], [], [], []
    validation_predictions = []
    fits = 0
    for seed in args.seeds:
        train, validation, test = archived_splits[seed] if archived_splits else make_split(labels, seed)
        for partition, indices in zip(PARTITIONS, (train, validation, test)):
            split_rows.append(pd.DataFrame({"seed": seed, "partition": partition, "row_index": indices}))
        representatives = {}
        for condition, (key, _) in CONDITIONS.items():
            release = release_features(frame, condition, seed, args.sigma, args.noise_scheme)
            if key in representatives:
                pd.testing.assert_frame_equal(release, representatives[key], check_exact=True)
            else:
                representatives[key] = release
        for task in labels:
            y = labels[task].to_numpy()
            for model in MODELS:
                cached = {}
                for key, features in representatives.items():
                    estimator = make_model(features, model, seed)
                    estimator.fit(features.iloc[train], y[train])
                    fits += 1
                    val_probability = estimator.predict_proba(features.iloc[validation])[:, 1]
                    test_probability = estimator.predict_proba(features.iloc[test])[:, 1]
                    threshold = choose_threshold(y[validation], val_probability)
                    validation_predictions.append(pd.DataFrame({
                        "task": task, "model": model, "seed": seed, "fit_condition": key,
                        "row_index": validation, "label": y[validation],
                        "probability": val_probability, "threshold": threshold,
                    }))
                    cached[key] = (test_probability, measure(y[test], test_probability, threshold))
                for condition, (key, _) in CONDITIONS.items():
                    probability, scores = cached[key]
                    metrics.append({
                        "task": task, "model": model, "seed": seed,
                        "condition": condition, "fit_condition": key, **scores,
                    })
                    if condition == key:
                        predictions.append(pd.DataFrame({
                            "task": task, "model": model, "seed": seed, "fit_condition": key,
                            "row_index": test, "label": y[test], "probability": probability,
                        }))
                if task == "geography":
                    intervals.append({
                        "model": model, "seed": seed,
                        **paired_auc_interval(y[test], cached["raw"][0], cached["full"][0], seed, args.bootstrap),
                    })
                print(f"seed={seed} task={task} model={model}: {len(cached)} fits", flush=True)
    scores = pd.DataFrame(metrics)
    scores.to_csv(args.output / "metrics.csv", index=False)
    summary = scores.groupby(["task", "model", "condition"])[list(SUMMARY_METRICS)].agg(["mean", "std"])
    summary.columns = ["_".join(metric) for metric in summary.columns]
    summary.to_csv(args.output / "summary.csv")
    pd.concat(predictions, ignore_index=True).to_csv(args.output / "test_probabilities.csv.gz", index=False)
    pd.concat(validation_predictions, ignore_index=True).to_csv(
        args.output / "validation_probabilities.csv.gz", index=False
    )
    pd.concat(split_rows, ignore_index=True).to_csv(args.output / "split_indices.csv", index=False)
    pd.DataFrame(intervals).to_csv(args.output / "paired_auc_intervals.csv", index=False)
    metadata = {
        "dataset_sha256": fingerprint, "rows": len(frame), "columns": frame.shape[1],
        "seeds": args.seeds, "sigma": args.sigma, "bootstrap": args.bootstrap,
        "threads": 2, "fits": fits, "metric_records": len(scores), "platform": platform.platform(),
        "python": platform.python_version(),
        "packages": {pkg: version(pkg) for pkg in ("numpy", "pandas", "scipy", "scikit-learn", "threadpoolctl")},
        "protocol_version": 2, "noise_scheme": args.noise_scheme,
        "split": "archived split indices" if archived_splits else "60/20/20; geography+churn; same seed at both stages",
        "split_archive_sha256": sha256(args.split_indices.read_bytes()).hexdigest() if archived_splits else None,
        "threshold": "ROC cutoffs plus 0.5; max validation BA; closest to 0.5; smaller final tie",
        "threshold_tie_rtol": 1e-5, "threshold_tie_atol": 1e-8,
    }
    (args.output / "run.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("fetch-data")
    fetch.add_argument("--data", type=Path, default=DATASET)
    experiment = commands.add_parser("run")
    experiment.add_argument("--data", type=Path, default=DATASET)
    experiment.add_argument("--output", type=Path, default=Path("runs") / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    experiment.add_argument("--split-indices", type=Path, help="Original seed, partition, row_index CSV")
    experiment.add_argument("--seeds", type=int, nargs="+", default=list(PAPER_SEEDS))
    experiment.add_argument("--noise-scheme", choices=("seed-and-field", "first-build"), default="seed-and-field")
    experiment.add_argument("--sigma", type=float, default=0.01)
    experiment.add_argument("--bootstrap", type=int, default=200)
    args = parser.parse_args()
    if args.command == "fetch-data":
        fetch_data(args.data)
        print(f"Verified benchmark: {args.data}")
        return
    if (args.bootstrap < 1 or not np.isfinite(args.sigma) or args.sigma < 0
            or len(set(args.seeds)) != len(args.seeds) or not all(0 <= seed < 2**32 for seed in args.seeds)):
        parser.error("Use positive bootstrap count, finite sigma >= 0, and distinct uint32 seeds.")
    with threadpool_limits(limits=2):
        run(args)


if __name__ == "__main__":
    main()
