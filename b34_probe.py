from b34_common import *
def xy(k):
    f,p,t,s,c=k
    return np.load(N/f'y_{t}_{s}.npy'),idx(s)
def writepred(k,part,ix,y,z):
    pilot.validate(y,z)
    assert z.shape==(16000,len(cfg['classes'][str(k[3])]['labels'][k[2]]))
    csv(proba(k,part),pd.DataFrame(dict(row_index=ix,label=y,**{f'p{i}':a for i,a in enumerate(z.T)})))
def get(k,part):
    y,parts=xy(k);ix=parts[1 if part=='validation' else 2]
    d=load(proba(k,part))
    assert list(d)==['row_index','label']+[f'p{i}' for i in range(len(set(y)))]
    assert np.array_equal(ix,d.row_index) and np.array_equal(y[ix],d.label)
    z=d.iloc[:,2:].values;pilot.validate(y[ix],z)
    return y[ix],z
def checkfit(k,x):
    d=root(k);rec=read(d/'fit.json')
    assert tuple(rec[col] for col in K)==k and rec['matrix']==hashlib.sha256(memoryview(x)).hexdigest()
    check(rec['files'])
    model=joblib.load(d/'pipeline.joblib')
    y,(tr,va,te)=xy(k)
    assert model[-1].get_params()==dict(models[k[0]]['lr'],random_state=k[3])
    assert model[0].n_samples_seen_==48000 and list(model.classes_)==list(range(len(set(y))))
    assert model[-1].n_iter_.max()==rec['n_iter'] and np.isfinite(model[-1].coef_).all()
    np.testing.assert_allclose(model[0].mean_,x[tr].mean(0,dtype=float),rtol=0,atol=1e-12)
    a,z=get(k,'validation')
    np.testing.assert_allclose(z,model.predict_proba(x[va].astype(float)),rtol=0,atol=1e-12)
    assert rec['threshold']==(b.ev.choose_threshold(a,z[:,1]) if k[2]=='balance' else None)
    return model
def fitone(k,x,h):
    f,p,t,s,c=k;d=root(k);d.mkdir(exist_ok=True,parents=True)
    if (d/'failure.json').exists():return
    if (d/'fit.json').exists():checkfit(k,x);return
    safety();update('fit',probe=ident(*k))
    y,(tr,va,_)=xy(k)
    model=lr(f,s);start=time.perf_counter()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error',ConvergenceWarning)
            model.fit(x[tr].astype(float),y[tr])
    except ConvergenceWarning as exc:
        put(d/'failure.json',dict(utc=now(),probe=k,error=str(exc),seconds=time.perf_counter()-start))
        print('nonconvergence',k,file=sys.stderr,flush=True);return
    duration=time.perf_counter()-start
    z=model.predict_proba(x[va].astype(float))
    th=b.ev.choose_threshold(y[va],z[:,1]) if t=='balance' else None
    if th is not None:assert np.isfinite(th)
    writepred(k,'validation',va,y[va],z)
    joblib.dump(model,d/'pipeline.joblib')
    put(d/'fit.json',dict(zip(K,k),threshold=th,matrix=h,n_iter=int(model[-1].n_iter_.max()),fit_seconds=duration,ram_mib=ram(),utc=now(),files=hashes([d/'pipeline.joblib',proba(k,'validation')])))
    checkfit(k,x)
def execute(mode,f):
    verify();check(read(N/'prepared.json'))
    for t in Y:
        if not cert(f,t).exists():continue
        certif=read(cert(f,t));check(certif['files'])
        assert certif['before']==certif['after']==models[f]['backbone']
        for name,p in itertools.product(T,P):
            try:
                x=matrix(f,t,name,p)
                h=hashlib.sha256(memoryview(x)).hexdigest()
                for k in keys():
                    if k[:3]!=(f,p,t) or tag(k[-1],k[-2])!=name:continue
                    if mode=='fit':fitone(k,x,h);continue
                    file=root(k)/'fit.json'
                    if not file.exists():continue
                    assert read(N/'models_locked.json')['fits'][file.as_posix()]==sha(file)
                    model=checkfit(k,x)
                    dest=root(k)/'test.json'
                    if dest.exists():check(read(dest)['files']);continue
                    y,(_,_,te)=xy(k)
                    writepred(k,'test',te,y[te],model.predict_proba(x[te].astype(float)))
                    put(dest,dict(utc=now(),files=hashes([proba(k,'test')]),seal=sha(N/'models_locked.json')))
                    update('test',probe=ident(*k))
                del x;gc.collect()
            except MemoryError:raise
            except Exception:traceback.print_exc()
if __name__=='__main__':
    with mutex(N.resolve()/'worker.lock'),threadpool_limits(limits=4):execute(*sys.argv[1:])
