"""Official B2. Run from the project root, Python -B, without -O."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, platform, shutil, sys, warnings
from importlib.metadata import version
import numpy as np
import pandas as pd
import joblib
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import brier_score_loss, log_loss
from threadpoolctl import threadpool_limits
import protocol as p
import evaluation as ev
import audit_b1_1 as pilot

R=Path('runs/multi_attribute_b2_official')
B=Path('runs/multi_attribute_b1_1')
S=Path('runs/final_reconstruction/split_indices.csv')
G=Path('runs/transformer_comparison_final')
K=['target','model','condition','seed']
P=['target','model','seed']
def now(): return datetime.now(timezone.utc).isoformat()
def sha(f):
    with Path(f).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def hashes(paths): return {Path(f).as_posix():sha(f) for f in paths}
def check(h):
    for f,x in h.items():
        assert sha(f)==x,f
def dump(name,obj):
    with (R/name).open('x',encoding='utf8') as w:
        json.dump(obj,w,indent=2,ensure_ascii=False,allow_nan=False,default=str)
def read(f): return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def save(name,rows):
    pd.DataFrame(rows).to_csv(R/name,index=False,mode='x',compression='infer')
def load(name): return pd.read_csv(R/name,float_precision='round_trip')
def labels(d):
    assert set(d.gender)=={'female','male'} and not d.age.isna().any()
    return {'gender_female':d.gender.eq('female').to_numpy(int),'age_ge50':d.age.ge(50).to_numpy(int)}
def indices(s,seed):
    z=s[s.seed==seed]
    parts=[z.loc[z.partition==k,'row_index'].to_numpy() for k in ('train','validation','test')]
    assert list(map(len,parts))==[48000,16000,16000]
    assert np.array_equal(np.sort(np.concatenate(parts)),np.arange(80000))
    return parts
def features(d,c,seed,fields):
    assert fields==pilot.fields and len(set(fields))==14
    return p.release_features(d.drop(columns=['full_name','gender','age']),c,seed,.01).loc[:,fields]
def valid(prob):
    assert len(prob)==16000 and np.isfinite(prob).all() and np.all((prob>=0)&(prob<=1))
def metrics(y,prob,th):
    m=ev.measure(y,prob,th)
    return dict(m,accuracy=np.mean((prob>=th)==y),brier=brier_score_loss(y,prob),
        log_loss=log_loss(y,prob),predicted_positive_rate=np.mean(prob>=th),
        probability_std=prob.std(),distinct_probabilities=len(np.unique(prob)))
def predictions(key,ix,y,prob,th):
    valid(prob)
    return pd.DataFrame(dict(key,row_index=ix,label=y,probability=prob,threshold=th))
def validate_processor(pipe,x,model):
    proc,clf=pipe
    assert list(proc.feature_names_in_)==list(x.columns) and list(clf.classes_)==[0,1]
    (_,num,n),(_,cat,c)=proc.transformers_[:2]
    assert num[0].strategy=='median' and cat[0].strategy=='most_frequent'
    assert num[-1].n_samples_seen_==48000 and set(c)=={'occupation','address'}
    np.testing.assert_allclose(num[0].statistics_,x[n].median())
    np.testing.assert_allclose(num[-1].mean_,x[n].mean(),atol=1e-10)
    np.testing.assert_allclose(num[-1].var_,x[n].var(ddof=0),rtol=1e-9)
    enc=cat[-1]
    assert enc.min_frequency==20 and enc.max_categories==128
    for name,values,mode in zip(c,enc.categories_,cat[0].statistics_):
        assert set(values)==set(x[name]) and mode in x[name].mode().tolist()
    unknown=enc.transform(np.array([['__unseen__']*len(c)],dtype=object))
    if model=='LR':
        assert enc.handle_unknown=='infrequent_if_exist' and clf.n_iter_.max()<1000
        assert unknown.nnz==sum(a is not None for a in enc.infrequent_categories_)
    else:
        assert np.isnan(unknown).all() and clf.n_iter_==150 and not clf.early_stopping
        assert (clf.learning_rate,clf.max_leaf_nodes,clf.l2_regularization)==(.08,15,1)
    return int(clf.n_iter_[0] if model=='LR' else clf.n_iter_)
def prepare():
    meta=read(B/'run.json')
    assert meta['fits']==24 and meta['test_scored'] is False and meta['status']=='complete'
    check(meta['sha256'])
    ref=pd.read_csv(B/'validation_metrics.csv',float_precision='round_trip').rename(columns={'learner':'model'}).set_index(K)
    assert len(ref)==24 and ref.index.is_unique
    schema=pd.read_csv(B/'selected_features.csv')
    fields=schema.field.tolist()
    assert fields==meta['fields']==pilot.fields
    d,_,digest=p.load_data(p.DATASET)
    assert digest==p.DATA_SHA256 and d.shape==(80000,26)
    s=pd.read_csv(S)
    assert len(s)==240000 and d.id.is_unique
    ys=labels(d)
    R.mkdir(exist_ok=False)
    (R/'models').mkdir()
    shutil.copyfile(S,R/'split_indices.csv')
    shutil.copyfile(B/'feature_lineage.csv',R/'feature_lineage.csv')
    versions={m:version(m) for m in ['numpy','pandas','scipy','scikit-learn','threadpoolctl','joblib','matplotlib']}
    env=dict(python=platform.python_version(),system=platform.platform(),**versions)
    (R/'environment.txt').write_text('\n'.join(f'{k}={v}' for k,v in env.items()),encoding='utf8')
    paths=[Path(__file__).name,'protocol.py','evaluation.py','audit_b1_1.py','optionB/pilot_b.py',
           'MULTI_ATTRIBUTE_B2_PROTOCOL.md','MULTI_ATTRIBUTE_B1_1_PROTOCOL.md','MULTI_ATTRIBUTE_B1_AUDIT.md',
           p.DATASET,S,*[f for f in B.iterdir() if f.is_file()],G/'comparison_60.csv',G/'paired_intervals_30.csv',
           G/'audit_summary.csv',R/'feature_lineage.csv',R/'split_indices.csv',R/'environment.txt']
    matrices={}
    checks=[]
    distribution=[]
    for seed in [42,43,44]:
        tr,va,te=indices(s,seed)
        for target,y in ys.items():
            for part,ix in zip(['train','validation','test'],[tr,va,te]):
                distribution.append(dict(target=target,seed=seed,partition=part,n=len(ix),positive=y[ix].sum(),rate=y[ix].mean()))
        for c in ['raw','full']:
            X=features(d,c,seed,fields)
            assert X.index.equals(d.index) and not X.isna().any().any()
            pd.testing.assert_frame_equal(X,pilot.controlled(d,c,seed),check_exact=True)
            pd.testing.assert_frame_equal(X,pilot.b.features(d,c,seed).drop(columns='full_name'),check_exact=True)
            for field,v in [('gender',d.gender.map({'female':'male','male':'female'})),('age',np.where(d.age>=50,25,60))]:
                pd.testing.assert_frame_equal(X,features(d.assign(**{field:v}),c,seed,fields),check_exact=True)
            np.testing.assert_array_equal(X.balance_income_ratio,X.balance/(X.monthly_ir+1))
            matrices[seed,c]=X
            checks.append(dict(seed=seed,condition=c,b11_exact=True,gender_flip=True,age_flip=True,
                matrix_hash=hashlib.sha256(pd.util.hash_pandas_object(X,index=True).values.tobytes()).hexdigest()))
    for c in ['raw','full']:
        schema[c+'_dtype']=matrices[42,c].dtypes.astype(str).values
    save('feature_schema.csv',schema)
    save('feature_checks.csv',checks)
    save('label_distribution.csv',distribution)
    paths.extend(R/f for f in ['feature_schema.csv','feature_checks.csv','label_distribution.csv'])
    config=dict(utc=now(),phase='B2 LR/HGB',data=digest,split=sha(S),fields=fields,seeds=[42,43,44],
        labels={'gender_female':'female=1, male=0','age_ge50':'age>=50'},conditions=['raw','full'],
        sigma=.01,noise_positions=p.NOISE,token_positions=p.DIRECT,threads=1,environment=env,
        threshold='max validation BA, ROC + 0.5, np.isclose rtol=1e-5 atol=1e-8, closest to .5 then smaller, >=',
        bootstrap=dict(n=200,paired=True,stratified=True,rng='SeedSequence([seed,3])',quantiles=[.025,.975]),
        model_parameters={m:ev.make_model(X,m,42)[-1].get_params() for m in ['LR','HGB']},
        random_state='replace 42 with split seed',preprocessing='evaluation.make_model, median + StandardScaler, mode + OHE/ordinal, min_frequency=20 max_categories=128',
        hashes=hashes(paths))
    dump('config.json',config)
    print('preflight 6/6',flush=True)
    rows=[]; outputs=[]
    for (seed,c),X in matrices.items():
        tr,va,_=indices(s,seed)
        train=X.iloc[tr]
        for target,y in ys.items():
            for model in ['LR','HGB']:
                key=dict(target=target,model=model,condition=c,seed=seed)
                pipe=ev.make_model(train,model,seed).fit(train,y[tr])
                iterations=validate_processor(pipe,train,model)
                prob=pipe.predict_proba(X.iloc[va])[:,1]
                th=ev.choose_threshold(y[va],prob)
                assert np.isfinite(th)
                auc=ev.roc_auc_score(y[va],prob)
                prior=ref.loc[tuple(key.values())]
                file=f'models/{target}_{model}_{c}_{seed}.joblib'
                joblib.dump(pipe,R/file,compress=3)
                rows.append(dict(key,threshold=th,validation_auc=auc,b11_auc=prior.roc_auc,
                    auc_diff=auc-prior.roc_auc,threshold_diff=th-prior.threshold,iterations=iterations,
                    file=file,sha256=sha(R/file)))
                outputs.append(predictions(key,va,y[va],prob,th))
    assert len(rows)==24 and not pd.DataFrame(rows).duplicated(K).any()
    save('validation_thresholds.csv',rows)
    save('validation_probabilities.csv.gz',pd.concat(outputs))
    check(config['hashes'])
    assert max(abs(x['auc_diff']) for x in rows)<1e-12 and max(abs(x['threshold_diff']) for x in rows)<1e-12
    dump('locked.json',dict(config=config,locked_utc=now(),test_scored=False,models=rows,
        artifacts=hashes([R/'config.json',R/'validation_thresholds.csv',R/'validation_probabilities.csv.gz'])))
    print('locked 24',flush=True)

def verify_lock():
    lock=read(R/'locked.json')
    check(lock['config']['hashes'])
    check(lock['artifacts'])
    assert len(lock['models'])==24
    for entry in lock['models']:
        assert sha(R/entry['file'])==entry['sha256']
    return lock

def score():
    lock=verify_lock()
    d,_,_=p.load_data(p.DATASET)
    s=load('split_indices.csv')
    ys=labels(d)
    dump('test_started.json',dict(utc=now(),locked_sha256=sha(R/'locked.json')))
    batches=[]
    for pair,items in pd.DataFrame(lock['models']).groupby(['seed','condition']):
        seed,c=pair
        X=features(d,c,seed,lock['config']['fields'])
        _,_,te=indices(s,seed)
        for row in items.to_dict('records'):
            y=ys[row['target']]
            prob=joblib.load(R/row['file']).predict_proba(X.iloc[te])[:,1]
            batches.append(predictions({k:row[k] for k in K},te,y[te],prob,row['threshold']))
    save('test_probabilities.csv.gz',pd.concat(batches))
    print('test probabilities saved',flush=True)

def intervals(table):
    rows=[]
    for key,g in table.groupby(P):
        a,b=[g[g.condition==c] for c in ['raw','full']]
        assert len(a)==len(b)==16000
        for col in ['row_index','label']:
            np.testing.assert_array_equal(a[col].values,b[col].values)
        ci=ev.paired_auc_interval(a.label.values,a.probability.values,b.probability.values,int(key[-1]),200)
        rows.append(dict(zip(P,key),raw=ev.roc_auc_score(a.label,a.probability),
                         full=ev.roc_auc_score(b.label,b.probability),**ci))
    return pd.DataFrame(rows)

def summarize():
    test=load('test_probabilities.csv.gz')
    rows=[]
    for key,z in test.groupby(K):
        rows.append(dict(zip(K,key),**metrics(z.label.values,z.probability.values,z.threshold.iloc[0])))
    df=pd.DataFrame(rows)
    save('metrics_24.csv',df)
    save('confusion_matrices.csv',df[K+['tn','fp','fn','tp']])
    ci=intervals(test)
    save('paired_intervals_12.csv',ci)
    group=['target','model']
    sums=ci.groupby(group)[['raw','full','delta_auc']].agg(['mean','std'])
    sums.columns=['_'.join(c) for c in sums.columns]
    save('summary.csv',sums.reset_index())
    means=df.groupby(K[:3])[df.columns[4:]].agg(['mean','std'])
    means.columns=['_'.join(c) for c in means.columns]
    save('all_metrics_summary.csv',means.reset_index())
    s=load('split_indices.csv')
    d,_,_=p.load_data(p.DATASET)
    base=[]
    for target,y in labels(d).items():
        for seed in [42,43,44]:
            tr,_,te=indices(s,seed)
            prior=y[tr].mean()
            for rule,value in [('train_rate',prior),('always_positive',1.),('majority',float(prior>=.5))]:
                base.append(dict(target=target,seed=seed,baseline=rule,constant=value,
                    **metrics(y[te],np.full(len(te),value),.5)))
    save('baselines.csv',base)
    dump('run.json',dict(status='scored',scored_utc=now(),test_scored=True,transformers=False,
        models=24,locked_sha256=sha(R/'locked.json'),hashes=hashes([*R.glob('*.csv*'),R/'test_started.json'])))
if __name__=='__main__':
    assert __debug__
    warnings.simplefilter('error',ConvergenceWarning)
    with threadpool_limits(limits=1):
        {'prepare':prepare,'score':score,'summarize':summarize}[sys.argv[1]]()

