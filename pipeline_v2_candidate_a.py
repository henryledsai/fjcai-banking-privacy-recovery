"""Candidate A only. Row positions are used locally for the fixed noise stream."""
import numpy as np
import pandas as pd
import protocol as v1

G1 = ('full_name', 'address')
G2 = ('age', 'gender', 'married', 'occupation')
INPUTS = (
    'credit_sco', 'balance', 'monthly_ir', 'tenure_ye', 'nums_card',
    'nums_service', 'active_member', 'last_active_date', 'last_transaction_month',
    'created_date', 'customer_segment', 'engagement_score', 'loyalty_level',
    'digital_behavior', 'risk_score', 'risk_segment', 'cluster_group',
)
DERIVED = ('balance_income_ratio', 'customer_value_score', 'risk_credit_ratio')
ALLOW = INPUTS + DERIVED
UNKNOWN = ('customer_segment','engagement_score','loyalty_level','digital_behavior','risk_segment','cluster_group')

def release(frame, seed):
    """Return only released columns in input order of rows, without source row IDs."""
    if not frame.columns.is_unique or not frame.index.is_unique:
        raise ValueError('Duplicate columns or source positions')
    if not pd.api.types.is_integer_dtype(frame.index) or not frame.index.isin(range(80000)).all():
        raise ValueError('Original benchmark positions required')
    if set(ALLOW).intersection(G1 + G2 + v1.IDENTITY + v1.LABELS + v1.DIRECT):
        raise ValueError('Forbidden input')
    # Only allowlisted sources enter V1 transformations. No identity or direct fields.
    work = frame.loc[:, list(INPUTS)].copy().reindex(np.arange(80000))
    # V1 expects both labels and drops them immediately. Never supply real labels.
    for key in v1.LABELS:
        work[key] = 0
    out = v1.release_features(work, 'full', seed, 0.01, 'seed-and-field')
    if tuple(out.columns) != ALLOW:
        raise ValueError('Unexpected release schema')
    out = out.loc[frame.index].copy()
    for key in INPUTS:
        if key not in v1.NOISE + v1.DATES:
            out[key] = out[key].astype(frame[key].dtype)
    out.attrs.clear()
    return out.reset_index(drop=True)

