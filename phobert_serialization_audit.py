"""Compare v1 and v2 on released fields only. Never fit or read outcomes."""
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

from phobert_serialization import check_columns, field_text, field_ids, segment_vi
from protocol import DATASET, DATA_SHA256, release_features


def main():
    prior = json.loads(Path("runs/phobert_smoke_42_retry1/run.json").read_bytes())
    assert sha256(DATASET.read_bytes()).hexdigest() == DATA_SHA256 == prior["dataset_sha256"]
    tokenizer = AutoTokenizer.from_pretrained(prior["checkpoint"], revision=prior["revision"],
                                              local_files_only=True, trust_remote_code=False)
    source = pd.read_csv(DATASET)
    fields, sequences = [], []
    for condition in ("raw", "full"):
        # release_features drops both targets before any field transformation.
        frame = release_features(source, condition, 42, 0.01, "seed-and-field")
        check_columns(frame.columns, prior["feature_order"])
        n = len(frame.columns)
        cap, extra = divmod(256 - n - 1, n)
        total = np.full((3, len(frame)), n + 1, dtype=np.int64)
        for j, name in enumerate(frame):
            inv, unique = pd.factorize(frame[name], use_na_sentinel=False)
            old, cropped, new = set(), set(), set()
            lengths = []
            for v in unique.tolist():
                a = field_text(v, segment_vi, legacy=True)
                b = field_text(v, segment_vi)
                before = field_ids(a, tokenizer)
                after = before if a == b else field_ids(b, tokenizer)
                kept = before[:cap + (j < extra)]
                old.add(before)
                cropped.add(kept)
                new.add(after)
                lengths.append((len(before), len(kept), len(after)))
            size = np.asarray(lengths)[inv].T
            total += size
            row = dict(condition=condition, field=name, dtype=str(frame[name].dtype),
                       rows=len(frame), distinct=len(unique), distinct_v1_before=len(old),
                       distinct_v1_after=len(cropped), distinct_v2=len(new),
                       cap_v1=cap + (j < extra), clipped_v1=int(sum(size[0] > size[1])),
                       clipped_v2=0)
            for label, arr in zip(("before", "after", "v2"), size):
                row.update({label+"_min":arr.min(), label+"_mean":arr.mean(), label+"_max":arr.max()})
            fields.append(row)
            print(condition, name, row["clipped_v1"], len(unique)-len(new), flush=True)
        if total[2].max() > 256:
            raise ValueError("v2 exceeds budget")
        for mode, arr in zip(("v1_before", "v1_after", "v2"), total):
            sequences.append(dict(condition=condition, mode=mode, rows=len(arr), minimum=arr.min(),
                mean=arr.mean(), p95=np.percentile(arr,95), maximum=arr.max(),
                over_limit=sum(arr>256), changed_by_v1_cap=sum(total[0]!=total[1])))
    out = Path("runs/phobert_serialization_42_v2")
    out.mkdir(exist_ok=False)
    pd.DataFrame(fields).to_csv(out/"fields.csv", index=False)
    pd.DataFrame(sequences).to_csv(out/"lengths.csv", index=False)


if __name__ == "__main__":
    main()
