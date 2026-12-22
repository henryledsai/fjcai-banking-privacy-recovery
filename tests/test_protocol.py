import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from evaluation import choose_threshold, make_model, measure, paired_auc_interval
from main import load_partitions
from protocol import CONDITIONS, load_data, make_split, release_features, tokenize


def fixture():
    row = np.arange(120)
    return pd.DataFrame({
        "id": row, "full_name": "name", "address": np.where(row % 3 == 0, "A", "B"),
        "origin_province": np.where(row % 2 == 0, "TP. Hồ Chí Minh", "Other"),
        "exit": row % 4 < 2, "balance": 100 + row, "monthly_ir": 12 + row,
        "credit_sco": 500 + row, "risk_score": row / 100, "tenure_ye": row % 5,
        "engagement_score": row, "last_active_date": "02/01/1970", "created_date": "01/01/1970",
    })


class ProtocolTests(unittest.TestCase):
    def test_invalid_identity_is_rejected(self):
        frame = fixture()
        frame.loc[0, "id"] = 1
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "unique"):
                load_data(path)

    def test_targets_and_identity_are_excluded(self):
        frame = fixture().assign(customer_id=1, citizen_id="test")
        for condition in CONDITIONS:
            released = release_features(frame, condition, 42, 0.01)
            self.assertFalse({"origin_province", "exit", "id", "customer_id", "citizen_id"} & set(released))
        self.assertFalse({"full_name", "address"} & set(release_features(frame, "identifier-deletion", 42, 0.01)))

    def test_disjoint_exhaustive_stratified_partitions(self):
        frame = fixture()
        labels = pd.DataFrame({"geography": frame.origin_province.ne("Other"), "churn": frame.exit})
        split = make_split(labels, 42)
        self.assertEqual([len(partition) for partition in split], [72, 24, 24])
        self.assertEqual(len(np.unique(np.concatenate(split))), len(frame))
        for partition in split:
            self.assertEqual(labels.iloc[partition].value_counts().nunique(), 1)
        for first, second in zip(split, make_split(labels, 42)):
            np.testing.assert_array_equal(first, second)

    def test_archived_partition_replay_and_duplicate_rejection(self):
        frame = fixture()
        labels = pd.DataFrame({"geography": frame.origin_province.ne("Other"), "churn": frame.exit})
        expected = make_split(labels, 42)
        source = pd.concat([
            pd.DataFrame({"seed": 42, "partition": name, "row_index": indices})
            for name, indices in zip(("train", "validation", "test"), expected)
        ], ignore_index=True)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "archive.csv"
            source.to_csv(path, index=False)
            for got, wanted in zip(load_partitions(path, labels, [42])[42], expected):
                np.testing.assert_array_equal(got, wanted)
            source.loc[0, "row_index"] = source.loc[1, "row_index"]
            source.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "exactly once"):
                load_partitions(path, labels, [42])

    def test_token_equality_missingness_and_determinism(self):
        values = pd.Series(["A", "B", "A", None])
        actual = tokenize(values, np.random.default_rng(42))
        pd.testing.assert_series_equal(actual, tokenize(values, np.random.default_rng(42)))
        self.assertEqual(actual[0], actual[2])
        self.assertNotEqual(actual[0], actual[1])
        self.assertEqual(len(bytes.fromhex(actual[0])), 16)
        self.assertTrue(pd.isna(actual[3]))

    def test_release_equivalences_and_derived_features(self):
        frame = fixture()
        full = release_features(frame, "full", 42, 0.01)
        pd.testing.assert_frame_equal(full, release_features(frame, "full", 42, 0.01))
        for condition, (key, _) in CONDITIONS.items():
            pd.testing.assert_frame_equal(release_features(frame, condition, 42, 0.01),
                                          release_features(frame, key, 42, 0.01))
        raw = release_features(frame, "raw", 42, 0.01)
        self.assertFalse(full.balance.equals(raw.balance))
        np.testing.assert_allclose(full.balance_income_ratio, full.balance / (full.monthly_ir + 1))
        self.assertTrue(full.last_active_date.eq(1).all())

    def test_both_models_accept_unseen_categories(self):
        frame = release_features(fixture(), "raw", 42, 0.01)
        labels = fixture().exit.astype(int)
        sample = frame.iloc[:2].assign(address="unseen")
        with threadpool_limits(limits=2):
            for model in ("LR", "HGB"):
                estimator = make_model(frame, model, 42).fit(frame, labels)
                probability = estimator.predict_proba(sample)[:, 1]
                self.assertTrue(np.isfinite(probability).all())

    def test_threshold_and_metrics(self):
        labels = np.array([0, 0, 1, 1])
        probabilities = np.array([0.1, 0.2, 0.7, 0.9])
        threshold = choose_threshold(labels, probabilities)
        self.assertEqual(threshold, 0.5)
        result = measure(labels, probabilities, threshold)
        for metric in ("precision", "recall", "f1", "balanced_accuracy", "roc_auc", "ap", "pr_auc"):
            self.assertEqual(result[metric], 1)
        self.assertEqual([result[key] for key in ("tn", "fp", "fn", "tp")], [2, 0, 0, 2])

    def test_paired_interval_identical_predictions(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.3, 0.2, 0.9])
        self.assertEqual(set(paired_auc_interval(y, p, p, 42, 20).values()), {0.0})


if __name__ == "__main__":
    unittest.main()
