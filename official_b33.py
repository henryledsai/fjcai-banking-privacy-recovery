from verify_b33 import *
DOC33=Path('EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md')
LOCK=O/'locked_protocol.json'
B=dict(repetitions=2000,rng='PCG64 SeedSequence([seed,3])',classes='ascending, stratified paired choice, replacement',quantiles=[.025,.975],method='linear percentile',multiplicity='descriptive marginal only',families=dict(main=18,monthly_ir=12,ablation_raw_full=6),secondary='multiclass macro OvR')
def config():
    a=read(O/'reuse.json')
    assert len(a['errors'])==48 and max(a['errors'].values())<=1e-12 and a['source']==source()
    return dict(protocol_sha256=sha(DOC33),reuse=sha(O/'reuse.json'),bootstrap=B,primary=read(R/'locked_protocol.json')['primary'],**a['source'])
def lock():
    cfg=config()
    save('bootstrap_config.json',B)
    save('locked_protocol.json',dict(utc=now(),settings=cfg,code={f:sha(f) for f in ['verify_b33.py','official_b33.py','bootstrap_b33.py']}))
    save('locked_protocol.sha256',sha(LOCK))
    print('LOCKED',sha(LOCK))
def verify():
    assert sha(LOCK)==(O/'locked_protocol.sha256').read_text()
    entry=read(LOCK)
    assert entry['settings']==config() and read(O/'bootstrap_config.json')==B
    for f,h in entry['code'].items():assert sha(f)==h
    return entry['settings']
def testdata(seed,cfg):
    s=pd.read_csv(S);part=s[s.seed==seed]
    tr,va,te=[part.loc[part.partition==k,'row_index'].values for k in ('train','validation','test')]
    assert list(map(len,[tr,va,te]))==[48000,16000,16000] and np.array_equal(np.sort(np.r_[tr,va,te]),np.arange(80000))
    d=pd.read_csv(p.DATASET)
    assert d.shape==(80000,26) and d.id.is_unique and not d.isna().any().any()
    d=d.drop(index=va)
    rules=cfg['classes'][str(seed)]
    ys=dict(married=d.married,occupation=d.occupation.map({n:i for i,n in enumerate(rules['labels']['occupation'])}),balance=(d.balance>=rules['median_train']).astype(int))
    for t in T:assert set(ys[t].loc[te])==set(range(len(rules['labels'][t])))
    return d,tr,te,ys
def table(path):return pd.read_csv(O/path,float_precision='round_trip')
def probfile(name):return 'test_probabilities/'+name+'.csv.gz'
def loadprob(name,cfg):
    row=cfg['records'][name];k=len(cfg['classes'][str(row['seed'])]['labels'][row['target']])
    path=probfile(name)
    assert sha(O/path)==(O/(path+'.sha256')).read_text()
    z=table(path)
    assert list(z)==['row_index','label']+[f'p{i}' for i in range(k)] and len(z)==16000 and z.row_index.is_unique
    validate(z.label,z.iloc[:,2:].values)
    return z
def score(cfg):
    start=time.time();done=0
    for seed in SEEDS:
        d,tr,te,ys=testdata(seed,cfg)
        for t,b in D:
            cols=cfg['features'][t+'_'+b];y=ys[t].loc[te].values
            for c in ['raw','full']:
                x=design(d,tr,te,seed,c,t,cols)
                alt=d.copy()
                alt[t]=0 if t!='occupation' else 'masked'
                if b=='ablation':alt['monthly_ir']=0
                pd.testing.assert_frame_equal(x,design(alt,tr,te,seed,c,t,cols),check_exact=True)
                if b=='ablation':pd.testing.assert_frame_equal(x,design(d,tr,te,seed,c,t,cfg['features']['balance_primary']).drop(columns='monthly_ir'),check_exact=True)
                for model in ['LR','HGB']:
                    name=f'{t}_{b}_{model}_{c}_{seed}';row=cfg['records'][name]
                    path=probfile(name)
                    if not (O/path).exists():
                        assert not (O/(path+'.sha256')).exists()
                        pipe=joblib.load(R/row['pipeline'])
                        assert list(pipe.feature_names_in_)==cols and list(pipe.classes_)==list(range(len(set(y))))
                        z=pipe.predict_proba(x.loc[te]);validate(y,z)
                        save(path,pd.DataFrame(dict(row_index=te,label=y,**{f'p{i}':v for i,v in enumerate(z.T)})))
                        save(path+'.sha256',sha(O/path))
                    frame=loadprob(name,cfg)
                    assert np.array_equal(frame.row_index,te) and np.array_equal(frame.label,y)
                    done+=1;progress('test',done,48,start)
    save('predictions.json',{n:sha(O/probfile(n)) for n in cfg['records']})
if __name__=='__main__':
    with guard(),threadpool_limits(limits=1):
        if sys.argv[1]=='lock':lock()
        elif sys.argv[1]=='resume':
            cfg=verify()
            if not (O/'started.json').exists():save('started.json',dict(utc=now(),lock=sha(LOCK)))
            assert read(O/'started.json')['lock']==sha(LOCK)
            if not (O/'predictions.json').exists():score(cfg)
            assert read(O/'predictions.json')=={n:sha(O/probfile(n)) for n in cfg['records']}
            from bootstrap_b33 import boot
            boot(cfg)
            verify()
