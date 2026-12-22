"""Read-only audit of the smoke gate or the medium geography pilot."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from evaluation import choose_threshold, measure, paired_auc_interval
from protocol import DATASET, load_data, IDENTITY, LABELS
from hashlib import sha256


def verify_steps(events, batches):
    expected = batches // 8
    assert len(events)==expected and events.batch.tolist()==list(range(8,batches+1,8))
    assert events.accumulation.eq(8).all() and events.lr.eq(2e-5).all()
    assert events["update"].eq(1).all() and events.overflow.eq(0).all()
    assert events.nonfinite_parameters.isna().all()
    cols = ["scaled_norm","grad_norm_before_clip","norm_after_clip","scale_before",
            "scale_after","loss_mean","loss_min","loss_max"]
    assert np.isfinite(events[cols]).all().all()
    np.testing.assert_allclose(events.scaled_norm/events.scale_before, events.grad_norm_before_clip,rtol=1e-5)
    assert events.norm_after_clip.max()<=1.00001
    assert events.scale_before.eq(events.scale_after).all()


def audit(r):
    def read(name):
        return pd.read_csv(r/(name+".csv"),float_precision="round_trip")
    meta=json.loads((r/"run.json").read_bytes())
    old=Path("runs/phobert_smoke_42_v2")
    ref=json.loads((old/"run.json").read_bytes())
    for key in ("seed","revision","checkpoint","epochs","dataset_sha256","baseline_split_sha256",
                "feature_order","serialization","learning_rate","weight_decay","max_length","noise_scheme",
                "sigma","batch_size","gradient_accumulation","device","bootstrap","conditions"):
        assert meta[key]==ref[key],key
    assert meta["status"]=="complete" and meta["device"]=="cuda"
    assert not set(meta["feature_order"]).intersection(IDENTITY+LABELS)
    _,y,h=load_data(DATASET)
    assert h==meta["dataset_sha256"]
    parent=Path(meta["baseline"])/"split_indices.csv"
    assert sha256(parent.read_bytes()).hexdigest()==meta["baseline_split_sha256"]
    base=pd.read_csv(parent).query("seed==42")
    sizes=(128,64,64) if meta["smoke"] else (2048,512,512)
    split=read("split_indices")
    assert split.seed.eq(42).all() and split.row_index.nunique()==len(split)==sum(sizes)
    if meta["smoke"]:
        assert (r/"split_indices.csv").read_bytes()==(old/"split_indices.csv").read_bytes()
    for part,n in zip(("train","validation","test"),sizes):
        idx=base.loc[base.partition==part,"row_index"].to_numpy()
        rows=train_test_split(idx,train_size=n,random_state=42,stratify=y.geography.iloc[idx])[0]
        assert np.array_equal(rows,split.loc[split.partition==part,"row_index"])
        print(part,n,int(y.geography.iloc[rows].sum()))
    hist,steps=read("training_history"),read("optimizer_steps")
    assert len(hist)==2 and hist.initial_head.nunique()==1
    assert hist.precision.eq(meta["precision"]).all() and hist.optimizer_updates.eq(sizes[0]//16).all()
    assert hist.expected_updates.eq(hist.optimizer_updates).all() and hist.overflows.eq(0).all()
    assert hist.peak_allocated_mib.max()<4096 and hist.peak_reserved_mib.max()<=4096
    stats=read("serialization_diagnostics")
    assert len(stats)==156 and stats.clipped_rows.eq(0).all() and stats.sequence_max.max()<=256
    m=read("metrics")
    assert len(m)==2
    pred={}
    for c in ("raw","full"):
        e=steps[steps.condition==c]
        verify_steps(e,sizes[0]//2)
        row=hist[hist.condition==c].iloc[0]
        assert abs(row.mean_batch_loss-e.loss_mean.mean())<1e-10 and row.initial_head!=row.final_head
        print(c,"norm",e.grad_norm_before_clip.min(),e.grad_norm_before_clip.mean(),e.grad_norm_before_clip.max(),
              "clip",e.norm_after_clip.max(),"loss",e.loss_min.min(),e.loss_max.max())
        for part in ("validation","test"):
            p=pd.read_csv(r/(part+"_probabilities.csv.gz"),float_precision="round_trip")
            assert len(p)==2*sizes[1]
            g=p[p.fit_condition==c]
            assert np.array_equal(g.row_index,split.loc[split.partition==part,"row_index"])
            labels=g.label.to_numpy()
            prob=g.probability.to_numpy()
            assert np.array_equal(labels,y.geography.iloc[g.row_index]) and g.probability.between(0,1).all()
            if part=="validation":
                t=choose_threshold(labels,prob)
                print("validation",t,measure(labels,prob,t)["balanced_accuracy"])
            assert g.threshold.eq(t).all()
        pred[c]=prob
        for k,val in measure(labels,prob,t).items():
            assert abs(m.loc[m.condition==c,k].item()-val)<1e-12
    for k,val in paired_auc_interval(labels,pred["raw"],pred["full"],42,200).items():
        assert abs(read("paired_auc_intervals")[k].item()-val)<1e-12
    print("PASS",r)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    audit(Path(sys.argv[1]))
