from c52_fit import *
import c52_base as old52
import unicodedata
from sklearn import metrics as sm
from scipy.stats import spearmanr
home=R/'privacy_residual_c5_3'
data,reports,audit,local,protocol,figs=[home/k for k in ['data','reports','audit','private','protocol','figures']]
doc53=reports/'C5_3_RESIDUAL_PRIVACY_PROTOCOL.md'
lock53=protocol/'locked_protocol.json'
b33=R/'extended_attribute_b3_3_official/locked_protocol.json'
occ=js(b33)['settings']['classes']['42']['labels']['occupation']
K53=dict(occupation=10,married=4,balance=2,gender=2,age=2,geography=2)
new=list(K53)[:-1]
series53=list(itertools.product(range(1,4),range(1,6)))
allow=list(policy.ALLOW)
small=[f for f in allow if f not in ['balance','balance_income_ratio']]
def schema(t):return small if t=='balance' else allow
def get53(f):return rd(data/(f+'.csv'))
def read52():
 assert sha(lk)==read(prot/'locked_protocol.sha256')=='52bd9bae238dffc4496a2675d3d7a34ad7c5d8b6515c206836c7e5ca7648aa9c'
 assert js(au/'audit.json')['status']=='PASS' and js(lk)['schemas']['V2']==allow
 oldfiles=js(au/'history.json');oldfiles[(priv/'before_README.md').as_posix()]=oldfiles.pop('README.md')
 for f,v in js(au/'manifest.json')['files'].items():oldfiles[(root/f).as_posix()]=v
 for r in rd(au/'code.csv').itertuples():oldfiles[r.file]=r.sha256
 for f,v in js(lk)['sources'].items():oldfiles[f]=v
 for f in [au/'manifest.json',b33,*P('.').glob('FJCAI2027_C*.zip')]:oldfiles[f.as_posix()]=sha(f)
 for f,v in oldfiles.items():assert sha(f)==v,f
 assert len(rd(B/'master/experiments_360.csv'))==360 and len(rd(B/'ablation/monthly_ir_12.csv'))==12
 return oldfiles
def dataset():
 d,y=inputs52()
 assert not d[['gender','age','occupation','married','balance']].isna().any().any()
 assert set(d.gender)=={'female','male'} and set(d.married)==set(range(4))
 assert all(row['labels']['occupation']==occ for row in js(b33)['settings']['classes'].values())
 for (i,j),ids in splits(d,y):
  path=priv/f'split_{i}_{j}.npz'
  assert sha(path)==js(lk)['splits'][(i-1)*5+j-1]['sha256']
  for key,val in zip(['train','inner','outer'],ids):np.testing.assert_array_equal(np.load(path)[key],val)
 return d
def idx(i,j):
 with np.load(priv/f'split_{i}_{j}.npz') as f:return tuple(f[k] for k in ['train','inner','outer'])
def labels53(d,tr):
 med=d.loc[tr,'balance'].median()
 u=d.occupation.str.normalize('NFC')
 assert sorted(u.loc[tr].unique())==occ
 return dict(geography=d.origin_province.eq(pr.HCMC).astype(int),gender=d.gender.eq('female').astype(int),age=d.age.ge(50).astype(int),balance=d.balance.ge(med).astype(int),married=d.married.astype(int),occupation=u.map(dict(zip(occ,range(10))))),med
def views(d,i):
 s=i+41
 with patch.object(pr,'tokenize',side_effect=AssertionError):
  a=policy.release(d,s)
 assert list(a)==allow and isinstance(a.index,pd.RangeIndex) and not a.attrs
 a.index=d.index
 # Build controlled input without ever passing balance to feature engineering.
 b=d[[f for f in policy.INPUTS if f!='balance']].copy()
 for f in pr.NOISE[1:]:
  b[f]*=1+np.random.default_rng([s,pr.NOISE.index(f)]).normal(0,.01,80000)[d.index]
 for f in pr.DATES:b[f]=(pd.to_datetime(b[f],format='%d/%m/%Y')-pd.Timestamp('1970-01-01')).dt.days.astype(float)
 b['customer_value_score']=.4*b.engagement_score+.4*b.credit_sco+.2*b.tenure_ye
 b['risk_credit_ratio']=b.risk_score/(b.credit_sco+1)
 pd.testing.assert_frame_equal(b,a[small],check_exact=True)
 for j,f in enumerate(pr.NOISE):np.testing.assert_array_equal(a[f],d[f]*(1+np.random.default_rng([s,j]).normal(0,.01,80000)[d.index]))
 np.testing.assert_array_equal(a.balance_income_ratio,a.balance/(a.monthly_ir+1))
 assert not a.isna().any().any() and len(small)==18 and not set(allow)&set(policy.G1+policy.G2+pr.IDENTITY+pr.LABELS)
 return {20:a,18:b}
def lookup(x,tr,va,y,k):
 # Factorization identifies equal keys only. Labels and frequencies come from training.
 g=pd.factorize(pd.util.hash_pandas_object(x.loc[np.r_[tr,va]],index=False))[0]
 a,b=g[:len(tr)],g[len(tr):]
 n=np.bincount(k*a+y.loc[tr].to_numpy(),minlength=k*(g.max()+1)).reshape(-1,k)
 counts=n.sum(1);seen=counts[b]>0;pure=(n.max(1)==counts)&(counts>0)
 correct=n[b].argmax(1)==y.loc[va].to_numpy()
 return dict(train_keys=int(sum(counts>0)),pure_train_keys=int(pure.sum()),matched=int(seen.sum()),coverage=seen.mean(),correct=int(sum(correct&seen)),pure_matched=int(pure[b].sum()),pure_correct=int(sum(correct&pure[b])),supported=int(sum(counts[b]>=5)),deterministic=bool(seen.any() and pure.sum()==sum(counts>0) and correct[seen].all()))
def context():
 assert not lock53.exists()
 for p in [data,reports,audit,local,protocol,figs]:p.mkdir(parents=True,exist_ok=True)
 before=read52();dump(audit/'before.json',before)
 for k,v in js(au/'audit.json')['guides_after'].items():assert sha(k)==v
 docs=[*P('.').glob('*.md'),P('pipeline_v2_candidate_a.py'),*[p for r in R.iterdir() if r.name.startswith(('multi_attribute','extended_attribute','privacy_')) and r!=home for p in r.rglob('*.md')]]
 texts={p:read(p) for p in docs}
 texts[paper]=' '.join(e.text or '' for e in h.ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml')).findall('.//{*}t'))
 assert 'Controlled Attribute-Inference Evaluation' in texts[paper]
 save(audit/'documents.csv',[dict(path=p.as_posix(),sha256=sha(p),characters=len(v)) for p,v in texts.items()])
 print(len(texts),len(before),mem(),flush=True)
 d=dataset();checks=[];proxy=[];blocked=set()
 for i,j in series53:
  tr,va,te=idx(i,j);labs,med=labels53(d,tr)
  if j==1:
   v=views(d,i)
   for f in ['gender','age','married','occupation','origin_province','exit','id','full_name','address','balance']:
    z=d.copy();z[f]=0 if f!='balance' else z.balance+1234
    w=views(z,i)
    for count in ([18] if f=='balance' else [18,20]):pd.testing.assert_frame_equal(w[count],v[count],check_exact=True)
  for t,k in K53.items():
   y=labs[t];x=v[len(schema(t))]
   for role,ids in zip(['train','inner','outer'],[tr,va,te]):
    if set(y.loc[ids])!=set(range(k)):blocked.add(t)
    checks.append(dict(repeat=i,fold=j,task=t,part=role,n=len(ids),classes=y.loc[ids].nunique(),min_support=y.loc[ids].value_counts().min(),median_train=med))
   if t in blocked:continue
   probes={f:x[[f]] for f in x}
   for fs in [('customer_segment','loyalty_level','cluster_group'),('engagement_score','digital_behavior'),('risk_segment','cluster_group'),('monthly_ir','customer_segment'),('nums_card','nums_service','tenure_ye'),('customer_segment','digital_behavior','risk_segment','cluster_group')]:probes['+'.join(fs)]=x[list(fs)]
   probes['monthly_ir_decile']=pd.DataFrame(dict(bin=np.searchsorted(x.loc[tr,'monthly_ir'].quantile(np.arange(.1,1,.1)),x.monthly_ir)),index=x.index)
   for f,frame in probes.items():
    rec=lookup(frame,tr,va,y,k)
    if rec['deterministic'] and rec['supported']>0:blocked.add(t)
    proxy.append(dict(repeat=i,fold=j,task=t,fields=f,**rec))
  print(i,j,blocked,flush=True)
 save(data/'proxy.csv',proxy);save(audit/'splits.csv',checks)
 dump(audit/'gate.json',dict(blocked=sorted(blocked),resources=mem(),utc=now()))
if __name__=='__main__':context()
