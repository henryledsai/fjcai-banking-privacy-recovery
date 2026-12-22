"""Verify frozen seed-42 predictions and generate descriptive figures without fitting."""
import json
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score, recall_score,
    f1_score, average_precision_score, roc_auc_score, confusion_matrix, precision_recall_curve, roc_curve, auc)
from protocol import DATASET, load_data, IDENTITY, LABELS
from evaluation import choose_threshold, paired_auc_interval

R=Path("runs/phobert_official_seed42")
BASE=Path("runs/final_reconstruction")
def csv(name):
    return pd.read_csv(R/name,float_precision="round_trip")

def audit():
    cfg=json.loads((R/"run.json").read_bytes())
    assert cfg["status"] in ("pending_audit","complete")
    assert cfg["seed"]==42 and cfg["epochs"]==2 and cfg["precision"]=="bf16"
    assert not set(cfg["feature_order"]).intersection(LABELS+IDENTITY)
    assert cfg["protocol"]==hashlib.sha256(Path("PHOBERT_EXPERIMENT_PROTOCOL.md").read_bytes()).hexdigest()
    for f,h in cfg["source"].items():
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    _,targets,h=load_data(DATASET)
    assert h==cfg["dataset_sha256"]
    split=csv("split_indices.csv")
    pd.testing.assert_frame_equal(split,pd.read_csv(BASE/"split_indices.csv").query("seed==42").reset_index(drop=True))
    assert split.row_index.nunique()==len(split)==80000
    assert split.partition.value_counts().to_dict()==dict(train=48000,validation=16000,test=16000)
    locked=json.loads((R/"locked_thresholds.json").read_bytes())
    assert locked["epoch"]==2 and locked["thresholds"]==cfg["thresholds"]
    stats=csv("serialization_diagnostics.csv")
    assert len(stats)==52 and stats.clipped_rows.eq(0).all() and stats.sequence_max.max()<=256
    hist=csv("training_history.csv")
    steps=csv("optimizer_steps.csv")
    assert len(hist)==4 and len(steps)==12000
    cols=["loss","loss_min","loss_max","grad_norm","elapsed_s","lr"]
    assert np.isfinite(steps[cols]).all().all() and steps.lr.eq(2e-5).all()
    assert np.isfinite(hist.select_dtypes("number")).all().all()
    for c in ("raw","full"):
        for ep in (1,2):
            g=steps.query("condition==@c and epoch==@ep")
            assert np.array_equal(g.step,np.arange(1,3001)) and g["update"].eq(1).all()
            row=hist.query("condition==@c and epoch==@ep").iloc[0]
            assert row.updates==3000 and row.head_delta>0 and row.backbone_delta>0
            assert (R/"checkpoints"/f"{c}_epoch{ep}.pt").is_file()
            np.testing.assert_allclose([row.clip_rate,row.train_loss,row.grad_mean,row.grad_max],
                [(g.grad_norm>1).mean(),g.loss.mean(),g.grad_norm.mean(),g.grad_norm.max()],rtol=0,atol=1e-12)
    m=csv("metrics.csv")
    assert len(m)==2
    val_scores=[]
    for name in ("validation","test"):
        data=csv(name+"_probabilities.csv.gz")
        assert len(data)==32000 and data.seed.eq(42).all() and data.task.eq("geography").all()
        idx=split.loc[split.partition==name,"row_index"].to_numpy()
        y=targets.geography.to_numpy()[idx]
        preds={}
        for c in ("raw","full"):
            g=data[data.condition==c]
            assert np.array_equal(g.row_index,idx) and np.array_equal(g.label,y)
            assert g.probability.between(0,1).all()
            # predict() emits float32. CSV stores shortest round-trip decimals
            # for that dtype. Float64 alone can move ties below the locked cutoff.
            p=preds[c]=g.probability.to_numpy(dtype=np.float32)
            t=locked["thresholds"][c]
            assert g.threshold.eq(t).all()
            if name=="validation":
                assert choose_threshold(y,p)==t
                last=hist.query("condition==@c and epoch==2").iloc[0]
                assert abs(roc_auc_score(y,p)-last.validation_auc)<1e-12
                val_scores.append(dict(condition=c,threshold=t,validation_ba=balanced_accuracy_score(y,p>=t)))
                continue
            z=p>=t
            tn,fp,fn,tp=confusion_matrix(y,z,labels=[0,1]).ravel()
            prec,rec,_=precision_recall_curve(y,p)
            check=dict(threshold=t,accuracy=accuracy_score(y,z),precision=precision_score(y,z,zero_division=0),
                       recall=recall_score(y,z),f1=f1_score(y,z),balanced_accuracy=balanced_accuracy_score(y,z),
                       ap=average_precision_score(y,p),pr_auc=auc(rec,prec),roc_auc=roc_auc_score(y,p),
                       tn=tn,fp=fp,fn=fn,tp=tp,prevalence=y.mean())
            for k,v in check.items():
                assert abs(m.loc[m.condition==c,k].item()-v)<1e-12,(c,k)
    ci=csv("paired_auc_intervals.csv")
    for k,v in paired_auc_interval(y,preds["raw"],preds["full"],42,200).items():
        assert abs(ci[k].item()-v)<1e-12,k
    base=pd.read_csv(BASE/"metrics.csv").query("seed==42 and task=='geography' and condition in ['raw','full']").copy()
    base["accuracy"]=(base.tn+base.tp)/16000
    compare=pd.concat([base,m],ignore_index=True)
    print(compare[['model','condition','accuracy','roc_auc','ap','f1','balanced_accuracy']].to_string(index=False))
    print(hist.to_string(index=False))
    print(m.to_string(index=False))
    print(val_scores,ci.to_dict('records'))
    if cfg["status"]=="complete":
        return
    compare.to_csv(R/"model_comparison.csv",index=False)
    pd.DataFrame(val_scores).to_csv(R/"validation_summary.csv",index=False)
    plots(hist,steps,y,preds)
    cfg.update(status="complete",audit="passed",audited_updates=len(steps))
    tmp=R/"audit.tmp"
    tmp.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding="utf8")
    tmp.replace(R/"run.json")


def plots(hist,steps,y,preds):
    plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,
                         "grid.alpha":.2,"font.size":10})
    colors=dict(raw="#126682",full="#bc4c20")
    fig,ax=plt.subplots(1,3,figsize=(13,4),layout="constrained")
    for c,color in colors.items():
        rows=hist[hist.condition==c]
        g=steps[steps.condition==c]
        ax[0].plot(np.arange(1,len(g)+1),g.loss.rolling(100,min_periods=1).mean(),c=color,label=c.title())
        ax[1].plot(rows.epoch,rows.train_loss,"o--",c=color,label=c.title()+" train")
        ax[1].plot(rows.epoch,rows.validation_loss,"o-",c=color,label=c.title()+" validation")
        ax[2].plot(rows.epoch,rows.validation_auc,"o-",c=color,label=c.title())
    ax[0].axvline(3000,color="grey",ls=":")
    ax[2].axhline(.5,color="grey",ls=":")
    for a,title in zip(ax,["Train loss · 100-step moving mean","Cross-entropy","Validation ROC-AUC"]):
        a.set_title(title)
        a.set_xlabel("Optimizer update" if a==ax[0] else "Epoch")
        if a!=ax[0]:
            a.set_xticks([1,2])
        a.legend(fontsize=8)
    fig.suptitle("PhoBERT  ·  Seed 42  |  Learning curves")
    fig.savefig(R/"figures/learning_curves.png",dpi=180)
    plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(9,4),layout="constrained")
    for c,p in preds.items():
        fpr,tpr,_=roc_curve(y,p)
        prec,rec,_=precision_recall_curve(y,p)
        ax[0].plot(fpr,tpr,color=colors[c],label=c.title())
        ax[1].plot(rec,prec,color=colors[c],label=c.title())
    ax[0].plot([0,1],[0,1],"k:")
    ax[1].axhline(y.mean(),color="grey",ls=":")
    ax[0].set(xlabel="False positive rate",ylabel="True positive rate",title="ROC")
    ax[1].set(xlabel="Recall",ylabel="Precision",title="Precision–recall")
    for a in ax:
        a.legend()
    fig.suptitle("PhoBERT  ·  Seed 42  |  Test set")
    fig.savefig(R/"figures/test_curves.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    audit()
