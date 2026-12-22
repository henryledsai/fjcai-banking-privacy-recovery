"""Train-only precision checks for PhoBERT V2, paired by split and initialization."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer

import phobert_pilot as pilot


def main():
    root = Path("runs/phobert_stability")
    root.mkdir(exist_ok=False)
    old = Path("runs/phobert_smoke_42_v2")
    meta = json.loads((old/"run.json").read_bytes())
    args = SimpleNamespace(seed=42, smoke=True, medium=False, data=pilot.DATASET,
                           baseline=Path(meta["baseline"]), batch_size=2, accumulate=8, epochs=1)
    y, parts, frames, cfg = pilot.matched_data(args)
    assert all(meta[k] == v for k,v in cfg.items())
    split = pd.read_csv(old/"split_indices.csv")
    for name, idx in zip(pilot.PARTITIONS, parts):
        assert np.array_equal(idx,split.loc[split.partition==name,"row_index"])
    tok = AutoTokenizer.from_pretrained(meta["checkpoint"], revision=meta["revision"],
                                        local_files_only=True, trust_remote_code=False)
    jobs = [("fp16",65536.)] + [("fp16",1024.),("bf16",1.),("fp32",1.)]*2
    pilot.save_json(root/"plan.json",dict(revision=meta["revision"],source=str(old),jobs=jobs,
        seed=42, train_only=True,priority=["bf16","fp32","fp16"],batch=2,accumulation=8,
        learning_rate=2e-5,weight_decay=.01,epochs=1,clip_norm=1.,
        criteria="Both conditions twice, finite, 8 updates, no overflow, fits device, repeatable loss and classifier"))
    rows, steps = [], []
    for i,(mode,scale) in enumerate(jobs):
        args.precision, args.initial_scale = mode,scale
        for cond in pilot.CONDITIONS:
            key = dict(trial=i,condition=cond,initial_scale=scale)
            print(key,mode,flush=True)
            try:
                _,_,_,hist,events = pilot.fit_predict(args,meta["revision"],tok,pilot.segment_vi,
                    frames[cond],parts,y,torch.device("cuda"),train_only=True)
                rows.append({**key,**hist[0]})
                steps.extend({**key,**e} for e in events)
            except (torch.cuda.OutOfMemoryError,ValueError) as exc:
                rows.append({**key,"precision":mode,"error":str(exc)})
            torch.cuda.empty_cache()
    pd.DataFrame(rows).to_csv(root/"trials.csv",index=False)
    pd.DataFrame(steps).to_csv(root/"steps.csv",index=False)


if __name__=="__main__":
    main()
