from c4_common import *
import c51_audit as h, ctypes,ast
from sklearn.model_selection import StratifiedKFold,train_test_split
root=R/'privacy_robustness_c5_2'
out,rep,au,priv,prot,fig=[root/k for k in ['data','reports','audit','private','protocol','figures']]
md=rep/'C5_2_INTERNAL_ROBUSTNESS_PROTOCOL.md'
lk=prot/'locked_protocol.json'
schemas={'V1':cols['Full'],'V2':cols['V2']}
keys=['repeat','fold','task','model']
grid=list(itertools.product(range(1,4),range(1,6),primary,models,schemas))
def name(k):return '_'.join(map(str,k))
def mem():
 a=(ctypes.c_ulonglong*8)();a[0]=64
 assert ctypes.windll.kernel32.GlobalMemoryStatusEx(a)
 b=(ctypes.c_size_t*12)()
 assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),b,ctypes.sizeof(b))
 return dict(available_MiB=a[2]//2**20,peak_process_MiB=b[1]//2**20,disk_free_MiB=shutil.disk_usage('.').free//2**20)
def history():
 prev=js(h.A/'before.json')
 for p in [B,C,Q,O,h.T]:
  for f,v in js(p/'audit/manifest.json')['files'].items():prev[(p/f).as_posix()]=v['sha256'] if isinstance(v,dict) else v
 for r in rd(h.A/'analysis_files.csv').itertuples():prev[r.file]=r.sha256
 for p in guides:prev.pop(p.as_posix(),None)
 for f,v in prev.items():assert sha(f)==v,f
 for p,n in [(B/'master/experiments_360.csv',360),(B/'ablation/monthly_ir_12.csv',12),(C/'data/conditions_108.csv',108),(Q/'data/validation_metrics.csv',126),(O/'data/validation_metrics_48.csv',48)]:assert sum(1 for r in h.csv.reader(P(p).open(encoding='utf-8-sig')))==n+1
 legacy()
 return prev
def inputs52():
 a=rd(S)
 assert set(a.seed)==set(seeds)
 for s,b in a.groupby('seed'):
  assert sorted(b.row_index)==list(range(80000)) and b.partition.value_counts().to_dict()==dict(train=48000,validation=16000,test=16000)
 ex=np.unique(a.loc[a.partition=='test','row_index'])
 ix=np.setdiff1d(np.arange(80000),ex)
 assert len(ex)==38990 and len(ix)==41010 and not np.intersect1d(ix,ex).size
 d=pd.read_csv(pr.DATASET,skiprows=ex+1)
 assert d.shape==(41010,26) and d.id.is_unique and not d[list(pr.LABELS)].isna().any().any()
 d.index=ix
 y=dict(geography=d.origin_province.eq(pr.HCMC).astype(int),churn=d.exit.astype(int))
 return d,y
def splits(d,y):
 z=2*y['geography']+y['churn']
 for i in range(1,4):
  seen=[]
  for j,(dev,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=5100+i).split(d,z),1):
   tr,va=train_test_split(dev,test_size=.25,stratify=z.iloc[dev],random_state=5200+10*i+j)
   assert [len(tr),len(va),len(te)]==[24606,8202,8202]
   assert sorted(np.r_[tr,va,te])==list(range(len(d)))
   for ids in [tr,va,te]:assert set(z.iloc[ids])==set(range(4))
   seen.extend(te)
   yield (i,j),tuple(d.index.to_numpy()[k] for k in (tr,va,te))
  assert sorted(seen)==list(range(len(d)))
def release(d,tr,va,s):
 b=d.loc[np.sort(np.r_[tr,va])]
 assert b.loc[va,'address'].isin(b.loc[tr,'address']).all()
 x=full(b,tr,va,s,'geography')
 with patch.object(pr,'tokenize',side_effect=AssertionError):
  a=policy.release(b,s)
 assert isinstance(a.index,pd.RangeIndex) and not a.attrs
 assert list(x)==schemas['V1'] and list(a)==schemas['V2'] and not set(x)&set((*pr.IDENTITY,*pr.LABELS,'row_index'))
 pd.testing.assert_frame_equal(a,x[list(a)].reset_index(drop=True),check_exact=True)
 a.index=x.index
 return dict(V1=x,V2=a)
def features(x,ids):return x.loc[ids].reset_index(drop=True)
def preflight():
 print(mem(),flush=True)
 prev=history()
 print('history',len(prev))
 docs=[*map(P,['AGENTS.md','CODEX_START.md','PROJECT_SCOPE.md','THESIS_ROADMAP.md','README.md']),*[f for p in [B,C,Q,O,h.T] for f in p.glob('reports/*.md')]]
 texts={f:read(f) for f in docs}
 texts[paper]=' '.join(e.text or '' for e in h.ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml')).findall('.//{*}t'))
 assert 'Controlled Attribute-Inference Evaluation' in texts[paper]
 for f in prev:
  if f.endswith('.py'):ast.parse(h.read(f))
  if f.endswith('.json'):h.js(f)
 print(len(texts),len(texts[paper]),sum(map(len,texts.values())))
 for f,t in texts.items():print(f.name,t.splitlines()[0][:60])
 d,y=inputs52()
 print(pd.crosstab(*y.values()))
 for k,(tr,va,te) in splits(d,y):
  print(k,[(~d.loc[v,'address'].isin(d.loc[tr,'address'])).sum() for v in [va,te]])
 assert len(grid)==120
 for p in [out,rep,au,priv,prot,fig]:p.mkdir(parents=True,exist_ok=True)
 save(au/'reading.csv',[dict(file=f.name,characters=len(t),sha256=sha(f)) for f,t in texts.items()])
 dump(au/'history.json',prev)
if __name__=='__main__':preflight()
