"""Seed 42, restricted to the previous 16 training examples. Launch at project root."""
import os,sys,time,gc,json,hashlib,msvcrt,datetime
from pathlib import Path
import numpy as np,pandas as pd,torch,transformers
from videberta_pilot import model,tokenizer,checksum,validate_batch,batches,evaluate,read,sha,D,M,HASH,REV
from protocol import DATASET,HCMC
S=Path('runs/videberta_final_diagnostics_42')
O=S.parent/'videberta_sanity_42'
PROTO=Path('VIDEBERTA_STABILITY_PROTOCOL.md')
CONFIG={'G':(1e-5,1.),'H':(5e-6,1.)}
def put(f,obj):
    tmp=f.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(f)
def timestamp():return datetime.datetime.now().astimezone().isoformat()
def status(**kw):
    put(S/'progress.json',dict(pid=os.getpid(),time=timestamp(),**kw))
def select(t):
    split=pd.read_csv(O/'split_indices.csv')
    ix=split.row_index.to_numpy()
    assert len(set(ix))==16 and split.partition.eq('train').all() and split.seed.eq(42).all()
    assert ix.tolist()==read(S.parent/'phobert_official_seed42/sanity.json')['rows']
    parent=pd.read_csv(D/'split_indices.csv')
    assert set(ix)<=set(parent.query("partition=='train' and seed==42").row_index)
    selected=set(ix)
    source=pd.read_csv(DATASET,skiprows=lambda i:i>0 and i-1 not in selected,usecols=['origin_province'])
    labels=pd.Series(source.origin_province.eq(HCMC).astype(int).to_numpy(),index=sorted(ix)).loc[ix].to_numpy()
    assert labels.sum()==8
    inputs={}; info={}
    for c in ['raw','full']:
        ref=pd.read_csv(O/'diagnostic_replay'/f'{c}_train.csv')
        assert np.array_equal(ref.row_index,ix) and np.array_equal(ref.label,labels)
        f=D/(c+'.npz')
        assert sha(f)==read(D/'run.json')['hashes'][f.name]
        with np.load(f) as data:
            ids,offset=data['ids'],data['offset']
            rows=[ids[offset[i]:offset[i+1]].copy() for i in ix]
        assert len(set(tuple(v) for v in rows))==16
        assert all(v[0]==t.cls_token_id and v[-1]==t.sep_token_id and sum(v==1)==1 and sum(v==2)==26 and not set(v)&{0,3,4} and len(v)<=256 for v in rows)
        inputs[c]=(np.concatenate(rows),np.r_[0,np.cumsum(list(map(len,rows)))])
        info[c]=[hashlib.sha256(v.tobytes()).hexdigest() for v in rows]
    return ix,labels,inputs,info
def norm(params):
    return float(torch.stack([x.grad.detach().norm() for x in params]).norm()) if params else 0.
def snap(params):return [v.detach().cpu() for v in params]
def change(a,b):
    # CPU blocks avoid duplicating a 375 MiB embedding tensor on the GPU.
    sq=base=0.
    for x,y in zip(a,b):
        for v,w in zip(x.flatten().split(2000000),y.flatten().split(2000000)):
            sq+=float((v-w).norm())**2
            base+=float(v.norm())**2
    return sq**.5,(sq/base)**.5
def run(code,c,attempt,t,arr,y,ix,d):
    lr,clip=CONFIG[code]; frozen=code=='F';amp=code!='E'
    torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
    start=time.perf_counter()
    m,_=model()
    assert checksum(m)==read(D/'model.json')['initial']
    if frozen:m.deberta.requires_grad_(False)
    m.cuda()
    backbone=[p for p in m.deberta.parameters() if p.requires_grad]
    head=list(m.pooler.parameters())+list(m.classifier.parameters())
    params=backbone+head
    assert set(params)=={p for p in m.parameters() if p.requires_grad}
    # Preserve native parameter order in AdamW and global clip.
    params=[p for p in m.parameters() if p.requires_grad]
    assert all(v.dtype==torch.float32 for v in m.parameters())
    assert params==backbone+head
    opt=torch.optim.AdamW([dict(params=backbone,lr=lr),dict(params=head,lr=1e-4)],weight_decay=.01,foreach=False)
    names={id(p):n for n,p in m.named_parameters() if p.requires_grad}
    flat=[id(p) for group in opt.param_groups for p in group['params']]
    assert len(flat)==len(set(flat))==len(names) and set(flat)==set(names)
    groups={}
    for name,g in zip(('backbone','head'),opt.param_groups):
        groups[name]=dict(lr=g['lr'],weight_decay=g['weight_decay'],count=sum(v.numel() for v in g['params']),names=[names[id(v)] for v in g['params']])
    assert all(n.startswith(('deberta.embeddings.','deberta.encoder.')) for n in groups['backbone']['names'])
    assert all(n.startswith(('pooler.','classifier.')) for n in groups['head']['names'])
    put(d/'groups.json',groups)
    count=[]
    opt.register_step_post_hook(lambda *args:count.append(1))
    base=snap(params)
    ids,off=arr
    lookup={tuple(ids[off[i]:off[i+1]]):i for i in range(16)}
    idx=np.arange(16)
    dl=batches(t,arr,idx,y,True,2)
    assert len(dl)==8
    traces=[];steps=[];train_s=0
    def assess(k):
        prob,rec=evaluate(m,t,arr,idx,y,2)
        assert not any(l.training for l in m.modules())
        assert np.isfinite(prob).all() and np.all((prob>=0)&(prob<=1))
        for i,v in enumerate(prob):rec['p'+str(i)]=float(v)
        traces.append(dict(step=k,**rec))
    assess(0)
    for k in range(1,121):
        m.train()
        assert m.is_gradient_checkpointing and m.training
        it=iter(dl);seen=[];losses=[]
        torch.cuda.synchronize();tick=time.perf_counter()
        opt.zero_grad(set_to_none=True)
        for j in range(8):
            b=next(it);validate_batch(b,t)
            if 'token_type_ids' in b:assert b['token_type_ids'].eq(0).all()
            for x,l in zip(b['input_ids'].tolist(),b['labels'].tolist()):
                i=lookup[tuple(v for v in x if v!=t.pad_token_id)]
                assert l==y[i];seen.append(i)
            with torch.autocast('cuda',dtype=torch.bfloat16,enabled=amp):
                out=m(**b)
                torch.testing.assert_close(out.loss,torch.nn.functional.cross_entropy(out.logits.float(),b['labels']))
                assert torch.isfinite(out.loss) and torch.isfinite(out.logits).all()
            losses.append(float(out.loss.detach()))
            (out.loss/8).backward()
        assert sorted(seen)==list(range(16))
        assert all(p.grad is not None and p.grad.dtype==torch.float32 for p in params)
        if frozen:assert all(p.grad is None for p in m.deberta.parameters())
        bg,hg=norm(backbone),norm(head)
        gn=float(torch.nn.utils.clip_grad_norm_(params,clip,error_if_nonfinite=True,foreach=False))
        post=norm(params)
        assert np.isclose(gn,np.hypot(bg,hg),rtol=2e-5) and post<=clip+1e-4
        sample=k==1 or k%5==0
        if sample:before=snap(params)
        opt.step()
        assert len(count)==k
        torch.cuda.synchronize();train_s+=time.perf_counter()-tick
        rec=dict(step=k,train_loss=np.mean(losses),grad=gn,after=post,coefficient=min(1.,clip/(gn+1e-6)),clipped=int(gn>clip),backbone_grad=bg,head_grad=hg,lr=lr,train_s=train_s,order=' '.join(str(ix[i]) for i in seen))
        assert [g['lr'] for g in opt.param_groups]==[lr,1e-4]
        rec.update(backbone_lr=opt.param_groups[0]['lr'],head_lr=opt.param_groups[1]['lr'])
        if sample:
            now=snap(params)
            update,rel=change(before,now)
            total,ratio=change(base,now)
            hn=len(head)
            head_step=change(before[-hn:],now[-hn:])[0]
            body_step=0 if frozen else change(before[:-hn],now[:-hn])[0]
            assert np.isfinite([update,rel,total,ratio,head_step,body_step]).all()
            # Actual classifier matrix update compared to quantization of both endpoints.
            x,z=before[-2],now[-2]
            rec.update(body_relative=change(base[:-hn],now[:-hn])[1],head_relative=change(base[-hn:],now[-hn:])[1])
            changed=x!=z
            lost=changed & (x.bfloat16()==z.bfloat16())
            rec.update(update_norm=update,relative_step=rel,from_init=total,relative_init=ratio,body_step=body_step,head_step=head_step,changed=int(changed.sum()),same_bf16=int(lost.sum()))
            if k==1:
                types={name:sorted({str(v[name].dtype) for v in opt.state.values()}) for name in ('exp_avg','exp_avg_sq','step')}
                assert types['exp_avg']==types['exp_avg_sq']==['torch.float32']
                put(d/'dtype.json',dict(params=str(params[0].dtype),gradient=str(params[0].grad.dtype),autocast=amp,logits=str(out.logits.dtype),loss=str(out.loss.dtype),optimizer=types,token_type_ids='token_type_ids' in b,groups=len(opt.param_groups),checkpointing=m.is_gradient_checkpointing,dropouts=[l.p for l in m.modules() if isinstance(l,torch.nn.Dropout)]))
            del before,now
            if k%5==0:assess(k)
        rec.update(peak_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,elapsed=time.perf_counter()-start)
        steps.append(rec)
        if sample:
            pd.DataFrame(steps).to_csv(d/'steps.csv',index=False)
            pd.DataFrame(traces).to_csv(d/'eval.csv',index=False)
            status(stage='running',arm=d.name,step=k)
    assert all(torch.isfinite(p).all() for p in m.parameters())
    assert all(int(v['step'])==120 for v in opt.state.values())
    if frozen:assert checksum(m.deberta)==read(D/'model.json')['backbone']
    a=pd.DataFrame(steps);e=pd.DataFrame(traces)
    assert (a.head_step.dropna()>0).all() and (frozen or (a.body_step.dropna()>0).all())
    collapse=((e.accuracy_half.cummax()==1)&(e.accuracy_half<=.5)&(e.cls_dispersion<=.1*e.cls_dispersion.iloc[0])).any()
    passed=bool((e.accuracy_half.tail(5)==1).all() and e.loss.iloc[-1]<=.7*e.loss.iloc[0] and e.loss.tail(5).mean()<e.loss.head(5).mean() and not collapse)
    return dict(config=code,condition=c,attempt=attempt,precision='BF16' if amp else 'FP32',lr=lr,clip=clip,max_acc=e.accuracy_half.max(),final_acc=e.accuracy_half.iloc[-1],last5_min=e.accuracy_half.tail(5).min(),initial_loss=e.loss.iloc[0],final_loss=e.loss.iloc[-1],mean_grad=a.grad.mean(),clip_rate=a.clipped.mean(),initial_disp=e.cls_dispersion.iloc[0],final_disp=e.cls_dispersion.iloc[-1],final_sd=e.sd.iloc[-1],peak_mib=a.peak_mib.max(),reserved_mib=a.reserved_mib.max(),train_s=train_s,total_s=time.perf_counter()-start,collapse_after_perfect=bool(collapse),status='pass' if passed else 'fail')
def main():
    assert __debug__ and torch.cuda.is_available()
    assert sha(M/'pytorch_model.bin')==HASH
    (S/'pid.txt').write_text(str(os.getpid()))
    t=tokenizer()
    ix,y,inputs,info=select(t)
    meta=dict(protocol=sha(PROTO),source=sha(Path(__file__)),pilot=sha(Path('videberta_pilot.py')),revision=REV,torch=str(torch.__version__),transformers=transformers.__version__,seed=42,ix=ix.tolist(),labels=y.tolist(),inputs=info,gpu=torch.cuda.get_device_name(),model_hash=read(D/'model.json')['initial'])
    prev=read(S.parent/'videberta_stability_42'/'manifest.json')
    assert all(meta[k]==prev[k] for k in ['protocol','pilot','revision','seed','ix','labels','inputs','model_hash'])
    if (S/'manifest.json').exists():assert read(S/'manifest.json')==meta
    else:put(S/'manifest.json',meta)
    results=[]
    def pair(code,no):
        ok=False
        for c in ['raw','full']:
            d=S/f'{code}_{c}_{no}'
            if not (d/'result.json').exists():
                if d.exists():d.rename(S/(d.name+'_interrupted_'+str(time.time_ns())))
                d.mkdir()
                gc.collect();torch.cuda.empty_cache()
                free=torch.cuda.mem_get_info()[0]/2**20
                status(stage='start',arm=d.name,free_mib=free)
                print(timestamp(),d.name,free,flush=True)
                try:
                    if code=='E' and free<3200:raise torch.cuda.OutOfMemoryError('Less than 3200 MiB free for FP32')
                    row=run(code,c,no,t,inputs[c],y,ix,d)
                except torch.cuda.OutOfMemoryError as ex:
                    row=dict(config=code,condition=c,attempt=no,status='OOM',message=str(ex)[:300])
                put(d/'result.json',row)
            row=read(d/'result.json');results.append(row)
            ok|=row['status']=='pass'
            pd.DataFrame(results).to_csv(S/'summary.csv',index=False)
        return ok
    again=[code for code in CONFIG if pair(code,1)]
    # Exactly four runs, no extra repeat.
    status(stage='complete',repeated=[],eligible=again)
if __name__=='__main__':
    S.mkdir(exist_ok=True)
    lock=(S/'lock').open('a+b')
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    try:main()
    except BaseException as ex:
        status(stage='failed',reason=type(ex).__name__)
        raise
