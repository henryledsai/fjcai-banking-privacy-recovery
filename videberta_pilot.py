import sys,os,time,gc,hashlib
from videberta_data import *
import torch
from transformers import AutoModelForSequenceClassification,set_seed
from sklearn.metrics import brier_score_loss,log_loss,balanced_accuracy_score,accuracy_score
from evaluation import measure,choose_threshold,paired_auc_interval
from phobert_official import loader
ROOT={'smoke':D.parent/'videberta_smoke_42','sanity':D.parent/'videberta_sanity_42','medium':D.parent/'videberta_medium_pilot_42'}
HASH='535b69f2c722ea7dc0415bded1044861cba90ad0962863167fadbff2cc394ecc'
def read(f):return json.loads(f.read_bytes())
def model():
    set_seed(42)
    m,info=AutoModelForSequenceClassification.from_pretrained(M,trust_remote_code=False,local_files_only=True,num_labels=2,output_loading_info=True)
    assert set(info['missing_keys'])=={'classifier.bias','classifier.weight','pooler.dense.bias','pooler.dense.weight'}
    assert not info['mismatched_keys'] and not info['error_msgs']
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    assert m.is_gradient_checkpointing
    return m,info
def checksum(m):
    h=hashlib.sha256()
    for t in m.parameters():h.update(t.detach().cpu().numpy().tobytes())
    return h.hexdigest()
def verify():
    assert sha(M/'pytorch_model.bin')==HASH
    m,info=model()
    original=torch.load(M/'pytorch_model.bin',map_location='cpu',weights_only=True)
    for name,param in m.named_parameters():
        if name.startswith('deberta.'):
            assert torch.equal(param.detach(),original[name].float()) and torch.isfinite(param).all(),name
    count=lambda module:sum(t.numel() for t in module.parameters())
    cfg=dict(sha256={f.name:sha(f) for f in M.iterdir() if f.is_file()},backbone=checksum(m.deberta),head=checksum(m.classifier),initial=checksum(m),architecture=type(m).__name__,loading=info,encoder=count(m.deberta.encoder),embeddings=count(m.deberta.embeddings),word=count(m.get_input_embeddings()),base=count(m.deberta),total=count(m),pooler=count(m.pooler),classifier=count(m.classifier),gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),cuda=torch.version.cuda,bf16=torch.cuda.is_bf16_supported(including_emulation=False),revision=REV)
    assert cfg['bf16']
    save(D/'model.json',cfg)
    print(cfg)
def arrays(c):
    f=D/(c+'.npz')
    assert sha(f)==read(D/'run.json')['hashes'][f.name]
    with np.load(f) as z:return z['ids'],z['offset']
def batches(t,arr,ix,y,shuffle=False,bs=2):
    ids,off=arr
    rows=[ids[off[i]:off[i+1]].tolist() for i in ix]
    assert max(map(len,rows))<=256
    gen=torch.Generator().manual_seed(42) if shuffle else None
    dl=loader(t,rows,y[ix],gen)
    if bs==1:dl=torch.utils.data.DataLoader(dl.dataset,batch_size=1,shuffle=shuffle,generator=gen,collate_fn=dl.collate_fn)
    return dl
def validate_batch(b,t):
    x=b['input_ids']
    assert torch.equal(b['attention_mask'].bool(),x.ne(t.pad_token_id))
    assert (x[:,0]==t.cls_token_id).all() and (x.eq(t.sep_token_id).sum(1)==26).all()
    assert b['labels'].dtype==torch.long and b['labels'].min()>=0 and b['labels'].max()<=1
@torch.inference_mode()
def evaluate(m,t,arr,ix,y,bs):
    m.eval()
    logs=[];hidden=[]
    for b in batches(t,arr,ix,y,bs=bs):
        validate_batch(b,t)
        o=m(**b,output_hidden_states=True)
        logs.append(o.logits.float())
        hidden.append(o.hidden_states[-1][:,0].cpu().double())
    z=torch.cat(logs)
    assert z.shape==(len(ix),2) and torch.isfinite(z).all()
    h=torch.cat(hidden)
    assert torch.isfinite(h).all()
    p1=z.softmax(1)[:,1].cpu().numpy()
    prob=p1.astype(float)
    loss=float(torch.nn.functional.cross_entropy(z,torch.as_tensor(y[ix],device='cuda',dtype=torch.long)))
    stat=dict(n=len(ix),loss=loss,mean=prob.mean(),sd=prob.std(),minimum=prob.min(),maximum=prob.max(),distinct=len(np.unique(prob)),margin_sd=float((z[:,1]-z[:,0]).std(unbiased=False)),cls_dispersion=float(h.var(0,unbiased=False).sum().sqrt()/h.norm(dim=1).mean()),brier=brier_score_loss(y[ix],prob),logloss=log_loss(y[ix],prob),accuracy_half=accuracy_score(y[ix],prob>=.5))
    assert np.isfinite(list(stat.values())).all()
    return p1,stat
def train_one(c,mode,t,arr,idx,y,d,bs):
    torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
    m,_=model()
    assert checksum(m)==read(D/'model.json')['initial']
    m.cuda()
    opt=torch.optim.AdamW(m.parameters(),lr=2e-5,weight_decay=.01,foreach=False)
    calls=[]
    opt.register_step_post_hook(lambda *args:calls.append(1))
    tr,val=idx[:2]
    sanity=mode=='sanity'
    dl=batches(t,arr,tr,y,True,bs)
    steps=120 if sanity else len(tr)//16
    acc=16//bs
    probe=tr if sanity else val
    _,initial=evaluate(m,t,arr,probe,y,bs)
    trace=[dict(condition=c,step=0,**initial)]
    logs=[];seconds=0.
    for step in range(1,steps+1):
        m.train()
        if step==1 or sanity:it=iter(dl)
        torch.cuda.synchronize();tic=time.perf_counter()
        opt.zero_grad(set_to_none=True)
        losses=[]
        for j in range(acc):
            b=next(it)
            validate_batch(b,t)
            with torch.autocast('cuda',dtype=torch.bfloat16):
                out=m(**b)
                assert out.logits.shape==(bs,2) and torch.isfinite(out.logits).all() and torch.isfinite(out.loss)
                if j==0:torch.testing.assert_close(out.loss,torch.nn.functional.cross_entropy(out.logits.float(),b['labels']))
            losses.append(float(out.loss.detach()))
            (out.loss/acc).backward()
        watched={'backbone':m.deberta.encoder.layer[0].attention.self.query_proj.weight,'head':m.classifier.weight}
        before={k:v.detach().clone() for k,v in watched.items()}
        grad={k+'_grad':float(v.grad.norm()) for k,v in watched.items()}
        if step==1:assert min(grad.values())>0 and all(v.grad is not None for v in m.parameters())
        norm=float(torch.nn.utils.clip_grad_norm_(m.parameters(),1.,error_if_nonfinite=True,foreach=False))
        opt.step()
        assert len(calls)==step
        delta={k+'_delta':float((before[k]-v.detach()).norm()) for k,v in watched.items()}
        if step==1:assert min(delta.values())>0
        torch.cuda.synchronize();seconds+=time.perf_counter()-tic
        rec=dict(step=step,loss=np.mean(losses),norm=norm,clipped=int(norm>1),**grad,**delta)
        assert np.isfinite(list(rec.values())).all()
        logs.append(rec)
        if step==steps or (sanity and step%10==0):
            p1,end=evaluate(m,t,arr,probe,y,bs)
            trace.append(dict(condition=c,step=step,**end))
            if sanity and end['accuracy_half']>=.9 and end['loss']<=.7*initial['loss']:break
        if step%10==0:print(mode,c,step,rec['loss'],flush=True)
    assert all(torch.isfinite(v).all() for v in m.parameters())
    if not sanity:assert step==steps
    hist=pd.DataFrame(logs)
    hist.to_csv(d/f'{c}_steps.csv',index=False,mode='x')
    pd.DataFrame(trace).to_csv(d/f'{c}_trace.csv',index=False,mode='x')
    if sanity:
        pd.DataFrame(dict(row_index=tr,label=y[tr],probability=p1.astype(float))).to_csv(d/f'{c}_train.csv',index=False,mode='x')
    if not sanity:torch.save(m.state_dict(),d/(c+'.pt'))
    row=dict(condition=c,updates=step,train_loss=hist.loss.mean(),grad_mean=hist.norm.mean(),grad_max=hist.norm.max(),clip_rate=hist.clipped.mean(),seconds=seconds,allocated_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,final_loss=end['loss'],initial_loss=initial['loss'],accuracy_half=end['accuracy_half'])
    print(row,flush=True)
    return row,p1
def pilot(mode,bs=2):
    assert mode in ROOT and bs in (1,2) and __debug__
    if mode in ['sanity','medium']:assert read(ROOT['smoke']/'run.json')['audit']=='passed'
    if mode=='medium':assert read(ROOT['sanity']/'run.json')['audit']=='passed'
    assert sha(M/'pytorch_model.bin')==HASH
    d=ROOT[mode]
    if mode=='sanity' and d.exists():
        d=d/'diagnostic_replay'
    d.mkdir(exist_ok=False)
    y,idx,frames,split,meta=data(mode if mode!='sanity' else 'prepare')
    del frames
    if mode=='sanity':
        tr=np.asarray(read(Path('runs/phobert_official_seed42/sanity.json'))['rows'])
        assert np.array_equal(tr,np.concatenate([idx[0][y[idx[0]]==i][:8] for i in [0,1]]))
        idx=(tr,tr)
        split=pd.DataFrame(dict(seed=42,partition='train',row_index=tr))
        meta.update(mode='sanity',sizes=[16])
    split.to_csv(d/'split_indices.csv',index=False)
    meta.update(protocol=sha(Path('VIDEBERTA_PILOT_PROTOCOL.md')),source=sha(Path(__file__)),data_code=sha(Path('videberta_data.py')),pid=os.getpid(),batch=bs,accumulate=16//bs,lr=2e-5,weight_decay=.01,clip=1.,precision='bf16',start=time.time(),status='running')
    save(d/'run.json',meta)
    t=tokenizer()
    hist=[];valp={};ts={}
    for c in ['raw','full']:
        row,pr=train_one(c,mode,t,arrays(c),idx,y,d,bs)
        hist.append(row)
        gc.collect();torch.cuda.empty_cache()
        if mode!='sanity':
            valp[c]=pr
            ts[c]=choose_threshold(y[idx[1]],pr)
    pd.DataFrame(hist).to_csv(d/'training_history.csv',index=False)
    if mode!='sanity':
        save(d/'locked.json',dict(thresholds=ts,weights={c:sha(d/(c+'.pt')) for c in ts}))
        scores=[];test=[]
        for part,ix in zip(['validation','test'],idx[1:]):
            rows=[]
            for c in ts:
                if part=='validation':pr=valp[c]
                else:
                    m,_=model()
                    m.load_state_dict(torch.load(d/(c+'.pt'),weights_only=True,map_location='cpu'))
                    pr,diag=evaluate(m.cuda(),t,arrays(c),ix,y,bs)
                    save(d/(c+'_test.json'),diag)
                    test.append(pr)
                    del m
                    torch.cuda.empty_cache()
                yy=y[ix];threshold=ts[c]
                rows.append(pd.DataFrame(dict(condition=c,seed=42,row_index=ix,label=yy,threshold=threshold,probability=pr.astype(float))))
                scores.append(dict(condition=c,part=part,accuracy=np.mean((pr>=threshold)==yy),brier=brier_score_loss(yy,pr.astype(float)),logloss=log_loss(yy,pr.astype(float)),**measure(yy,pr,threshold)))
            pd.concat(rows).to_csv(d/f'{part}_probabilities.csv',index=False)
        pd.DataFrame(scores).to_csv(d/'metrics.csv',index=False)
        save(d/'paired.json',paired_auc_interval(y[idx[2]],*test,42,200))
    if mode=='sanity':
        meta['criteria_met']=all(x['accuracy_half']>=.9 and x['final_loss']<=.7*x['initial_loss'] for x in hist)
    meta.update(status='pending_audit',end=time.time())
    save(d/'run.json',meta)
if __name__=='__main__':
    if sys.argv[1]=='verify':verify()
    else:pilot(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2)
