from c52_base import *
def freeze():
 assert not lk.exists() and history()==js(au/'history.json')
 d,y=inputs52()
 # synthetic smoke check including unseen names and isolated transformations
 b=d.iloc[:8].copy()
 b['address']='A';b['full_name']=['a','b','a','c','d','d','e','b']
 tr=b.index[:4].to_numpy()
 a,c=[release(b,tr,v.to_numpy(),42) for v in (b.index[4:6],b.index[6:])]
 for l in schemas:pd.testing.assert_frame_equal(a[l].loc[tr],c[l].loc[tr],check_exact=True)
 pars={};stats=[]
 for (i,j),(tr,va,te) in splits(d,y):
  s=41+i
  f=priv/f'split_{i}_{j}.npz'
  np.savez(f,train=tr,inner=va,outer=te)
  x=release(d,tr,va,s)
  if j==1:
   b=d.copy()
   for field in [*pr.LABELS,'id']:b[field]=0
   z=release(b,tr,va,s)
   for l in schemas:
    pd.testing.assert_frame_equal(x[l],z[l],check_exact=True)
    for m in models:
     p=ev.make_model(x[l],m,s)
     pars[name([i,l,m])]=dict(classifier=p[-1].get_params(),preprocessing=str(p[0]))
   for field in policy.G1+policy.G2:b[field]=0
   pd.testing.assert_frame_equal(policy.release(b,s),policy.release(d,s),check_exact=True)
  stats.append(dict(repeat=i,fold=j,sha256=sha(f),inner_seed=5200+10*i+j,outer_seed=5100+i,model_noise_seed=s,**{p+'_'+str(k):int(n) for p,v in zip(['train','inner','outer'],[tr,va,te]) for k,n in (2*y['geography']+y['churn']).loc[v].value_counts().items()}))
 save(au/'splits.csv',stats)
 sources={str(p):sha(p) for p in [md,au/'history.json',au/'splits.csv',P('c52_base.py'),P('c52_fit.py'),pr.DATASET,S,*map(P,['protocol.py','evaluation.py','pipeline_v2_candidate_a.py','c3_run.py','c3_lock.py','c4_common.py','c12_check.py'])]}
 obj=dict(utc=now(),sources=sources,schemas=schemas,params=pars,grid=grid,splits=stats,protocol=read(md),resources=mem(),versions=[platform.python_version(),np.__version__,pd.__version__,sklearn.__version__])
 dump(lk,obj)
 (prot/'locked_protocol.sha256').write_text(sha(lk),encoding='ascii')
 print(obj['utc'],sha(lk),mem(),flush=True)
def verify():
 assert __debug__ and sha(lk)==read(prot/'locked_protocol.sha256')
 cfg=js(lk)
 assert cfg['grid']==list(map(list,grid)) and cfg['schemas']==schemas and cfg['versions']==[platform.python_version(),np.__version__,pd.__version__,sklearn.__version__]
 for f,v in cfg['sources'].items():assert sha(f)==v,f
 assert history()==js(au/'history.json')
 for row in cfg['splits']:assert sha(priv/(name(['split',row['repeat'],row['fold']])+'.npz'))==row['sha256']
def atomic(f,o):
 t=f.with_suffix('.tmp');dump(t,o);t.replace(f)
def predict(p,x,v,y,f):
 z=p.predict_proba(features(x,v))[:,1]
 assert len(z)==8202 and np.isfinite(z).all() and ((z>=0)&(z<=1)).all()
 np.savez(f,row=v,y=y.loc[v].to_numpy(),p=z)
 return z
def execute():
 verify()
 d,y=inputs52()
 n=0
 for (i,j),(tr,va,te) in splits(d,y):
  for u,v in zip(np.load(priv/f'split_{i}_{j}.npz').values(),[tr,va,te]):np.testing.assert_array_equal(u,v)
  x=release(d,tr,va,41+i)
  for t,m,l in itertools.product(primary,models,schemas):
   k=(i,j,t,m,l);a=priv/name(k);a.mkdir(exist_ok=True)
   mf,inn,rec,of,done=[a/f for f in ('fitted.joblib','inner.npz','threshold.json','outer.npz','done.json')]
   if rec.exists():
    r=js(rec)
    assert r['model_sha']==sha(mf) and r['inner_sha']==sha(inn) and r['lock']==sha(lk) and r['id']==name(k)
    continue
   with (a/'start.json').open('x') as f:json.dump(dict(start=now(),lock=sha(lk)),f)
   try:
    start=now();xx=features(x[l],tr);yy=y[t].loc[tr].to_numpy()
    p=ev.make_model(xx,m,41+i)
    with warnings.catch_warnings():
     warnings.simplefilter('error',ConvergenceWarning)
     t0=time.perf_counter();cpu=time.process_time()
     p.fit(xx,yy)
     sec=time.perf_counter()-t0;cpu=time.process_time()-cpu
    it=int(np.asarray(p[-1].n_iter_).item())
    assert 0<it<1000 if m=='LR' else it==150
    assert list(p.feature_names_in_)==schemas[l]
    joblib.dump(p,mf,compress=1)
    z=predict(p,x[l],va,y[t],inn)
    th=ev.choose_threshold(y[t].loc[va].to_numpy(),z)
    atomic(rec,dict(id=name(k),lock=sha(lk),start=start,locked=now(),iterations=it,threshold=th,train_rate=yy.mean(),fit_seconds=sec,cpu_seconds=cpu,model_sha=sha(mf),inner_sha=sha(inn),**mem()))
   except Exception as e:
    atomic(a/'failure.json',dict(time=now(),error=repr(e)));raise
  xo=release(d,tr,te,41+i)
  for l in schemas:pd.testing.assert_frame_equal(x[l].loc[tr],xo[l].loc[tr],check_exact=True)
  for t,m,l in itertools.product(primary,models,schemas):
   a=priv/name([i,j,t,m,l]);of=a/'outer.npz';done=a/'done.json';rec=a/'threshold.json'
   if done.exists():
    assert js(done)['outer_sha']==sha(of) and js(done)['threshold_sha']==sha(rec)
   else:
    begin=now()
    predict(joblib.load(a/'fitted.joblib'),xo[l],te,y[t],of)
    atomic(done,dict(begin=begin,end=now(),outer_sha=sha(of),threshold_sha=sha(rec)))
   n+=1;atomic(root/'progress.json',dict(completed=n,total=120,last=a.name,utc=now()))
  del x,xo
  print(n,now(),mem(),flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):
  if not lk.exists():freeze()
  execute()
