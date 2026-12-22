"""Compare a completed run with the paper and redraw experimental figures."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

REFERENCE = Path(__file__).resolve().parent / "paper_reference"
COLORS = {"LR": "#235a9f", "HGB": "#a34421"}


def compare(run):
    summary = pd.read_csv(run / "summary.csv")
    scores = pd.read_csv(run / "metrics.csv")
    intervals = pd.read_csv(run / "paired_auc_intervals.csv")
    comparisons = []
    for name, observed, keys in [
        ("summary", summary, ["task", "model", "condition"]),
        ("confusion", scores[scores.task.eq("geography")], ["model", "seed", "condition"]),
        ("paired_intervals", intervals, ["model", "seed"]),
    ]:
        reference = pd.read_csv(REFERENCE / f"{name}.csv", dtype={"table": str})
        fields = [*keys, "metric"]
        values = reference.merge(
            observed.melt(id_vars=keys, var_name="metric", value_name="reconstructed"),
            on=fields, how="left", validate="many_to_one",
        )
        values["difference"] = values["reconstructed"] - values["published"]
        values["matches_printed_precision"] = np.isclose(
            values["difference"], 0, rtol=0, atol=0.5 * 10.0 ** -values["decimals"]
        )
        comparisons.append(values)
    pd.concat(comparisons, ignore_index=True).to_csv(run / "paper_comparison.csv", index=False)


def save(fig, path):
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot(run):
    figures = run / "figures"
    figures.mkdir(exist_ok=True)
    scores = pd.read_csv(run / "metrics.csv")
    predictions = pd.read_csv(run / "test_probabilities.csv.gz")
    geographic = predictions[predictions.task.eq("geography")]
    seed = 42 if 42 in geographic.seed.values else int(geographic.seed.min())
    geographic = geographic[geographic.seed.eq(seed) & geographic.fit_condition.isin(["raw", "full"])]
    for kind in ("roc", "pr"):
        fig, axis = plt.subplots(figsize=(6, 5), layout="constrained")
        for (model, condition), group in geographic.groupby(["model", "fit_condition"]):
            if kind == "roc":
                x, y, _ = roc_curve(group.label, group.probability)
            else:
                y, x, _ = precision_recall_curve(group.label, group.probability)
            axis.plot(x, y, "-" if condition == "raw" else "--", color=COLORS[model], label=f"{model} {condition}")
        if kind == "roc":
            axis.plot([0, 1], [0, 1], ":", color="gray", label="Random ranking")
            axis.set(xlabel="False positive rate", ylabel="True positive rate")
        else:
            axis.axhline(geographic.label.mean(), linestyle=":", color="gray", label="Positive prevalence")
            axis.set(xlabel="Recall", ylabel="Precision")
        axis.set(title=f"Geographic inference · seed {seed}")
        axis.legend()
        save(fig, figures / f"geography_{kind}.png")

    geo_scores = scores[scores.task.eq("geography")].pivot(index=["model", "seed"], columns="condition", values="roc_auc")
    deltas = 1000 * geo_scores.subtract(geo_scores.raw, axis=0).drop(columns="raw")
    means = deltas.groupby(level="model").mean().T
    ax = means.plot.barh(color=[COLORS[model] for model in means.columns], figsize=(7, 5))
    ax.axvline(0, color="gray", linewidth=1)
    ax.set(xlabel="Mean Δ ROC-AUC × 1,000 vs. raw", title="Geographic inference ablations")
    save(ax.figure, figures / "geography_ablations.png")

    churn = scores[scores.task.eq("churn") & scores.condition.isin(["raw", "full"])]
    stats = churn.groupby(["model", "condition"]).roc_auc.agg(["mean", "std"])
    fig, axis = plt.subplots(figsize=(6, 4), layout="constrained")
    for i, ((model, condition), values) in enumerate(stats.iterrows()):
        axis.errorbar(i, values["mean"], yerr=0 if pd.isna(values["std"]) else values["std"],
                      color=COLORS[model], marker="o", capsize=4)
    axis.set_xticks(range(len(stats)), [f"{m} {c}" for m, c in stats.index])
    axis.set(ylabel="Test ROC-AUC", title="Retrospective churn discrimination")
    save(fig, figures / "churn_utility.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    compare(args.run)
    plot(args.run)
