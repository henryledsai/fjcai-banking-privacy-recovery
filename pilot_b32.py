"""B3.2 validation only. Run with .venv/Scripts/python.exe -B pilot_b32.py lock, then fit."""
from pathlib import Path
import hashlib,json,platform,sys,time,warnings,traceback,unicodedata
from datetime import datetime,timezone
import pandas as pd,numpy as np,joblib,sklearn
from sklearn import metrics as sm
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
import protocol as p,evaluation as ev
from phobert_serialization import field_text

R=Path('runs/extended_attribute_b3_2')
A=Path('runs/extended_attribute_b3_1')
S=Path('runs/final_reconstruction/split_indices.csv')
DOC=Path('EXTENDED_ATTRIBUTE_B3_2_PROTOCOL.md')
T=['married','occupation','balance']
D=[(t,'primary') for t in T]+[('balance','ablation')]
SEEDS=[42,43,44]
K=['target','branch','model','condition','seed']
def now():return datetime.now(timezone.utc).isoformat()
def sha(f):
    with Path(f).open('rb') as a:return hashlib.file_digest(a,'sha256').hexdigest()
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def dump(name,obj):
    with (R/name).open('x',encoding='utf8') as h:json.dump(obj,h,indent=2,ensure_ascii=False,allow_nan=False,default=str)
def csv(name,rows):
    pd.DataFrame(rows).to_csv(R/name,mode='x',index=False,encoding='utf-8-sig',float_format='%.17g')
def load(name):return pd.read_csv(R/name,float_precision='round_trip')
def integrity():
    a=read(A/'audit.json')
    assert sha(p.DATASET)==p.DATA_SHA256==a['dataset_sha256'] and sha(S)==a['split_sha256']
    files=[p.DATASET,S,DOC,Path('pilot_b32.py'),Path('protocol.py'),Path('evaluation.py'),Path('phobert_serialization.py'),
        A/'audit.json',Path('runs/multi_attribute_b2_official/feature_schema.csv')]
    for n in ['feature_lineage','proposed_feature_sets','target_distribution_train','balance_train']:
        f=A/(n+'.csv')
        assert sha(f)==a['output_hashes'][f.as_posix()]
        files.append(f)
    for root,item,ci in zip(['transformer_comparison_final','multi_attribute_b2_official','multi_attribute_b3'],a['existing_evidence'],
                              ['paired_intervals_30','paired_intervals_12','paired_intervals_48']):
        for name,key in [(item['source'],'metrics_sha256'),(ci,'ci_sha256')]:
            f=Path('runs')/root/(name+'.csv')
            assert sha(f)==item[key]
            files.append(f)
    return {f.as_posix():sha(f) for f in files}
def inputs(seed):
    s=pd.read_csv(S)
    tr,va=(s.loc[s.seed.eq(seed)&s.partition.eq(k),'row_index'].to_numpy() for k in ['train','validation'])
    keep=np.unique(np.r_[tr,va])
    assert len(tr)==48000 and len(va)==16000 and len(keep)==64000 and keep.min()>=0 and keep.max()<80000
    # Exclude all other records at parse time. Restore CSV indices before any transform.
    d=pd.read_csv(p.DATASET,skiprows=np.setdiff1d(np.arange(80000),keep)+1)
    assert len(d)==len(keep) and d.id.is_unique and not d.isna().any().any()
    d.index=keep
    return d,tr,va
def labels(d,tr,va):
    names=sorted(d.loc[tr,'occupation'].unique())
    assert len(names)==10 and all(unicodedata.normalize('NFC',v)==v for v in names)
    assert set(d.loc[tr,'married'])==set(range(4))
    median=float(d.loc[tr,'balance'].median())
    mapping=dict(married=['Class '+str(i) for i in range(4)],occupation=names,balance=['Class 0','Class 1'])
    y=dict(married=d.married.astype(int),occupation=d.occupation.map(dict(zip(names,range(10)))),balance=d.balance.ge(median).astype(int))
    for t in T:
        for ix in [tr,va]:
            assert not y[t].loc[ix].isna().any() and set(y[t].loc[ix])==set(range(len(mapping[t]))),t
    return mapping,median,y
def schemas():
    sets=pd.read_csv(A/'proposed_feature_sets.csv')
    lineage=pd.read_csv(A/'feature_lineage.csv')
    order=pd.read_csv('runs/multi_attribute_b2_official/feature_schema.csv').field.tolist()
    schemas={}
    for t,branch in D:
        cols=sets[(sets.target==t)&(sets.policy=='specific')].sort_values('position').field.tolist()
        ok=lineage[(lineage.target==t)&lineage.specific_keep].field.tolist()
        assert cols==[c for c in order if c in ok] and set(cols)==set(ok)
        if branch=='ablation':cols.remove('monthly_ir')
        assert len(cols)==(11 if branch=='ablation' else 12 if t=='balance' else 13)
        assert not set(cols)&{t,'full_name','id','gender','age','origin_province','exit','row_index'}
        if t=='balance':assert 'balance_income_ratio' not in cols
        schemas[t+'_'+branch]=cols
    return schemas
def lock():
    hashes=integrity()
    fs=schemas()
    rules={};rows=[]
    ref=pd.read_csv(A/'target_distribution_train.csv')
    for seed in SEEDS:
        d,tr,va=inputs(seed)
        mapping,median,ys=labels(d,tr,va)
        assert median==pd.read_csv(A/'balance_train.csv').set_index('seed').loc[seed,'median']
        for t in T:
            for k,label in enumerate(mapping[t]):
                original=label if t=='occupation' else str(k)
                count=ref.loc[(ref.target==t)&(ref.seed==seed)&(ref.label==original),'count'].item()
                for part,ix in [('train',tr),('validation',va)]:
                    num=int((ys[t].loc[ix]==k).sum())
                    if part=='train':assert num==count
                    rows.append(dict(seed=seed,target=t,partition=part,code=k,label=label,count=num,share=num/len(ix)))
        rules[str(seed)]=dict(labels=mapping,median_train=median)
    assert all(z['labels']==rules['42']['labels'] for z in rules.values())
    R.mkdir(exist_ok=False)
    for folder in ['validation_probabilities','pipelines','confusion_matrices','figures','records']:(R/folder).mkdir()
    csv('feature_sets.csv',[dict(schema=k,position=i+1,field=v) for k,cols in fs.items() for i,v in enumerate(cols)])
    csv('class_distribution.csv',rows)
    cfg=dict(utc=now(),protocol_sha256=sha(DOC),hashes=hashes,features=fs,seeds=SEEDS,classes=rules,
        label_rules=['identity 0..3 nominal','train sorted NFC','balance >= raw train median per seed'],
        conditions=['raw','full'],sigma=.01,noise_order=p.NOISE,direct_order=p.DIRECT,preprocess='train only; evaluation.make_model',
        models={name:ev.make_model(d[fs['balance_primary']],name,42)[-1].get_params() for name in ['LR','HGB']},
        random_state='seed; categorical indices by schema',threads=1,primary=dict(married='macro_f1',occupation='macro_f1',balance='roc_auc'),
        metrics='accuracy balanced_accuracy precision recall f1 macro_precision macro_recall weighted_f1 auc_ovr_macro log_loss confusion per_class ap pr_auc brier probability_std',
        baselines=['majority','train_prior','random_train_prior'],threshold='binary validation evaluation.choose_threshold; multiclass argmax',
        stop=['hash','class','leakage','schema','split alignment','convergence','probabilities','direct monthly_ir leakage'],
        python=platform.python_version(),sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__,test_used=False)
    dump('locked_protocol.json',cfg)
    print('LOCKED',cfg['utc'],cfg['protocol_sha256'])
def design(d,tr,va,seed,c,t,cols):
    clean=d.drop(columns=['full_name','gender','age',t])
    if t=='balance':
        clean['balance']=0
        if 'monthly_ir' not in cols:clean['monthly_ir']=0
    # Empty slots preserve the original noise draw position without reading held-out values.
    work=clean.reindex(pd.RangeIndex(80000))
    if c=='full':work.loc[va,'address']=np.nan
    x=p.release_features(work,c,seed,.01).loc[d.index,cols].copy()
    if c=='full':
        m=pd.Series(x.loc[tr,'address'].to_numpy(),index=d.loc[tr,'address']).groupby(level=0).first()
        assert m.is_unique and len(m)==d.loc[tr,'address'].nunique()
        x.loc[va,'address']=d.loc[va,'address'].map(m)
        assert d.address.groupby(x.address).nunique().max()==1
    for field in cols:
        if field in p.NOISE:
            orig=d[field].values
            expected=orig if c=='raw' else orig*(1+np.random.default_rng([seed,p.NOISE.index(field)]).normal(0,.01,80000)[d.index])
            np.testing.assert_array_equal(x[field],expected)
        if field not in p.NOISE+p.DATES+('balance_income_ratio',):x[field]=x[field].astype(d[field].dtype)
        if field in p.NOISE and c=='raw':x[field]=x[field].astype(d[field].dtype)
    if 'balance_income_ratio' in cols:np.testing.assert_array_equal(x.balance_income_ratio,x.balance/(x.monthly_ir+1))
    assert not x.isna().any().any() and x.index.equals(d.index)
    return x
def text_hash(x):
    h=hashlib.sha256()
    for col in x:
        v=x[col]
        lut={n:field_text(n,lambda s:s) for n in v.unique().tolist()}
        h.update(json.dumps([lut[n] for n in v.tolist()],ensure_ascii=False).encode())
    return h.hexdigest()
def validate(y,probs):
    k=probs.shape[1]
    assert probs.shape==(len(y),k) and set(y)==set(range(k))
    assert np.isfinite(probs).all() and probs.min()>=0 and probs.max()<=1
    assert np.abs(probs.sum(axis=1)-1).max()<=1e-6
def measure(y,probs,threshold=None):
    validate(y,probs)
    k=probs.shape[1]
    assert (threshold is not None)==(k==2)
    pred=(probs[:,1]>=threshold).astype(int) if k==2 else probs.argmax(axis=1)
    cm=sm.confusion_matrix(y,pred,labels=range(k))
    pr,rc,f1,n=sm.precision_recall_fscore_support(y,pred,labels=range(k),zero_division=0)
    m=dict(accuracy=sm.accuracy_score(y,pred),balanced_accuracy=sm.balanced_accuracy_score(y,pred),
           log_loss=sm.log_loss(y,probs,labels=range(k)))
    if k==2:
        m.update(ev.measure(y,probs[:,1],threshold),brier=sm.brier_score_loss(y,probs[:,1]),probability_std=probs[:,1].std())
    else:
        m.update(macro_precision=pr.mean(),macro_recall=rc.mean(),macro_f1=f1.mean(),weighted_f1=np.average(f1,weights=n),
            auc_ovr_macro=sm.roc_auc_score(y,probs,labels=range(k),multi_class='ovr',average='macro'))
    return m,cm,[dict(code=i,precision=pr[i],recall=rc[i],f1=f1[i],support=int(n[i]),predicted=int(cm[:,i].sum())) for i in range(k)]
def baselines(ytr,y,seed,t):
    prior=np.bincount(ytr)/len(ytr)
    k=len(prior)
    rng=np.random.default_rng(np.random.SeedSequence([seed,T.index(t)]))
    for rule,z in [('majority',np.tile(np.eye(k)[prior.argmax()],(len(y),1))),
                   ('train_prior',np.tile(prior,(len(y),1))),
                   ('random_train_prior',np.eye(k)[rng.choice(k,size=len(y),p=prior)])]:
        yield dict(target=t,seed=seed,baseline=rule,**measure(y,z,.5 if k==2 else None)[0])

def fit():
    cfg=read(R/'locked_protocol.json')
    assert cfg['hashes']==integrity()
    dump('started.json',dict(utc=now(),lock_sha256=sha(R/'locked_protocol.json')))
    warnings.simplefilter('error',ConvergenceWarning)
    skips={};checks=[];base=[]
    for seed in SEEDS:
        d,tr,va=inputs(seed)
        mapping,med,ys=labels(d,tr,va)
        assert cfg['classes'][str(seed)]==dict(labels=mapping,median_train=med)
        for t in T:base.extend(baselines(ys[t].loc[tr].values,ys[t].loc[va].values,seed,t))
        for t,branch in D:
            if t in skips:continue
            try:
                cols=cfg['features'][t+'_'+branch]
                ytr,y=[ys[t].loc[ix].to_numpy(int) for ix in (tr,va)]
                for c in ['raw','full']:
                    x=design(d,tr,va,seed,c,t,cols)
                    copy=d.copy()
                    if t=='balance':
                        copy[t]=np.where(d.balance>=med,0,med+1)
                        assert d.loc[tr].groupby('monthly_ir').balance.nunique().max()>1
                    else:
                        values=sorted(d.loc[tr,t].unique())
                        copy[t]=d[t].map(dict(zip(values,values[1:]+values[:1])))
                    assert copy[t].ne(d[t]).all()
                    alt=design(copy,tr,va,seed,c,t,cols)
                    pd.testing.assert_frame_equal(x,alt,check_exact=True)
                    sig=text_hash(x)
                    assert sig==text_hash(alt)
                    if branch=='ablation':
                        ref=design(d,tr,va,seed,c,t,cfg['features']['balance_primary'])
                        pd.testing.assert_frame_equal(x,ref.drop(columns='monthly_ir'),check_exact=True)
                    checks.append(dict(target=t,branch=branch,seed=seed,condition=c,fields=len(cols),
                          excluded=True,flip_equal=True,noise_positions=True,text_sha256=sig))
                    a=x.loc[tr];v=x.loc[va]
                    for model in ['LR','HGB']:
                        key=dict(target=t,branch=branch,model=model,condition=c,seed=seed)
                        name='_'.join(map(str,key.values()))
                        print('fit',name,flush=True)
                        pipe=ev.make_model(a,model,seed)
                        start=time.perf_counter()
                        pipe.fit(a,ytr)
                        dur=time.perf_counter()-start
                        assert pipe.classes_.tolist()==list(range(len(mapping[t])))
                        proc=pipe[0]
                        assert list(proc.feature_names_in_)==cols
                        (_,num,names),(_,cat,cats)=proc.transformers_[:2]
                        assert num[-1].n_samples_seen_==48000
                        np.testing.assert_allclose(num[-1].mean_,a[names].mean(),atol=1e-10)
                        np.testing.assert_allclose(num[0].statistics_,a[names].median())
                        for col,vc in zip(cats,cat[-1].categories_):assert set(vc)==set(a[col])
                        it=int(np.max(pipe[-1].n_iter_))
                        assert (it<1000 if model=='LR' else it==150)
                        probs=pipe.predict_proba(v)
                        validate(y,probs)
                        assert probs.shape==(16000,len(mapping[t]))
                        threshold=ev.choose_threshold(y,probs[:,1]) if t=='balance' else None
                        if t=='balance':assert np.isfinite(threshold)
                        metrics,cm,pc=measure(y,probs,threshold)
                        pf='validation_probabilities/'+name+'.csv.gz'
                        mf='pipelines/'+name+'.joblib'
                        csv(pf,pd.DataFrame(dict(row_index=va,label=y,**{f'p{i}':z for i,z in enumerate(probs.T)})))
                        joblib.dump(pipe,R/mf,compress=3)
                        csv('confusion_matrices/'+name+'.csv',pd.DataFrame(cm,columns=[f'pred_{i}' for i in range(len(cm))]).assign(true_code=np.arange(len(cm))))
                        dump('records/'+name+'.json',dict(**key,n_iter=it,converged=True,fit_seconds=dur,solver=pipe[-1].get_params().get('solver','histogram'),
                            threshold=threshold,metrics=metrics,per_class=pc,cm=cm.tolist(),path=pf,pipeline=mf,
                            hash_prob=sha(R/pf),hash_model=sha(R/mf),max_sum_error=float(np.abs(probs.sum(1)-1).max()),utc=now()))
            except Exception as exc:
                traceback.print_exc()
                skips[t]=repr(exc)
    csv('leakage_checks.csv',checks);csv('baseline_comparison.csv',base)
    dump('run.json',dict(status='fit_done' if not skips else 'partial',stopped=skips,utc=now(),
         completed=len(list((R/'records').glob('*.json'))),test_used=False,locked_sha256=sha(R/'locked_protocol.json')))
if __name__=='__main__':
    assert __debug__
    with threadpool_limits(limits=1):
        {'lock':lock,'fit':fit}[sys.argv[1]]()

