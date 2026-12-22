"""Shared, row-local PhoBERT serialization. No access to targets or scores."""
from functools import lru_cache

import numpy as np
import pandas as pd

from protocol import LABELS, IDENTITY


def check_columns(columns, expected=None):
    if not len(columns) or len(set(columns)) != len(columns):
        raise ValueError("Missing or duplicate fields")
    if set(columns).intersection((*LABELS, *IDENTITY)):
        raise ValueError("Forbidden field")
    if expected is not None and list(columns) != list(expected):
        raise ValueError("Inconsistent field order")


@lru_cache(maxsize=20000)
def segment_vi(text):
    from underthesea import word_tokenize
    if len(text) == 32 and all(c in "0123456789abcdef" for c in text):
        return text
    return word_tokenize(text, format="text")


def field_text(value, segment, legacy=False):
    if pd.isna(value):
        return "missing"
    if isinstance(value, (float, np.floating)):
        return format(float(value), ".8g") if legacy else repr(float(value))
    return segment(value) if isinstance(value, str) else str(value)


def field_ids(text, tokenizer):
    ids = tokenizer.encode(text, add_special_tokens=False)
    if not ids:
        ids = tokenizer.encode("missing", add_special_tokens=False)
    if not ids or tokenizer.sep_token_id in ids or tokenizer.cls_token_id in ids:
        raise ValueError("Empty field or embedded delimiter")
    return tuple(ids)


def pack(fields, tokenizer, length=256):
    # Refuse overflow rather than silently damage equality or drop a field.
    row = [tokenizer.cls_token_id]
    for ids in fields:
        row.extend(ids)
        row.append(tokenizer.sep_token_id)
    if len(row) > min(length, 256):
        raise ValueError(f"Record requires {len(row)} tokens, exceeds row budget")
    return row


def encode_rows(frame, rows, tokenizer, segment=segment_vi, length=256):
    check_columns(frame.columns)
    matrix, sizes = [], []
    for values in frame.iloc[rows].itertuples(index=False, name=None):
        fields = [field_ids(field_text(v, segment), tokenizer) for v in values]
        matrix.append(pack(fields, tokenizer, length))
        sizes.append(list(map(len, fields)))
    counts = np.asarray(sizes)
    return matrix, [
        dict(field=name, rows=len(rows), clipped_rows=0,
             min_subwords=int(counts[:, j].min()), mean_subwords=float(counts[:, j].mean()),
             max_subwords=int(counts[:, j].max()), budget="shared")
        for j, name in enumerate(frame.columns)
    ]
