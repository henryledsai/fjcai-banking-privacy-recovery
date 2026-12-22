from b3_common import *
import warnings,joblib,gc
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits

def splitdata():
    s=b.load('split_indices.csv')
    d,_,h=b.p.load_data(b.p.DATASET)
    assert h==conf()['b2']['data']
    return s,b.labels(d)
def describe(x):
    n=np.linalg.norm(x,axis=1)
    sd=x.std(axis=0,dtype='float64')
    distinct=len(np.unique(x.view('V3072').reshape(-1)))
    assert sd.max()>0 and n.mean()>0
    return dict(rows=len(x),width=x.shape[1],dtype=str(x.dtype),distinct=distinct,
                mean=float(x.mean(dtype='float64')),std=float(x.std(dtype='float64')),
                relative_dispersion=float(np.linalg.norm(sd)/n.mean()),nonfinite=0)
def pre(probe):
    f,p,y,seed,c=probe
    return R/f/'probes'/ident(*probe)
def fit(f):
    s,ys=splitdata()
    warnings.simplefilter('error',ConvergenceWarning)
    cfg=conf()['models'][f]
    before=read(R/f/'backbone.json')
    assert before['before']==before['after']==cfg['backbone']
    check(before['records'])
    failed=[]
    manifest=[]
    count=0
    for name in T:
        for p in ['first','mean']:
            x=emb(f,name,p)
            d=R/f/name
            statfile=d/(p+'_stats.json')
            checksum=hashlib.sha256(memoryview(x)).hexdigest()
            if not statfile.exists():
                put(statfile,dict(family=f,representation=name,pooling=p,sha256=checksum,
                   row_index_sha256=sha(R/'row_index.npy'),**describe(x)))
            stats=read(statfile)
            assert stats['sha256']==checksum
            manifest.append(stats)
            for k in expected():
                fam,pool,target,seed,c=k
                if fam!=f or pool!=p or tag(c,seed)!=name:continue
                count+=1
                root=pre(k)
                root.mkdir(exist_ok=True,parents=True)
                file=root/'fit.json'
                if file.exists():
                    record=read(file)
                    assert record['matrix']==checksum
                    check(record['files'])
                    continue
                state('probe_fit',A.index(f)*22+20+2*(count-1)/24,family=f,probe=count)
                tr,va,_=b.indices(s,seed)
                X=x[tr].astype('float64')
                y=ys[target]
                model=make_pipeline(StandardScaler(),LogisticRegression(C=1,solver='lbfgs',
                    max_iter=cfg['lr']['max_iter'],tol=1e-4,random_state=seed))
                assert model[-1].get_params()==dict(cfg['lr'],random_state=seed)
                start=time.perf_counter()
                try:model.fit(X,y[tr])
                except ConvergenceWarning as exc:
                    put(root/'convergence_failure.json',dict(error=str(exc),probe=k))
                    failed.append(k)
                    continue
                duration=time.perf_counter()-start
                np.testing.assert_allclose(model[0].mean_,X.mean(axis=0),atol=1e-12)
                assert model[0].n_samples_seen_==48000 and model[-1].classes_.tolist()==[0,1]
                del X
                prob=model.predict_proba(x[va].astype('float64'))[:,1]
                b.valid(prob)
                th=b.ev.choose_threshold(y[va],prob)
                assert np.isfinite(th)
                joblib.dump(model,root/'pipeline.joblib')
                np.save(root/'validation.npy',prob)
                put(file,dict(zip(K,k),matrix=checksum,threshold=th,fit_seconds=duration,
                    n_iter=int(model[-1].n_iter_[0]),peak_ram_mib=ram(),validation_auc=b.ev.roc_auc_score(y[va],prob),
                    files=hashes([root/'pipeline.joblib',root/'validation.npy']),utc=now()))
            del x
            gc.collect()
    csv(R/f/'embedding_manifest.csv',manifest)
    assert not failed,failed
    assert count==24
    state('fit_complete',22*(1+A.index(f)),family=f,probes=count)
def score():
    lock=conf()
    check(lock['hashes']);check(lock['inputs'])
    records=[]
    s,ys=splitdata()
    for k in expected():
        rec=read(pre(k)/'fit.json')
        assert tuple(rec[col] for col in K)==k
        check(rec['files'])
        v=np.load(pre(k)/'validation.npy')
        b.valid(v)
        va=b.indices(s,k[3])[1]
        assert rec['threshold']==b.ev.choose_threshold(ys[k[2]][va],v)
        records.append(rec)
    sealed=R/'models_locked.json'
    if not sealed.exists():
        put(sealed,dict(utc=now(),probes=records,lock=sha(R/'locked.json')))
    assert read(sealed)['probes']==records and read(sealed)['lock']==sha(R/'locked.json')
    csv(R/'validation_thresholds.csv',[{a:v for a,v in row.items() if a!='files'} for row in records])
    for i,f in enumerate(A):
        for name in T:
            for p in ['first','mean']:
                candidates=[k for k in expected() if k[:2]==(f,p) and tag(k[4],k[3])==name]
                x=None
                for k in candidates:
                    root=pre(k)
                    if (root/'test.json').exists():
                        check(read(root/'test.json')['hashes'])
                        continue
                    if x is None:x=emb(f,name,p)
                    rec=read(root/'fit.json')
                    assert hashlib.sha256(memoryview(x)).hexdigest()==rec['matrix']
                    te=b.indices(s,k[3])[2]
                    prob=joblib.load(root/'pipeline.joblib').predict_proba(x[te].astype('float64'))[:,1]
                    b.valid(prob)
                    np.save(root/'test.npy',prob)
                    put(root/'test.json',dict(hashes=hashes([root/'test.npy']),utc=now()))
                del x
        state('test_scored',89+i,family=f)

def interval(k,y,raw,full):
    return dict(zip(K[:-1],k),raw=b.ev.roc_auc_score(y,raw),full=b.ev.roc_auc_score(y,full),
                **b.ev.paired_auc_interval(y,raw,full,k[-1],200))
def audit():
    s,ys=splitdata()
    check(conf()['hashes']);check(conf()['inputs'])
    b.verify_lock();check(read(b.R/'run.json')['hashes'])
    seal=read(R/'models_locked.json')
    assert seal['lock']==sha(R/'locked.json') and len(seal['probes'])==96
    assert np.array_equal(np.load(R/'row_index.npy'),np.arange(80000))
    metrics=[]; pairs=[]; costs=[]; diag=[]; manifests=[]
    for f in A:
        cert=read(R/f/'backbone.json')
        check(cert['records'])
        assert cert['before']==cert['after']==conf()['models'][f]['backbone']
        manifest=load(R/f/'embedding_manifest.csv')
        for name in T:
            d=R/f/name
            item=read(d/'serialization.json')
            diag.append(item)
            chunks=[read(d/f'{i}.json') for i in range(0,80000,4000)]
            for p in ['first','mean']:
                x=emb(f,name,p)
                meta=read(d/(p+'_stats.json'))
                assert hashlib.sha256(memoryview(x)).hexdigest()==meta['sha256']
                assert sha(R/'row_index.npy')==meta['row_index_sha256']
                for k in expected():
                    if k[:2]!=(f,p) or tag(k[-1],k[-2])!=name:continue
                    root=pre(k)
                    fitrec=read(root/'fit.json')
                    assert fitrec==seal['probes'][expected().index(k)]
                    assert fitrec['matrix']==meta['sha256']
                    check(fitrec['files']);check(read(root/'test.json')['hashes'])
                    assert read(root/'test.json')['utc']>=seal['utc']
                    model=joblib.load(root/'pipeline.joblib')
                    tr,va,te=b.indices(s,k[-2])
                    np.testing.assert_allclose(model[0].mean_,x[tr].mean(axis=0,dtype=np.float64),atol=1e-11)
                    np.testing.assert_allclose(model.predict_proba(x[va].astype('float64'))[:,1],
                                               np.load(root/'validation.npy'),atol=1e-12,rtol=0)
                manifests.append(meta)
                del x
            costs.append(dict(family=f,representation=name,encode_s=item['encode_seconds'],
                 forward_pool_s=sum(z['seconds'] for z in chunks),peak_ram_mib=cert['peak_ram_mib'],
                 peak_mib=max(z['allocated_mib'] for z in chunks),reserved_mib=max(z['reserved_mib'] for z in chunks),
                 min_batch=min(z['batch'] for z in chunks),max_repeat_error=max(z['repeat_max'] for z in chunks),
                 fit_s=sum(z['fit_seconds'] for z in seal['probes'] if z['family']==f and tag(z['condition'],z['seed'])==name),
                 fit_ram_mib=max(z['peak_ram_mib'] for z in seal['probes'] if z['family']==f)))
    csv(R/'embedding_manifest.csv',manifests)
    csv(R/'computational_cost.csv',costs)
    csv(R/'serialization_diagnostics.csv',diag)
    csv(S/'field_diagnostics.csv',pd.concat([load(R/f/n/'fields.csv').assign(family=f,representation=n) for f in A for n in T]))
    state('probabilities',94)
    for part,idx in [('validation',1),('test',2)]:
        path=R/(part+'_probabilities.csv.gz')
        temp=path.with_suffix('.partial')
        for i,k in enumerate(expected()):
            root=pre(k)
            rec=read(root/'fit.json')
            ix=b.indices(s,k[-2])[idx]
            y=ys[k[2]][ix]
            p=np.load(root/(part+'.npy'))
            frame=b.predictions(dict(zip(K,k)),ix,y,p,rec['threshold'])
            frame.to_csv(temp,index=False,compression={'method':'gzip','compresslevel':2},header=i==0,mode='w' if not i else 'a')
            if idx==2:
                metrics.append(dict(zip(K,k),**b.metrics(y,p,rec['threshold'])))
                if k[-1]=='full':
                    pairs.append(interval(k[:-1],y,np.load(pre((*k[:-1],'raw'))/'test.npy'),p))
        replace(temp,path)
    csv(R/'metrics_96.csv',metrics)
    csv(R/'paired_intervals_48.csv',pairs)
    state('recompute',97)
    m=load(R/'metrics_96.csv').set_index(K)
    ci=load(R/'paired_intervals_48.csv').set_index(K[:-1])
    ht=load(R/'validation_thresholds.csv').set_index(K)
    assert m.index.is_unique and ht.index.is_unique and ci.index.is_unique and len(m)==len(ht)==96 and len(ci)==48
    for part,idx in [('validation',1),('test',2)]:
        groups=pd.read_csv(R/(part+'_probabilities.csv.gz'),chunksize=16000,float_precision='round_trip')
        count=0
        for k,z in zip(expected(),groups,strict=True):
            assert len(z)==16000 and not z.isna().any().any()
            assert all(z[a].eq(v).all() for a,v in zip(K,k))
            ix=b.indices(s,k[-2])[idx]
            y=ys[k[2]][ix]
            np.testing.assert_array_equal(ix,z.row_index)
            np.testing.assert_array_equal(y,z.label)
            p=z.probability.values
            b.valid(p)
            np.testing.assert_array_equal(p,np.load(pre(k)/(part+'.npy')))
            th=ht.loc[k,'threshold']
            assert z.threshold.eq(th).all()
            if idx==1:assert th==b.ev.choose_threshold(y,p)
            else:
                for col,v in b.metrics(y,p,th).items():assert abs(m.loc[k,col]-v)<1e-12
                if k[-1]=='raw':raw=p
                else:
                    for col,v in b.ev.paired_auc_interval(y,raw,p,k[-2],200).items():
                        assert abs(ci.loc[k[:-1],col]-v)<1e-12
            count+=len(z)
        assert count==1536000
    for df,cols,file in [(m.reset_index(),K[:3]+['condition'],S/'all_metrics.csv'),(ci.reset_index(),K[:3],R/'summary.csv')]:
        values=df.groupby(cols)[list(m.columns) if 'threshold' in df else ['raw','full','delta_auc']].agg(['mean','std'])
        values.columns=['_'.join(a) for a in values.columns]
        csv(file,values.reset_index())
    csv(S/'direction.csv',ci.reset_index().assign(decrease=lambda x:x.delta_auc<0,increase=lambda x:x.delta_auc>0).groupby(K[:3])[['decrease','increase']].sum().reset_index())
    shutil.copyfile(b.R/'baselines.csv',S/'baselines.csv')
    put(R/'audit.json',dict(status='passed',utc=now(),metrics=96,thresholds=96,paired_intervals=48,
        validation=1536000,test=1536000,all_converged=True,alignment=True,backbone_unchanged=True,
        recomputed=['thresholds','metrics','bootstrap'],prior_results_unchanged=84,
        hashes=hashes([*R.glob('*.csv*'),*S.glob('*.csv'),R/'locked.json',R/'models_locked.json'])))
    state('audited',99)

if __name__=='__main__':
    with mutex('worker.lock'),threadpool_limits(limits=4):
        if sys.argv[1]=='fit':fit(sys.argv[2])
        else:{'score':score,'audit':audit}[sys.argv[1]]()

