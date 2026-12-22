"""B3.4.1. CPU only. Run from project root, .venv with -B."""
from b34_probe import *
from threadpoolctl import threadpool_info
import sklearn,scipy
D=Path('runs/extended_attribute_b3_4_1_recovery')
C=Path('runs/extended_attribute_b3_4_complete')
DOC=Path('EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md')
LOCK=D/'locked_protocol_v2.json'
H='80b64210509a2f007a4eec0157ace7753a30c9c8b86675f2747726ce1f4c0db4'
wanted=[('videberta','first','married',s,'raw') for s in [43,44]]+[('videberta','mean','married',s,'raw') for s in seeds]+[('videberta','mean','married',42,'full'),('videberta','mean','occupation',42,'raw')]+[('xlmr','first','occupation',s,'raw') for s in seeds]
def tuples(df,cols=K):return set(df[cols].itertuples(index=False,name=None))
def rep(k):return k[0],k[2],tag(k[4],k[3]),k[1]
def folder(k):return D/'probes'/ident(*k)
def predpath(k,part):return D/('recovery_'+part+'_probabilities')/(ident(*k)+'.csv.gz')
def monitor(stage,**kw):
    row=dict(utc=now(),stage=stage,**resources(),**kw)
    put(D/'progress.json',row)
    with (D/'events.jsonl').open('a') as log:print(json.dumps(row),file=log)
    print(row,flush=True)
def historical():
    assert sha(N/'manifest.json')==H
    man=read(N/'manifest.json')
    # Old GPU arrays are opened only in checked_embedding, for explicitly approved keys.
    check({p:h for p,h in man['files'].items() if not ('/gpu/' in p and p.endswith('.npy'))})
    check(man['reports']);check(man['code'])
    lock=verify();assert sourcecheck()==lock['sources']
    check(lock['inputs']);check(lock['smoke'])
    old=load(N/'metrics_144.csv');fail=load(N/'failed_probes.csv');conv=load(N/'convergence.csv')
    audit=read(N/'audit.json');seal=read(N/'models_locked.json')
    assert len(fail)==10 and len(conv)==144 and len(old)==134
    assert tuples(fail)==tuples(conv[~conv.passed])==set(map(tuple,audit['missing']))==set(wanted)
    assert tuples(old)==tuples(conv[conv.passed])==set(keys())-set(wanted)
    assert set(seal['fits'])=={(root(k)/'fit.json').as_posix() for k in tuples(old)}
    assert set(seal['failures'])=={(root(k)/'failure.json').as_posix() for k in wanted}
    assert fail.max_iter.eq(1000).all() and len(load(OLD/'ablation_12.csv'))==12
    for part in ['validation','test']:
        assert set((N/(part+'_probabilities')).glob('*.csv.gz'))=={proba(k,part) for k in tuples(old)}
    for k in wanted:
        a=read(root(k)/'failure.json')
        assert tuple(a['probe'])==k and '1000 iteration(s)' in a['error'] and 'TOTAL NO. OF ITERATIONS REACHED LIMIT' in a['error']
        assert not any((root(k)/p).exists() for p in ['test.json','fit.json','pipeline.joblib'])
    for file,n in [('paired_main_72',63),('paired_secondary',39)]:
        q=load(N/(file+'.csv'))
        assert len(q)==len(tuples(q,K[:-1]))==n and not tuples(q,K[:-1])&{k[:-1] for k in wanted}
    assert len(load(N/'embedding_manifest.csv'))==96
    assert np.array_equal(np.load(N/'row_index.npy'),np.arange(80000))
    assert lock['features']==schema and lock['classes']==cfg['classes']
    return dict(manifest=H,old=lock['sources'],old_lock=sha(L),seal=sha(N/'models_locked.json'),old_metrics=350,ablation=12)
def checked_embedding(key,ix=None):
    f,t,name,p=key
    assert key in set(map(rep,wanted))
    files=read(N/'manifest.json')['files']
    d=cert(f,t).parent/name
    diag=read(d/'serialization.json')
    assert [diag[i] for i in ['family','target','representation']]==[f,t,name]
    assert diag['tokenizer']=={'xlmr':'XLMRobertaTokenizerFast','videberta':'DebertaV2TokenizerFast'}[f]
    assert diag['source']==sha(inputpath(t,name)) and list(pd.read_pickle(inputpath(t,name)))==schema[t] and len(schema[t])==13 and t not in schema[t]
    assert read(cert(f,t))['after']==read(cert(f,t))['before']==models[f]['backbone']
    meta=load(N/'embedding_manifest.csv').set_index(['family','target','representation','pooling']).loc[key]
    assert meta.row_hash==sha(N/'row_index.npy') and (meta.rows,meta.width,meta['dtype'])==(80000,768,'float32')
    h=hashlib.sha256()
    if ix is not None:x=np.empty((len(ix),768),np.float64)
    for a in range(0,80000,4000):
        info=read(d/f'{a}.json');path=d/f'{a}_{p}.npy'
        assert info['ids']==diag['id_sha256'] and info['backbone']==models[f]['backbone'] and info['offset']==a
        assert files[path.as_posix()]==info['hash'][p]==sha(path)
        v=np.load(path,mmap_mode='r',allow_pickle=False)
        assert v.shape==(4000,768) and v.dtype==np.float32 and np.isfinite(v).all()
        h.update(memoryview(v))
        if ix is not None:
            sel=(ix>=a)&(ix<a+4000)
            x[sel]=v[ix[sel]-a]
        del v
    assert h.hexdigest()==meta.sha256
    if ix is not None:return x
    return dict(key=key,sha256=meta.sha256,serialization=diag['id_sha256'],tokenizer=diag['tokenizer'],row_hash=meta.row_hash,revision=models[f]['revision'])
def initial():
    D.mkdir(exist_ok=True)
    monitor('preflight')
    hist=historical()
    assert not LOCK.exists()
    for sub in ['probes','recovery_validation_probabilities','recovery_test_probabilities','confusion_matrices','bootstrap']:(D/sub).mkdir(exist_ok=True)
    matrices=[];blocked={}
    for key in sorted(set(map(rep,wanted))):
        try:
            f=key[0]
            assert read(L)['models'][f]==models[f]
            check({p:h for p,h in models[f]['files'].items() if not p.endswith(('.bin','.safetensors'))})
            matrices.append(checked_embedding(key))
        except Exception:
            blocked[str(key)]=traceback.format_exc()
    diff=[]
    for k in wanted:
        f,p,t,s,c=k
        before=lr(f,s);after=lr(f,s);after[-1].set_params(max_iter=5000)
        assert before[-1].max_iter==1000 and after[-1].get_params()==dict(before[-1].get_params(),max_iter=5000)
        assert sklearn.__version__==models[f]['environment'][2] and not after[-1].warm_start
        y,(tr,va,te)=xy(k)
        assert len(set(y))==len(cfg['classes'][str(s)]['labels'][t])
        assert np.array_equal(y,labels(t,s,pd.read_csv(pilot.p.DATASET,usecols=[t])))
        for part,ix in [('validation',va),('test',te)]:
            frame=load((pilot.R if part=='validation' else OLD)/(part+'_probabilities')/f'{t}_primary_LR_raw_{s}.csv.gz')
            assert np.array_equal(frame.row_index,ix) and np.array_equal(frame.label,y[ix])
        diff.append(dict(zip(K,k),parameter='max_iter',original=1000,recovery=5000,original_test=False))
    csv(D/'protocol_difference.csv',diff)
    put(LOCK,dict(utc=now(),protocol=sha(DOC),sources=hist,approved=wanted,matrices=matrices,blocked=blocked,features=schema,classes=cfg['classes'],scaler=before[0].get_params(),params={ident(*k):dict(lr(k[0],k[3])[-1].get_params(),max_iter=5000) for k in wanted},bootstrap=dict(reps=2000,seed='[seed,3]',paired=True,stratified=True,method='percentile linear',ci=.95),code=hashes([__file__,'b34_probe.py','b34_common.py','b34_audit.py','bootstrap_b33.py','audit_b33.py','pilot_b32.py',D/'protocol_difference.csv']),environment=dict(python=platform.python_version(),numpy=np.__version__,sklearn=sklearn.__version__,pandas=pd.__version__,scipy=scipy.__version__,blas=threadpool_info(),system=platform.platform(),**resources())))
    (D/'locked_protocol_v2.sha256').write_text(sha(LOCK))
    monitor('locked',matrices=len(matrices),blocked=blocked,lock=sha(LOCK))
def locked():
    assert sha(LOCK)==(D/'locked_protocol_v2.sha256').read_text()
    x=read(LOCK);check(x['code']);assert sha(DOC)==x['protocol'] and list(map(tuple,x['approved']))==wanted
    return x

