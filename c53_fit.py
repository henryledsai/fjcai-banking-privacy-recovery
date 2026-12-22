from c53_base import *
from threadpoolctl import threadpool_info
grid53=list(itertools.product(range(1,4),range(1,6),new,models))
def check53():
 assert __debug__ and sha(lock53)==read(protocol/'locked_protocol.sha256')
 for f,v in js(lock53)['hashes'].items():assert sha(f)==v,f
 assert read52()==js(audit/'before.json')
def freeze():
 assert not lock53.exists() and not js(audit/'gate.json')['blocked']
 assert read52()==js(audit/'before.json')
 d=dataset();x=views(d,1);params={}
 for size,m in itertools.product(x,models):
  p=ev.make_model(x[size],m,42);a=p[-1].get_params();a['random_state']='41 + repeat'
  params[str(size)+m]=dict(model=a,preprocessor=str(p[0]))
 files=[doc53,P('c53_base.py'),P('c53_fit.py'),P('evaluation.py'),P('pipeline_v2_candidate_a.py'),P('protocol.py'),lk,pr.DATASET,S,audit/'gate.json',audit/'before.json',audit/'splits.csv',data/'proxy.csv',b33]
 cfg=dict(timestamp=now(),hashes={f.as_posix():sha(f) for f in files},plan=read(doc53),occupation=occ,schemas={t:schema(t) for t in K53},order=list(K53),grid=grid53,params=params,random_seed=53103,bootstrap_seed=53101,resources=mem(),versions=[np.__version__,pd.__version__,sklearn.__version__,platform.python_version()])
 dump(lock53,cfg);(protocol/'locked_protocol.sha256').write_text(sha(lock53),encoding='ascii')
 print(cfg['timestamp'],sha(lock53),flush=True)
def loc(i,j,t,m):return (priv/name([i,j,t,m,'V2']) if t=='geography' else local/name([i,j,t,m]))
def values(p,x,k):
 z=p.predict_proba(x)
 assert list(p.classes_)==list(range(k)) and z.shape==(8202,k) and ((z>=0)&(z<=1)).all()
 near(z.sum(1),1)
 return z
def fit53():
 check53();d=dataset();n=0;failed=set()
 for i,j in series53:
  if j==1:vs=views(d,i)
  tr,va,te=idx(i,j);labs,med=labels53(d,tr)
  for t,m in itertools.product(new,models):
   if t in failed:continue
   a=loc(i,j,t,m);a.mkdir(exist_ok=True)
   if (a/'failed.json').exists():failed.add(t);continue
   mf,rec,inn,outer,done=[a/f for f in ['fit.joblib','locked.json','inner.npz','outer.npz','done.json']]
   x=vs[len(schema(t))];y=labs[t];k=K53[t]
   if rec.exists():
    r=js(rec)
    assert sha(mf)==r['fit_sha'] and sha(inn)==r['inner_sha'] and sha(lock53)==r['protocol']
    if not done.exists():p=joblib.load(mf)
   else:
    start=now()
    with (a/'start.json').open('x') as f:json.dump(dict(start=start,lock=sha(lock53)),f)
    try:
     xx=features(x,tr);yy=y.loc[tr].to_numpy()
     assert list(xx)==schema(t) and isinstance(xx.index,pd.RangeIndex)
     p=ev.make_model(xx,m,41+i)
     t0=time.perf_counter();cpu=time.process_time()
     z=p[0].fit_transform(xx,yy)
     assert z.shape[0]==len(tr) and list(p[0].feature_names_in_)==schema(t)
     assert np.isfinite(z if isinstance(z,np.ndarray) else z.data).all()
     assert p[0].named_transformers_['numerical'][-1].n_samples_seen_==len(tr)
     with warnings.catch_warnings():
      warnings.simplefilter('error',ConvergenceWarning)
      p[-1].fit(z,yy)
     dur=time.perf_counter()-t0;cpu=time.process_time()-cpu
     it=int(np.max(p[-1].n_iter_))
     assert (0<it<1000 if m=='LR' else it==150)
     probs=values(p,features(x,va),k);truth=y.loc[va].to_numpy()
     th=ev.choose_threshold(truth,probs[:,1]) if k==2 else None
     np.savez(inn,row=va,y=truth,p=probs)
     joblib.dump(p,mf,compress=1)
     atomic(rec,dict(start=start,locked=now(),protocol=sha(lock53),id=a.name,iterations=it,threshold=th,fit_sha=sha(mf),inner_sha=sha(inn),fit_seconds=dur,cpu_seconds=cpu,width=z.shape[1],schema_hash=digest(schema(t)),**mem()))
     del z
    except Exception as e:
     print(a,e,flush=True);failed.add(t);atomic(a/'failed.json',dict(error=repr(e),utc=now()));continue
   if not done.exists():
    begin=now()
    np.savez(outer,row=te,y=y.loc[te].to_numpy(),p=values(p,features(x,te),k))
    atomic(done,dict(begin=begin,end=now(),outer_sha=sha(outer),lock_sha=sha(rec)))
   assert sha(outer)==js(done)['outer_sha'] and sha(rec)==js(done)['lock_sha']
   n+=1;atomic(home/'progress.json',dict(utc=now(),done=n,total=150,failed=sorted(failed),last=a.name))
  print(i,j,n,mem(),now(),flush=True)
 assert n==150
if __name__=='__main__':
 with threadpool_limits(limits=1):
  if not lock53.exists():freeze()
  fit53()
