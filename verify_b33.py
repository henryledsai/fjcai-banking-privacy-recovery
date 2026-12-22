from pilot_b32 import *
import scipy,msvcrt,os
O=Path('runs/extended_attribute_b3_3_official')
O.mkdir(exist_ok=True)
def guard():
    assert __debug__
    f=(O/'process.lock').open('a+b')
    msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    return f
def save(path,data):
    path=O/path
    path.parent.mkdir(exist_ok=True,parents=True)
    temp=path.with_name('tmp_'+path.name)
    if isinstance(data,pd.DataFrame):data.to_csv(temp,index=False,float_format='%.17g',encoding='utf-8-sig')
    elif isinstance(data,str):temp.write_text(data,encoding='utf8')
    else:temp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2,default=str),encoding='utf8')
    if path.exists():
        assert sha(temp)==sha(path),path
        temp.unlink()
    else:temp.rename(path)
def progress(stage,done,total,start):
    elapsed=time.time()-start
    data=dict(utc=now(),stage=stage,done=done,total=total,elapsed_s=round(elapsed,2),stage_eta_s=round(elapsed*(total-done)/done,2) if done else None)
    (O/'next.json').write_text(json.dumps(data))
    (O/'next.json').replace(O/'progress.json')
    with (O/'events.log').open('a') as f:print(json.dumps(data),file=f)
    print(stage,done,flush=True)
def versions():
    return dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,scipy=scipy.__version__,joblib=joblib.__version__)
def source():
    cfg=read(R/'locked_protocol.json')
    for sourcefile in ['delivery.json','audit.json']:
        for f,h in read(R/sourcefile)['hashes'].items():assert sha(f)==h,f
    assert cfg['hashes']==integrity() and cfg['features']==schemas()
    assert all(versions()[k]==cfg[k] for k in ['python','numpy','pandas','sklearn'])
    run=read(R/'run.json');start=read(R/'started.json')
    assert run['locked_sha256']==start['lock_sha256']==sha(R/'locked_protocol.json')
    assert run['status']=='fit_done' and not run['test_used'] and read(R/'audit.json')['status']=='passed'
    man=load('validation_manifest.csv')
    assert len(man)==48 and set(map(tuple,man[K].values))=={(t,b,m,c,s) for t,b in D for m in ['LR','HGB'] for c in ['raw','full'] for s in SEEDS}
    records={}
    for row in man.to_dict('records'):
        name='_'.join(str(row[k]) for k in K)
        rec=read(R/'records'/(name+'.json'))
        assert rec['converged'] and start['utc']<rec['utc']<run['utc']
        for k,v in row.items():assert rec[k]==(None if pd.isna(v) else v),(name,k)
        assert sha(R/rec['pipeline'])==rec['hash_model'] and sha(R/rec['path'])==rec['hash_prob']
        records[name]={k:rec[k] for k in row}
    return dict(records=records,features=schemas(),classes=cfg['classes'],versions=versions(),hashes=cfg['hashes'],pilot={f.as_posix():sha(f) for f in R.rglob('*') if f.is_file()})
def check():
    start=time.time();a=source();errs={}
    for seed in SEEDS:
        d,tr,va=inputs(seed)
        labels_,med,ys=labels(d,tr,va)
        assert a['classes'][str(seed)]==dict(labels=labels_,median_train=med)
        for t,b in D:
            for c in ['raw','full']:
                cols=a['features'][t+'_'+b]
                x=design(d,tr,va,seed,c,t,cols)
                for model in ['LR','HGB']:
                    name=f'{t}_{b}_{model}_{c}_{seed}'
                    row=a['records'][name]
                    pipe=joblib.load(R/row['pipeline'])
                    train=x.loc[tr]
                    ref=ev.make_model(train,model,seed)
                    assert repr(ref)==repr(pipe)
                    assert list(pipe.feature_names_in_)==cols and list(pipe.classes_)==list(range(len(labels_[t])))
                    (_,num,nn),(_,cat,cc)=pipe[0].transformers_[:2]
                    assert nn+cc==ref[0].transformers[0][2]+ref[0].transformers[1][2] and num[-1].n_samples_seen_==48000
                    np.testing.assert_allclose(num[0].statistics_,train[nn].median())
                    np.testing.assert_allclose(num[-1].mean_,train[nn].mean())
                    np.testing.assert_allclose(num[-1].var_,train[nn].var(ddof=0))
                    for col,v in zip(cc,cat[-1].categories_):assert set(v)==set(train[col])
                    old=load(row['path']);y=ys[t].loc[va].to_numpy()
                    probs=pipe.predict_proba(x.loc[va]);validate(y,probs)
                    assert list(old)==['row_index','label']+[f'p{i}' for i in range(probs.shape[1])]
                    assert np.array_equal(old.row_index,va) and np.array_equal(old.label,y)
                    err=float(np.max(abs(probs-old.iloc[:,2:].values)))
                    assert err<=1e-12 and row['threshold']==(ev.choose_threshold(y,probs[:,1]) if t=='balance' else None)
                    errs[name]=err
                progress('validation',len(errs),48,start)
    assert a==source()
    save('reuse.json',dict(source=a,errors=errs,utc=now(),tolerance=1e-12))
if __name__=='__main__':
    with guard(),threadpool_limits(limits=1):check()
