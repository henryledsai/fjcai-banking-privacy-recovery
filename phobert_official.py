"""Fixed seed 42 only. Run sanity first. Resume only from completed epochs."""
import csv, json, random, sys, platform, subprocess, time, hashlib, os
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import torch
from torch.nn.functional import cross_entropy
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModelForSequenceClassification, set_seed
from sklearn.metrics import roc_auc_score
import phobert_pilot as p
from evaluation import measure, choose_threshold, paired_auc_interval

ROOT=Path("runs/phobert_official_seed42")
REV="ce23bbd954438fd5299906435183a8f9c93d009a"
PROTOCOL=Path("PHOBERT_EXPERIMENT_PROTOCOL.md")
def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def save(path,obj):
    tmp=path.with_suffix(".tmp")
    p.save_json(tmp,obj)
    tmp.replace(path)

def data():
    args=SimpleNamespace(seed=42,smoke=False,medium=False,baseline=Path("runs/final_reconstruction"),data=p.DATASET)
    y,idx,frames,meta=p.matched_data(args)
    assert list(map(len,idx))==[48000,16000,16000]
    assert set(y)=={0,1} and torch.cuda.is_bf16_supported(including_emulation=False)
    assert np.array_equal(y,p.pd.read_csv(p.DATASET).origin_province.eq("TP. Hồ Chí Minh").astype(int))
    tok=AutoTokenizer.from_pretrained(p.MODEL_ID,revision=REV,local_files_only=True)
    return y,idx,frames,meta,tok

def fresh():
    set_seed(42)
    model=AutoModelForSequenceClassification.from_pretrained(p.MODEL_ID,revision=REV,
        num_labels=2,local_files_only=True,trust_remote_code=False).cuda()
    model.gradient_checkpointing_enable()
    opt=torch.optim.AdamW(model.parameters(),lr=2e-5,weight_decay=.01)
    return model,opt

def head(model):
    return hashlib.sha256(b''.join(t.detach().cpu().numpy().tobytes() for t in model.classifier.parameters())).hexdigest()

def loader(tok,ids,labels,gen=None):
    def collate(items):
        values,targets=zip(*items)
        batch=tok.pad([dict(input_ids=v) for v in values],padding=True,return_tensors="pt")
        batch["labels"]=torch.tensor(targets,dtype=torch.long)
        return {k:v.cuda() for k,v in batch.items()}
    return DataLoader(list(zip(ids,labels)),batch_size=2,shuffle=gen is not None,
                      generator=gen or torch.Generator().manual_seed(42),collate_fn=collate)

@torch.inference_mode()
def predict(model,dl):
    model.eval()
    logits=torch.cat([model(**b).logits.float() for b in dl])
    y=torch.tensor([v for _,v in dl.dataset],device='cuda',dtype=torch.long)
    assert logits.shape==(len(y),2) and torch.isfinite(logits).all()
    return logits.softmax(1)[:,1].cpu().numpy(),float(cross_entropy(logits,y))

def step(model,opt,it,probe=False):
    opt.zero_grad(set_to_none=True)
    losses=[]
    for _ in range(8):
        b=next(it)
        with torch.autocast("cuda",dtype=torch.bfloat16):
            out=model(**b)
            if probe:
                torch.testing.assert_close(out.loss,cross_entropy(out.logits,b["labels"]))
        losses.append(out.loss.detach())
        (out.loss/8).backward()
    losses=torch.stack(losses)
    if not torch.isfinite(losses).all():
        raise FloatingPointError("nonfinite forward")
    checks={}
    if probe:
        for name,part in [('head',model.classifier),('backbone',model.roberta)]:
            params=[v for v in part.parameters() if v.requires_grad]
            assert all(v.grad is not None for v in params)
            checks[name+'_grad_norm']=float(torch.linalg.vector_norm(torch.stack(torch._foreach_norm([v.grad for v in params]))))
            assert checks[name+'_grad_norm']>0
        watched={'head':model.classifier.out_proj.weight,'backbone':model.roberta.encoder.layer[0].attention.self.query.weight}
        before={k:v.detach().clone() for k,v in watched.items()}
    norm=float(torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True))
    opt.step()
    if probe:
        for k,v in watched.items():
            checks[k+'_delta']=float((v.detach()-before[k]).norm())
            assert checks[k+'_delta']>0
    return dict(loss=float(losses.mean()),loss_min=float(losses.min()),loss_max=float(losses.max()),
                grad_norm=norm,clipped=int(norm>1),lr=opt.param_groups[0]['lr'],**checks)

def sanity():
    ROOT.mkdir(exist_ok=False)
    y,parts,frames,meta,tok=data()
    tr=parts[0]
    ids=np.concatenate([tr[y[tr]==i][:8] for i in [0,1]])
    results=dict(protocol=digest(PROTOCOL),rows=ids.tolist(),conditions={})
    for c in p.CONDITIONS:
        matrix,_=p.encode_rows(frames[c],ids,tok)
        assert len(set(map(tuple,matrix)))==16
        model,opt=fresh()
        gen=torch.Generator().manual_seed(42)
        train=loader(tok,matrix,y[ids],gen)
        evaluate=loader(tok,matrix,y[ids])
        trace=[]
        rec=dict(init=head(model),trace=trace)
        for i in range(121):
            if i%10==0:
                prob,loss=predict(model,evaluate)
                acc=float(((prob>=.5)==y[ids]).mean())
                trace.append(dict(step=i,loss=loss,accuracy=acc))
                print(c,trace[-1],flush=True)
                if acc>=.9 and loss<=.7*trace[0]['loss']:
                    break
            if i<120:
                model.train()
                diag=step(model,opt,iter(train),probe=i==0)
                if i==0:
                    rec['first']=diag
        rec['passed']=acc>=.9 and loss<=.7*trace[0]['loss']
        results['conditions'][c]=rec
        save(ROOT/'sanity.json',results)
        del model,opt
        torch.cuda.empty_cache()
    assert all(rec['passed'] for rec in results['conditions'].values())


def checkpoint(c,epoch):
    return ROOT/"checkpoints"/f"{c}_epoch{epoch}.pt"


def phase(c,model,opt,gen,epoch,history,meta):
    path=checkpoint(c,epoch)
    assert not path.exists()
    tmp=path.with_suffix(".tmp")
    torch.save(dict(condition=c,epoch=epoch,next_epoch=epoch+1,next_batch=0,
        updates=epoch*3000,model=model.state_dict(),optimizer=opt.state_dict(),scheduler=None,
        generator=gen.get_state(),python_rng=random.getstate(),numpy_rng=np.random.get_state(),
        torch_rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state_all(),
        history=history,protocol=meta["protocol"],source=meta["source"]),tmp)
    tmp.rename(path)


def restore(c,epoch,model,meta,opt=None,gen=None):
    # Only load this experiment's own local checkpoints.
    state=torch.load(checkpoint(c,epoch),map_location="cpu",weights_only=False)
    assert (state["condition"],state["epoch"],state["protocol"],state["source"])==(c,epoch,meta["protocol"],meta["source"])
    model.load_state_dict(state["model"])
    if opt is not None:
        opt.load_state_dict(state["optimizer"])
        gen.set_state(state["generator"])
        random.setstate(state["python_rng"])
        np.random.set_state(state["numpy_rng"])
        torch.set_rng_state(state["torch_rng"])
        torch.cuda.set_rng_state_all(state["cuda_rng"])
    return state["history"]


def encode(c,frame,tok):
    print("Encoding",c,flush=True)
    rows,stats=p.encode_rows(frame,np.arange(len(frame)),tok)
    lens=list(map(len,rows))
    for d in stats:
        d.update(condition=c,sequence_min=min(lens),sequence_max=max(lens),sequence_mean=np.mean(lens))
    print(c,len(rows),min(lens),max(lens),flush=True)
    return rows,stats


def train(c,rows,y,idx,tok,meta):
    model,opt=fresh()
    assert head(model)==meta["initial_head"]
    tr,val,_=idx
    gen=torch.Generator().manual_seed(42)
    train_dl=loader(tok,[rows[i] for i in tr],y[tr],gen)
    val_dl=loader(tok,[rows[i] for i in val],y[val])
    history=[]
    done=max([0]+[i for i in (1,2) if checkpoint(c,i).exists()])
    if done:
        history=restore(c,done,model,meta,opt,gen)
    assert len(train_dl)==24000
    count=[0]
    def hook(*args):
        count[0]+=1
    opt.register_step_post_hook(hook)
    for ep in range(done+1,3):
        torch.cuda.reset_peak_memory_stats()
        model.train()
        start=time.perf_counter()
        it=iter(train_dl)
        logs=[]
        path=ROOT/f"{c}_{ep}_steps.csv"
        if path.exists():
            path.rename(path.with_suffix(f".interrupted_{time.time_ns()}.csv"))
        with path.open("x",newline="") as stream:
            for k in range(1,3001):
                before=count[0]
                log=step(model,opt,it,probe=k==1)
                assert count[0]==before+1
                diag={key:log.pop(key) for key in list(log) if key.endswith(('_delta','_grad_norm'))}
                if k==1:
                    first=diag
                log.update(condition=c,epoch=ep,step=k,update=count[0]-before,
                           elapsed_s=time.perf_counter()-start)
                if k==1:
                    writer=csv.DictWriter(stream,fieldnames=list(log))
                    writer.writeheader()
                logs.append(log)
                writer.writerow(log)
                if k%100==0 or k==1:
                    stream.flush()
                    print(f"{c} epoch {ep} {k}/3000 loss {np.mean([a['loss'] for a in logs[-100:]]):.5f} ETA epoch {(3000-k)*log['elapsed_s']/k/60:.1f} min",flush=True)
        torch.cuda.synchronize()
        duration=time.perf_counter()-start
        df=pd.DataFrame(logs)
        print(c,ep,"validation",flush=True)
        prob,loss=predict(model,val_dl)
        entry=dict(condition=c,epoch=ep,train_loss=df.loss.mean(),validation_loss=loss,
            validation_auc=roc_auc_score(y[val],prob),grad_mean=df.grad_norm.mean(),
            grad_max=df.grad_norm.max(),clip_rate=df.clipped.mean(),updates=int(df["update"].sum()),
            lr=opt.param_groups[0]["lr"],training_seconds=duration,
            validation_seconds=time.perf_counter()-start-duration,
            allocated_mib=torch.cuda.max_memory_allocated()/2**20,
            reserved_mib=torch.cuda.max_memory_reserved()/2**20,**first)
        print(entry,flush=True)
        history.append(entry)
        phase(c,model,opt,gen,ep,history,meta)
        pd.DataFrame(history).to_csv(ROOT/f"{c}_history.csv",index=False)
    return history


def score(c,rows,tok,y,indices,meta):
    model,opt=fresh()
    restore(c,2,model,meta)
    return predict(model,loader(tok,[rows[i] for i in indices],y[indices]))[0]


def run(resume):
    sanity=json.loads((ROOT/"sanity.json").read_bytes())
    assert sanity["protocol"]==digest(PROTOCOL)
    assert all(sanity["conditions"][c]["passed"] for c in p.CONDITIONS)
    cfg=ROOT/"run.json"
    if cfg.exists():
        assert resume and json.loads(cfg.read_bytes())["status"]!="complete"
    else:
        assert not resume
    y,idx,frames,meta,tok=data()
    meta.update(protocol=digest(PROTOCOL),source={f:digest(Path(f)) for f in
                ("phobert_official.py","phobert_pilot.py","phobert_serialization.py","protocol.py","evaluation.py","main.py")},
        checkpoint=p.MODEL_ID,revision=REV,precision="bf16",epochs=2,optimizer="AdamW",scheduler=None,
        batch_size=2,gradient_accumulation=8,learning_rate=2e-5,weight_decay=.01,clip=1.,
        expected_updates_per_condition=6000,bootstrap=200,max_length=256,device="cuda",
        gpu=torch.cuda.get_device_name(),python=platform.python_version(),torch=torch.__version__,
        cuda=torch.version.cuda,initial_head=sanity["conditions"]["raw"]["init"],split_sizes=[48000,16000,16000])
    if resume:
        old=json.loads(cfg.read_bytes())
        assert all(old[k]==v for k,v in meta.items())
    (ROOT/"checkpoints").mkdir(exist_ok=resume)
    (ROOT/"figures").mkdir(exist_ok=resume)
    meta["status"]="training"
    save(cfg,meta)
    if not resume:
        env=subprocess.check_output([sys.executable,"-m","pip","list","--format=freeze","--disable-pip-version-check"],text=True)
        (ROOT/"environment.txt").write_text(platform.platform()+"\n"+sys.version+"\n"+meta["gpu"]+"\nCUDA "+torch.version.cuda+"\n"+env,encoding="utf8")
        pd.concat([pd.DataFrame(dict(seed=42,partition=name,row_index=i)) for name,i in zip(p.PARTITIONS,idx)]).to_csv(ROOT/"split_indices.csv",index=False)
    matrices,stats={},[]
    for c in p.CONDITIONS:
        matrices[c],d=encode(c,frames[c],tok)
        stats.extend(d)
    del frames
    pd.DataFrame(stats).to_csv(ROOT/"serialization_diagnostics.csv",index=False)
    history=[]
    for c in p.CONDITIONS:
        history.extend(train(c,matrices[c],y,idx,tok,meta))
        torch.cuda.empty_cache()
    pd.DataFrame(history).to_csv(ROOT/"training_history.csv",index=False)
    pd.concat([pd.read_csv(ROOT/f"{c}_{i}_steps.csv",float_precision="round_trip") for c in p.CONDITIONS for i in (1,2)]).to_csv(ROOT/"optimizer_steps.csv",index=False)
    meta['status']='validation'
    save(cfg,meta)
    thresholds={}
    for part,indices in zip(("validation","test"),idx[1:]):
        predictions=[]
        for c in p.CONDITIONS:
            print("Final",part,c,flush=True)
            prob=score(c,matrices[c],tok,y,indices,meta)
            if part=="validation":
                thresholds[c]=p.choose_threshold(y[indices],prob)
            predictions.append(pd.DataFrame(dict(task="geography",model="PhoBERT",seed=42,condition=c,
                fit_condition=c,row_index=indices,label=y[indices],probability=prob,threshold=thresholds[c])))
            torch.cuda.empty_cache()
        pd.concat(predictions).to_csv(ROOT/f"{part}_probabilities.csv.gz",index=False)
        if part=="validation":
            save(ROOT/"locked_thresholds.json",dict(thresholds=thresholds,epoch=2,revision=REV))
            meta.update(status="testing",thresholds=thresholds)
            save(cfg,meta)
    result=[]
    for g in predictions:
        c=g.condition.iloc[0]
        yy=g.label.to_numpy()
        prob=g.probability.to_numpy()
        t=thresholds[c]
        result.append(dict(task="geography",model="PhoBERT",seed=42,condition=c,
            accuracy=np.mean((prob>=t)==yy),**p.measure(yy,prob,t)))
    pd.DataFrame(result).to_csv(ROOT/"metrics.csv",index=False)
    ci=p.paired_auc_interval(y[idx[2]],*(df.probability.to_numpy() for df in predictions),42,200)
    pd.DataFrame([dict(model="PhoBERT",seed=42,**ci)]).to_csv(ROOT/"paired_auc_intervals.csv",index=False)
    meta["status"]="pending_audit"
    save(cfg,meta)


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in ([],["--resume"],["--sanity"]):
        raise SystemExit("Use normal Python with --sanity, no flag or --resume")
    if "--sanity" in sys.argv:
        sanity()
    else:
        try:
            run("--resume" in sys.argv)
        except Exception as exc:
            save(ROOT/f"error_{time.time_ns()}.json",dict(error=type(exc).__name__,message=str(exc)[:250]))
            raise
