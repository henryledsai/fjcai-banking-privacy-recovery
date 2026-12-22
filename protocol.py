"""Data handling and the first six modules described in Section III."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

COMMIT = "a2d095894718cc05ca904c00a4947a8eeb282774"
DATASET = Path("data/vietnam_bank_churn_2025.csv")
DATA_SHA256 = "a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40"
DATA_URL = (
    "https://raw.githubusercontent.com/ducdung131/banking-privacy-ai-multi-agent/"
    f"{COMMIT}/{DATASET.as_posix()}"
)
HCMC = "TP. Hồ Chí Minh"
LABELS = ("origin_province", "exit")
IDENTITY = ("id", "customer_id", "citizen_id", "citizen_id_number", "national_id", "cccd")
DIRECT = ("full_name", "address", "phone", "phone_number")
NOISE = ("balance", "monthly_ir", "credit_sco", "risk_score")
DATES = ("last_active_date", "created_date")
# Each entry specifies its canonical learner representation and its release operations.
CONDITIONS = {
    "raw": ("raw", ()),
    "identifier-deletion": ("identifier-deletion", ("delete",)),
    "token-only": ("token-only", ("token",)),
    "hash-only": ("raw", ("hash",)),
    "noise-only": ("noise-only", ("noise",)),
    "full": ("full", ("token", "hash", "noise")),
    "no-token": ("noise-only", ("hash", "noise")),
    "no-hash": ("full", ("token", "noise")),
    "no-noise": ("token-only", ("token", "hash")),
}


def fetch_data(path):
    if path.exists():
        if sha256(path.read_bytes()).hexdigest() != DATA_SHA256:
            raise ValueError(f"{path} exists with a different SHA-256. Choose a different destination.")
        return
    with urlopen(DATA_URL, timeout=60) as response:
        payload = response.read()
    if sha256(payload).hexdigest() != DATA_SHA256:
        raise ValueError("Downloaded benchmark failed SHA-256 validation.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as destination:
        destination.write(payload)


def load_data(path):
    payload = path.read_bytes()
    frame = pd.read_csv(BytesIO(payload))
    required = {"id", "full_name", "address", "engagement_score", "tenure_ye", *LABELS, *NOISE, *DATES}
    if missing := required.difference(frame.columns):
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if frame["id"].isna().any() or not frame["id"].is_unique:
        raise ValueError("id must be nonmissing and unique.")
    if frame[list(LABELS)].isna().any().any() or not frame["exit"].isin([0, 1]).all():
        raise ValueError("Labels must be nonmissing and exit must be boolean or 0/1.")
    targets = pd.DataFrame({
        "geography": frame["origin_province"].eq(HCMC).astype(int),
        "churn": frame["exit"].astype(int),
    })
    if not targets.nunique().eq(2).all():
        raise ValueError(f"Both tasks need two classes. Geography uses the CSV label {HCMC!r}.")
    return frame, targets, sha256(payload).hexdigest()


def make_split(targets, seed):
    # Joint stratification uses the two binary targets.
    strata = 2 * targets["geography"] + targets["churn"]
    train, held = train_test_split(
        np.arange(len(targets)), test_size=0.4, random_state=seed, stratify=strata
    )
    validation, test = train_test_split(
        held, test_size=0.5, random_state=seed, stratify=strata.iloc[held]
    )
    return train, validation, test


def tokenize(series, rng):
    mapping = {}
    seen = set()
    for value in series.dropna().unique():
        while (token := rng.bytes(16).hex()) in seen:
            continue
        seen.add(token)
        mapping[value] = token
    return series.map(mapping)


def release_features(frame, condition, seed, sigma, noise_scheme="seed-and-field"):
    if noise_scheme not in ("seed-and-field", "first-build"):
        raise ValueError(f"Unknown noise scheme: {noise_scheme}")
    _, operations = CONDITIONS[condition]
    released = frame.drop(columns=list(LABELS)).copy()
    if "delete" in operations:
        released = released.drop(columns=list(DIRECT), errors="ignore")
    if "token" in operations:
        for position, column in enumerate(DIRECT):
            if column in released:
                rng = np.random.default_rng(np.random.SeedSequence([seed, 1, position]))
                released[column] = tokenize(released[column], rng)
    if "hash" in operations:
        for column in set(IDENTITY).intersection(released.columns):
            released[column] = released[column].map(
                lambda value: sha256(f"{column}:{value}".encode("utf-8")).hexdigest()
                if pd.notna(value) else np.nan
            )
    released = released.drop(columns=list(IDENTITY), errors="ignore")
    if "noise" in operations:
        for position, column in enumerate(NOISE):
            entropy = [seed, position] if noise_scheme == "seed-and-field" else [seed, 2, position]
            rng = np.random.default_rng(np.random.SeedSequence(entropy))
            released[column] = released[column] * (1 + rng.normal(0, sigma, len(released)))
    for column in DATES:
        date = pd.to_datetime(released[column], format="%d/%m/%Y", errors="coerce")
        released[column] = (date - pd.Timestamp("1970-01-01")).dt.days.astype(float)
    released["balance_income_ratio"] = released["balance"] / (released["monthly_ir"] + 1)
    released["customer_value_score"] = (
        0.4 * released["engagement_score"] + 0.4 * released["credit_sco"] + 0.2 * released["tenure_ye"]
    )
    released["risk_credit_ratio"] = released["risk_score"] / (released["credit_sco"] + 1)
    return released.replace([np.inf, -np.inf], np.nan)
