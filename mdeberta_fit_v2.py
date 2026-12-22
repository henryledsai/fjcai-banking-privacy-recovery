"""Run with Start-MDEBERTA-V2.ps1 from the project root."""
import os,sys,time,json,hashlib,datetime,msvcrt,warnings
from pathlib import Path
seed=int(sys.argv[1])
assert seed in (42,43,44)
D=Path(f'runs/mdeberta_frozen_probe_seed{seed}')
D.mkdir(exist_ok=True)
lock=(D/'runner.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
os.environ.update(HF_HUB_OFFLINE='1',PYTHONUTF8='1',OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4')
import mdeberta_data as vd, mdeberta_data as vi
from mdeberta_smoke import peak_ram
from types import SimpleNamespace
o=SimpleNamespace(digest=vd.sha,REV=vd.REV,ROOT=vd.D,p=SimpleNamespace(MODEL_ID=vd.MODEL,PARTITIONS=vd.PARTS))
import pandas as pd,numpy as np,torch,joblib,sklearn,transformers
from transformers import AutoModel
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import balanced_accuracy_score,brier_score_loss,log_loss
from evaluation import choose_threshold,measure,paired_auc_interval
from protocol import LABELS,IDENTITY
def now():return datetime.datetime.now().astimezone().isoformat()
def read(f):return json.loads(f.read_bytes())
def put(f,v):
    tmp=f.with_suffix('.tmpjson')
    tmp.write_text(json.dumps(v,indent=2,default=str),encoding='utf8')
    tmp.replace(f)
def state(stage,**kw):
    put(D/'progress.json',dict(pid=os.getpid(),start=start,time=now(),stage=stage,**kw))
    print(now(),stage,kw,flush=True)
def commit(f,v):
    if f.exists():assert read(f)==v
    else:put(f,v)
def digest(m):
    h=hashlib.sha256()
    for t in m.parameters():h.update(t.detach().cpu().numpy().tobytes())
    return h.hexdigest()
def out(f,df):
    tmp=f.with_name('pending_'+f.name)
    df.to_csv(tmp,index=False)
    if f.exists():assert o.digest(tmp)==o.digest(f)
    else:tmp.rename(f)
def metrics(y,p,t):
    return dict(**measure(y,p,t),accuracy=np.mean((p>=t)==y),brier=brier_score_loss(y,p),logloss=log_loss(y,p),sd=p.std(),distinct=len(np.unique(p)))
@torch.inference_mode()
def extract(m,tok,frames):
    manifest={}
    for c in ('raw','full'):
        flat,offset=vi.ids(D,c)
        for a in range(0,80000,4000):
            done=D/f'{c}_{a}.json'
            if done.exists():row=read(done)
            else:
                state('encoding',condition=c,offset=a)
                tic=time.perf_counter()
                ids=[flat[offset[i]:offset[i+1]].tolist() for i in range(a,a+4000)]
                enc=time.perf_counter()-tic
                tic=time.perf_counter()
                torch.cuda.reset_peak_memory_stats()
                arrays={'first':[],'mean':[]}
                for b in range(0,len(ids),16):
                    batch=tok.pad([dict(input_ids=v) for v in ids[b:b+16]],padding=True,return_tensors='pt').to('cuda')
                    x=batch.input_ids
                    mask=batch.attention_mask.bool()
                    assert x.shape[1]<=256 and torch.equal(mask,x.ne(tok.pad_token_id))
                    assert x[:,0].eq(tok.cls_token_id).all() and (x.eq(tok.sep_token_id).sum(1)==26).all()
                    keep=mask & x.ne(tok.cls_token_id) & x.ne(tok.sep_token_id)
                    assert (keep.sum(1)==mask.sum(1)-27).all() and (keep.sum(1)>0).all()
                    h=m(**batch).last_hidden_state
                    assert not h.requires_grad and h.dtype==torch.float32
                    arrays['first'].append(h[:,0].cpu().numpy())
                    arrays['mean'].append(((h*keep.unsqueeze(-1)).sum(1)/keep.sum(1,keepdim=True)).cpu().numpy())
                row=dict(condition=c,first_row=a,stop=a+4000,encode_s=enc,forward_pool_s=time.perf_counter()-tic,peak_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,files={})
                for k,v in arrays.items():
                    mat=np.concatenate(v)
                    assert mat.shape==(4000,768) and np.isfinite(mat).all()
                    f=D/f'{c}_{k}_{a}.npy'
                    if f.exists():assert np.array_equal(np.load(f),mat)
                    else:
                        tmp=D/'pending.npy'
                        np.save(tmp,mat)
                        tmp.rename(f)
                    row['files'][f.name]=o.digest(f)
                put(done,row)
            for f,h in row['files'].items():assert o.digest(D/f)==h
            manifest[done.stem]=row
    return manifest
def run():
    assert __debug__ and torch.cuda.is_available()
    ref=read(o.ROOT/'run.json')
    assert ref['status']=='passed' and ref['source']==vd.sha(Path('mdeberta_data.py'))
    assert read(Path('runs/mdeberta_smoke_42/run.json'))['status']=='passed'
    assert vd.sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md'))==read(vd.D/'locked_v2.json')['protocol']
    for name,h in read(vd.D/'model.json')['sha256'].items():assert vd.sha(vd.M/name)==h
    assert o.REV==ref['revision'] and ref['model']==o.p.MODEL_ID
    assert ref['serialization']==vd.SER==read(vd.D/'locked_v2.json')['serialization']
    config=dict(serialization=vd.SER,inputs=vd.sha(Path('mdeberta_data.py')),protocol=o.digest(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md')),source=o.digest(Path(__file__)),seed=seed,revision=o.REV,checkpoint=o.p.MODEL_ID,torch=str(torch.__version__),transformers=transformers.__version__,sklearn=sklearn.__version__,gpu=torch.cuda.get_device_name(),batch=16,shape=[80000,768],dtype='float32',order='original row_index ascending',lr=LogisticRegression(C=1,solver='lbfgs',max_iter=5000,random_state=seed).get_params())
    commit(D/'config_v2.json',config)
    state('loading')
    y,parts,frames,split,meta=vi.data(seed)
    tok=vd.tokenizer()
    pd.testing.assert_frame_equal(split,pd.read_csv('runs/final_reconstruction/split_indices.csv').query('seed==@seed').reset_index(drop=True))
    assert config['lr']==dict(read(Path(f'runs/phobert_frozen_probe_seed{seed}/config.json'))['lr'],max_iter=5000)
    assert tok.padding_side=='right'
    for k in ['dataset_sha256','baseline_split_sha256','feature_order','noise_scheme','sigma']:assert meta[k]==ref[k]
    assert not set(meta['feature_order'])&set(IDENTITY+LABELS)
    commit(D/'inputs.json',dict(raw_ids=vd.sha(vd.D/'raw.npz'),full_ids=vd.sha(vd.D/f'full_{seed}.npz')))
    for c in ['raw','full']:
        expected=next(r['sha256'] for r in read(vd.D/'locked_v2.json')['inputs'] if r['seed']==seed and r['condition']==c)
        assert expected==read(D/'inputs.json')[c+'_ids']
    if seed!=42:
        old=D.parent/'mdeberta_frozen_probe_seed42'
        prior=read(old/'run.json')
        assert prior['audit']=='passed' and read(old/'inputs.json')['raw_ids']==read(D/'inputs.json')['raw_ids']
        for k in ('source','inputs','protocol','checkpoint','revision','batch','dtype','shape','order','torch','transformers'):
            assert prior[k]==config[k]
        assert read(old/'pretrained.json')['sha256']==read(vd.D/'model.json')['backbone']
        import shutil
        for key,row in read(old/'manifest_v2.json')['chunks'].items():
            if row['condition']!='raw':continue
            for name,h in row['files'].items():
                assert vd.sha(old/name)==h
                if not (D/name).exists():
                    shutil.copyfile(old/name,D/'copy.tmp')
                    (D/'copy.tmp').rename(D/name)
                assert vd.sha(D/name)==h
            commit(D/(key+'.json'),dict(row,reused_from=str(old),encode_s=0,forward_pool_s=0,peak_mib=0,reserved_mib=0))
    assert split.row_index.nunique()==len(split)==80000
    for part,i in zip(o.p.PARTITIONS,parts):assert np.array_equal(i,split[split.partition==part].row_index)
    out(D/'split_indices.csv',split)
    torch.manual_seed(seed)
    m,info=AutoModel.from_pretrained(vd.M,trust_remote_code=False,local_files_only=True,use_safetensors=False,weights_only=True,output_loading_info=True)
    assert not info['missing_keys'] and not info['mismatched_keys'] and not hasattr(m,'classifier') and getattr(m,'pooler',None) is None
    m.requires_grad_(False).eval().cuda()
    assert not any(t.requires_grad for t in m.parameters()) and not any(l.training for l in m.modules())
    before=digest(m)
    assert before==read(vd.D/"model.json")["backbone"]
    commit(D/'pretrained.json',dict(sha256=before,**{k:meta[k] for k in ['dataset_sha256','baseline_split_sha256','feature_order','noise_scheme','sigma']}))
    manifest=extract(m,tok,frames)
    if seed==42:assert manifest==read(D/'manifest.json')['chunks']
    assert digest(m)==before
    commit(D/'manifest_v2.json',dict(config=config,backbone_sha256_before=before,backbone_sha256_after=digest(m),chunks=manifest))
    del m,frames
    torch.cuda.empty_cache()
    tr,val,te=parts
    def matrix(key):return np.concatenate([np.load(D/f'{key}_{a}.npy') for a in range(0,80000,4000)]).astype('float64')
    stats=[]; variances=[]; locks={}; rows=[]; scores=[]
    def predict(key,i,model,X,part,t=None):
        p=model.predict_proba(X[i])[:,1]
        assert np.isfinite(p).all() and np.array_equal(model.classes_,[0,1])
        if t is None:t=choose_threshold(y[i],p)
        rows.append(pd.DataFrame(dict(key=key,seed=seed,row_index=i,label=y[i],probability=p,threshold=t)))
        scores.append(dict(key=key,part=part,**metrics(y[i],p,t)))
        return float(t)
    for method in ['first','mean']:
        for c in ['raw','full']:
            key=c+'_'+method
            state('diagnostics_fit',key=key)
            X=matrix(key)
            assert np.isfinite(X).all()
            var=X.var(0)
            variances.append(pd.DataFrame(dict(key=key,dimension=np.arange(768),variance=var)))
            eig=np.linalg.eigvalsh(np.cov(X,rowvar=False))
            w=eig[eig>0];w/=w.sum()
            z=X[val[:512]]
            norms=np.linalg.norm(z,axis=1)
            unit=z/norms[:,None]
            norm=np.linalg.norm(X,axis=1)
            stats.append(dict(key=key,distinct_vectors=len(np.unique(X.astype(np.float32),axis=0)),n=len(X),width=X.shape[1],mean=X.mean(),sd=X.std(),norm=norm.mean(),norm_sd=norm.std(),variance_min=var.min(),variance_max=var.max(),near_constant=int((var<=1e-12).sum()),effective_rank=np.exp(-w@np.log(w)),cosine512=((unit.sum(0)**2).sum()-512)/(512*511),dispersion512=z.var(0).sum()**.5/norms.mean(),dispersion=var.sum()**.5/norm.mean(),nonfinite=0))
            f=D/(key+'.joblib')
            if not f.exists():
                pipe=make_pipeline(StandardScaler(),LogisticRegression(C=1,solver='lbfgs',max_iter=5000,random_state=seed))
                with warnings.catch_warnings():
                    warnings.simplefilter('error',ConvergenceWarning)
                    tic=time.perf_counter()
                    pipe.fit(X[tr],y[tr])
                    elapsed=time.perf_counter()-tic
                joblib.dump((pipe,elapsed),D/'pending.joblib')
                (D/'pending.joblib').rename(f)
            pipe,elapsed=joblib.load(f)
            assert pipe[0].n_samples_seen_==len(tr)
            threshold=predict(key,val,pipe,X,'validation')
            locks[key]=dict(threshold=threshold,sha256=o.digest(f),iterations=int(pipe[1].n_iter_[0]),fit_seconds=elapsed)
            del X,pipe
    for name,df in [('embedding_stats',pd.DataFrame(stats)),('variance',pd.concat(variances)),('validation_probabilities',pd.concat(rows))]:
        if not (D/(name+'.csv')).exists():out(D/(name+'.csv'),df)
    commit(D/'locked.json',dict(serialization=vd.SER,models=locks,protocol=config['protocol']))
    state('locked',count=len(locks))
    rows=[]
    for key,rec in read(D/'locked.json')['models'].items():
        f=D/(key+'.joblib')
        assert o.digest(f)==rec['sha256']
        predict(key,te,joblib.load(f)[0],matrix(key),'test',rec['threshold'])
    ci=[]
    for method in ['first','mean']:
        p=[df.probability.to_numpy() for df in rows if df.key.iloc[0].endswith(method)]
        ci.append(dict(method=method,**paired_auc_interval(y[te],*p,seed,200)))
    out(D/'test_probabilities.csv',pd.concat(rows))
    out(D/'metrics.csv',pd.DataFrame(scores))
    out(D/'paired.csv',pd.DataFrame(ci))
    put(D/'run.json',dict(**config,status='pending_audit',finished=now(),peak_ram_mib=peak_ram()))
    state('pending_audit')
start=now()
(D/'pid.txt').write_text(str(os.getpid()))
try:
    if not (D/'run.json').exists():run()
except BaseException as ex:
    state('failed',error=type(ex).__name__)
    raise
