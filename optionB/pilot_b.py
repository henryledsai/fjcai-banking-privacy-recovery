"""Run from thesis root. No test scoring. Requires project protocol.py and evaluation.py."""
from pathlib import Path
import argparse,sys,hashlib,json,platform,warnings
import pandas as pd, numpy as np, sklearn
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path.cwd()))
import protocol as p, evaluation as ev

FIELDS="full_name credit_sco occupation balance monthly_ir address tenure_ye married nums_card nums_service active_member last_active_date last_transaction_month created_date balance_income_ratio".split()
SEEDS=(42,43,44)
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def features(frame,condition,seed):
    clean=frame.drop(columns=['gender','age'])
    x=p.release_features(clean,condition,seed,0.01)
    return x.loc[:,FIELDS].copy()

def run():
    a=argparse.ArgumentParser()
    for name in ['data','splits','out']:
        a.add_argument('--'+name,type=Path,required=True)
    args=a.parse_args()
    if sha(args.data)!='a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40':
        raise ValueError('Unexpected dataset')
    d,_,digest=p.load_data(args.data)
    s=pd.read_csv(args.splits)
    assert set(d.gender)=={'male','female'} and not d[['age','gender']].isna().any().any()
    labels={'gender_female':d.gender.eq('female').astype(int).to_numpy(),
            'age_ge50':d.age.ge(50).astype(int).to_numpy()}
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    meta=dict(data=digest,splits=sha(args.splits),fields=FIELDS,python=platform.python_version(),
              sklearn=sklearn.__version__,numpy=np.__version__,pandas=pd.__version__,
              protocol=sha(Path(p.__file__)),evaluation=sha(Path(ev.__file__)),script=sha(Path(__file__)),
              status='running',test_scored=False)
    def save():
        (out/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
    save()
    pd.DataFrame({'unique':d.nunique(),'missing':d.isna().sum(),'dtype':d.dtypes.astype(str)}).to_csv(out/'schema.csv')
    rows=[]
    warnings.simplefilter('error',ConvergenceWarning)
    for seed in SEEDS:
        z=s[s.seed==seed]
        assert z.partition.value_counts().to_dict()==dict(train=48000,validation=16000,test=16000)
        assert np.array_equal(np.sort(z.row_index.to_numpy()),np.arange(len(d)))
        tr,va=[z.loc[z.partition==k,'row_index'].to_numpy() for k in ['train','validation']]
        for condition in ['raw','full']:
            X=features(d,condition,seed)
            if seed==42:
                changed=d.iloc[:100].copy()
                ref=features(changed,condition,seed)
                changed['gender']='masked'
                changed['age']=-1
                pd.testing.assert_frame_equal(ref,features(changed,condition,seed))
            for target,y in labels.items():
                for learner in ['LR','HGB']:
                    model=ev.make_model(X.iloc[tr],learner,seed)
                    model.fit(X.iloc[tr],y[tr])
                    prob=model.predict_proba(X.iloc[va])[:,1]
                    assert np.isfinite(prob).all() and prob.min()>=0 and prob.max()<=1
                    threshold=ev.choose_threshold(y[va],prob)
                    rows.append(dict(seed=seed,target=target,learner=learner,condition=condition,
                        n_train_positive=int(y[tr].sum()),**ev.measure(y[va],prob,threshold)))
                    pd.DataFrame(rows).to_csv(out/'validation.csv',index=False)
                    print(seed,condition,target,learner,rows[-1]['roc_auc'],flush=True)
    table=pd.DataFrame(rows).pivot(index=['target','learner','seed'],columns='condition',values='roc_auc')
    assert table.shape==(12,2) and not table.isna().any().any()
    table['delta']=table.full-table.raw
    table.to_csv(out/'paired_validation.csv')
    table.groupby(level=[0,1]).mean().to_csv(out/'means.csv')
    meta['status']='complete'
    save()
if __name__=='__main__':
    with threadpool_limits(limits=1):
        run()
