import os
for f in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[f]='1'
from c3_lock import *
import warnings,time,traceback,joblib
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import log_loss,brier_score_loss
from threadpoolctl import threadpool_limits
import evaluation as ev
lock=js(Q/'locked_protocol.json');sc=lock['schemas'];sett=js(U/'locked_protocol.json')['settings']
def check():
 assert __debug__ and sha(Q/'locked_protocol.json')==read(Q/'locked_protocol.sha256') and sha(doc)==sha(Q/doc.name)==lock['protocol_sha256']
 assert sha(A/'before.json')==lock['sources_sha256'] and sha(D/'ablation_configurations.csv')==lock['config_sha256']
 for k,h in js(A/'before.json').items():assert sha(k)==h,k
def inputs(s):
 a=rd(S);tr,va=[a.loc[(a.seed==s)&(a.partition==p),'row_index'].to_numpy() for p in ['train','validation']]
 use=np.unique(np.r_[tr,va]);assert len(tr)==48000 and len(va)==16000 and len(use)==64000
 d=pd.read_csv(pr.DATASET,skiprows=np.setdiff1d(np.arange(80000),use)+1)
 assert d.shape==(64000,26) and d.id.is_unique
 d.index=use
 return d,tr,va
def token(d,tr,va,s,c):
 train=d.loc[np.sort(tr),c];val=d.loc[np.sort(va),c]
 rng=np.random.default_rng(np.random.SeedSequence([s,1,pr.DIRECT.index(c)]))
 encoded=pr.tokenize(train,rng)
 mp=pd.Series(encoded.to_numpy(),index=train).groupby(level=0).first()
 z=val.map(mp);miss=z.isna()
 if miss.any():
  assert c=='full_name'
  z.loc[miss]=pr.tokenize(val[miss],rng)
 out=pd.concat([encoded,z]).sort_index()
 assert np.array_equal(pd.factorize(out)[0],pd.factorize(d[c])[0])
 return out
def full(d,tr,va,s,t):
 allowed=sc[t]
 w=d[[f for f in allowed if f in d]].copy()
 for c in [*pr.LABELS,*pr.NOISE,'engagement_score','tenure_ye']:
  if c not in w:w[c]=0
 w=w.reindex(range(80000))
 for c in set(pr.DIRECT)&set(w):w.loc[va,c]=np.nan
 a=pr.release_features(w,'full',s,.01).loc[d.index,allowed].copy()
 for c in allowed:
  if c in pr.DIRECT:
   z=token(d,tr,va,s,c)
   np.testing.assert_array_equal(z.loc[tr],a.loc[tr,c]);a[c]=z
  elif c in pr.NOISE:
   expected=d[c].to_numpy()*(1+np.random.default_rng([s,pr.NOISE.index(c)]).normal(0,.01,80000)[d.index])
   np.testing.assert_array_equal(a[c],expected)
  elif c not in (*pr.DATES,*deps):a[c]=a[c].astype(d[c].dtype)
 assert not a.isna().any().any() and a.index.equals(d.index)
 return a
def labels(d,tr,s):
 med=d.loc[tr,'balance'].median();assert med==sett['classes'][str(s)]['median_train']
 return dict(geography=d.origin_province.eq(pr.HCMC).astype(int),churn=d.exit.astype(int),age=d.age.ge(50).astype(int),balance=d.balance.ge(med).astype(int))
def design(d,tr,va,s,t):
 a=full(d,tr,va,s,t)
 forbid=set(pr.IDENTITY+pr.LABELS)|{'row_index'}
 if t not in primary:forbid.update(['age','gender','full_name'])
 if t=='balance':forbid.update(['balance','balance_income_ratio'])
 assert not forbid.intersection(a)
 b=d.copy()
 for f in forbid.intersection(d):b[f]=0
 pd.testing.assert_frame_equal(a,full(b,tr,va,s,t),check_exact=True)
 for g,cols in groups.items():
  use=fields(sc[t],g)
  assert len(use)<len(a.columns)
  for k,v in deps.items():
   if k in use:assert set(v)<=set(use)
  b=d.copy()
  for f in cols:b[f]=d[f].iloc[::-1].values
  if 'address' in cols:b['address']='constant'
  pd.testing.assert_frame_equal(a[use],full(b,tr,va,s,t)[use],check_exact=True)
 return a
def prior(t,s,g,x,va,y):
 if t=='balance' and g in ['Full','G3']:
  branch='primary' if g=='Full' else 'ablation'
  v=sett['records'][f'balance_{branch}_HGB_full_{s}']
  path=V/v['pipeline'];assert sha(path)==v['hash_model'] and sha(V/v['path'])==v['hash_prob']
  b=rd(V/v['path']);p=b.p1.to_numpy();th=v['threshold']
  assert list(x)==sett['features']['balance_'+branch]
 elif t=='age' and g=='Full':
  f=T/'validation_probabilities.csv.gz'
  assert sha(f)==js(T/'run.json')['hashes'][f.as_posix()]
  b=rd(f).query('target=="age_ge50" and model=="HGB" and condition=="full" and seed==@s')
  r=rd(T/'validation_thresholds.csv').query('target=="age_ge50" and model=="HGB" and condition=="full" and seed==@s').iloc[0]
  path=T/r.file;assert sha(path)==r.sha256
  p=b.probability.to_numpy();th=r.threshold
 else:return None,'new'
 np.testing.assert_array_equal(b.row_index,va);np.testing.assert_array_equal(b.label,y)
 assert ev.choose_threshold(y,p)==th
 model=joblib.load(path);assert list(model.feature_names_in_)==list(x) and model[-1].n_iter_==150 and model[-1].random_state==s
 probs=model.predict_proba(x.loc[va])
 if t=='age' and np.max(abs(probs[:,1]-p))>1e-12:return None,'new_B2_token_order_not_verified'
 near(probs[:,1],p);return p,'reuse_B2' if t=='age' else 'reuse_B33'
def run():
 check();root=Q/'records';root.mkdir(exist_ok=True)
 for s in seeds:
  d,tr,va=inputs(s);ys=labels(d,tr,s);cache={}
  for t in tasks:
   try:
    if t=='churn':x=cache['main']
    else:x=design(d,tr,va,s,t)
    if t=='geography':cache['main']=x
    if t not in primary:pd.testing.assert_frame_equal(cache['main'][sc[t]],x,check_exact=True)
    y=ys[t].loc[va].to_numpy();train=ys[t].loc[tr].to_numpy()
    assert set(y)==set(train)=={0,1}
   except Exception:
    (A/f'blocked_{s}_{t}.txt').write_text(traceback.format_exc(),encoding='utf8');print('BLOCK',s,t,traceback.format_exc()[-300:],flush=True);continue
   for r in lock['configurations']:
    if r['seed']!=s or r['task']!=t:continue
    l=r['model'];g=r['config'];stem=f'{s}_{t}_{l}_{g}'
    dst=root/(stem+'.json')
    if dst.exists():continue
    info=dict(task=t,model=l,seed=s,config=g,start=now())
    if g!='Full' and not js(root/f'{s}_{t}_{l}_Full.json').get('passed'):continue
    start=time.perf_counter()
    try:
     cols=r['fields'].split('|');assert cols==fields(sc[t],g)
     a=x[cols];p,src=prior(t,s,g,a,va,y);n=150
     info.update(source=src)
     if p is None:
      with (root/(stem+'.started')).open('x') as f:f.write(now())
      pipe=ev.make_model(a,l,s)
      with warnings.catch_warnings():
       warnings.simplefilter('error',ConvergenceWarning)
       pipe.fit(a.loc[tr],train)
      n=int(np.asarray(pipe[-1].n_iter_).max())
      assert list(pipe.classes_)==[0,1] and (n==150 if l=='HGB' else n<1000)
      probs=pipe.predict_proba(a.loc[va]);near(probs.sum(1),1);p=probs[:,1]
     assert np.isfinite(p).all() and p.min()>=0 and p.max()<=1
     th=ev.choose_threshold(y,p);out=ev.measure(y,p,th)
     out.update(brier=brier_score_loss(y,p),log_loss=log_loss(y,p))
     info.update(passed=True,n_iter=n,metrics={k:v.item() if isinstance(v,np.generic) else v for k,v in out.items()})
    except Exception as e:
     info.update(passed=False,error=type(e).__name__,detail=str(e)[:300]);print('BLOCK',stem,traceback.format_exc()[-400:],flush=True)
    info.update(seconds=time.perf_counter()-start,end=now());dump(dst,info)
   print(s,t,len(list(root.glob('*.json'))),flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):run()

