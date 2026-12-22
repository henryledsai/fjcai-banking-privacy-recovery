from c53_eval import *
def draws53():
 rng=np.random.default_rng(53101);w=np.empty((2000,41010),dtype='uint8')
 for z in w:
  u=np.bincount(rng.integers(41010,size=41010),minlength=41010)
  assert u.max()<256;z[:]=u
 return w
def weighted_auc(y,v,w):
 u,g=np.unique(v,return_inverse=True)
 a=np.flatnonzero(y);b=np.flatnonzero(~y);l=g[a];r=g[b];n=len(u)
 if n==1:return np.full(len(w),.5)
 if n==2:return .5*(1+(w@(y*(g==1)).astype(float))/(w@y.astype(float))-(w@((~y)*(g==1)).astype(float))/(w@(~y).astype(float)))
 res=np.empty(len(w))
 for i,z in enumerate(w):
  pos=np.bincount(l,z[a],minlength=n);neg=np.bincount(r,z[b],minlength=n)
  res[i]=pos@(neg.cumsum()-.5*neg)/(pos.sum()*neg.sum())
 return res
def bootstats(y,p,th,w,m):
 k=p.shape[1];pred=decide(p,th);n=w.sum(1)
 loss=-np.log(np.clip(p[np.arange(len(y)),y],np.finfo(float).eps,1))
 mat=w@np.column_stack([np.eye(k)[y],np.eye(k)[pred],np.eye(k)[y]*(y==pred)[:,None],loss])
 actual,guess,tp=np.split(mat[:,:3*k],3,axis=1)
 if np.any(actual==0):
  dump(audit/'invalid.json',dict(samples=np.flatnonzero((actual==0).any(1)).tolist()));raise ValueError('missing class')
 f=2*tp/(actual+guess)
 r=dict(accuracy=tp.sum(1)/n,balanced_accuracy=(tp/actual).mean(1),log_loss=mat[:,-1]/n)
 if k==2:
  v=p[:,1];r.update(roc_auc=weighted_auc(y==1,v,w),precision=safe(tp[:,1],guess[:,1]),recall=tp[:,1]/actual[:,1],f1=f[:,1],brier=(w@((v-y)**2))/n,bias=(w@(v-y))/n,predicted_positive_rate=guess[:,1]/n)
  bins=np.minimum(9,(v*10).astype(int));r['ece']=np.abs(w@(np.eye(10)[bins]*(v-y)[:,None])).sum(1)/n
 else:
  r.update(macro_f1=f.mean(1),weighted_f1=(f*actual).sum(1)/n,micro_f1=r['accuracy'])
  for c in range(k):
   r[f'f1_{c}']=f[:,c];r[f'precision_{c}']=safe(tp[:,c],guess[:,c]);r[f'recall_{c}']=tp[:,c]/actual[:,c]
 for ix in [0,1000]:
  ids=np.repeat(np.arange(len(y)),w[ix].astype(int))
  if k==2:near(sm.roc_auc_score(y[ids],p[ids,1]),r['roc_auc'][ix])
  else:near(sm.f1_score(y[ids],pred[ids],average='macro'),r['macro_f1'][ix])
 return r
def boot():
 check53();d=dataset();weights=draws53();res={};rows=[]
 for i,j in series53:
  folder=local/f'bootstrap_{i}_{j}.npz'
  if folder.exists():continue
  for t,m in itertools.product(new,models):
   a=loc(i,j,t,m)
   while not (a/'done.json').exists():
    assert not js(home/'progress.json')['failed']
    time.sleep(3)
   assert sha(a/'outer.npz')==js(a/'done.json')['outer_sha']
  tr,va,te=idx(i,j);labs,med=labels53(d,tr)
  w=np.ascontiguousarray(weights[:,d.index.get_indexer(te)])
  raw=d.loc[te,'balance'].to_numpy();v=policy.release(d.loc[te],41+i).balance.to_numpy()
  up=(raw<med)&(v>=med);down=(raw>=med)&(v<med)
  vals=(w@np.column_stack([abs(v-raw),up,down,~(up|down)]))/w.sum(1)[:,None]
  r={'direct|A|'+f:vals[:,q] for q,f in enumerate(['mae','low_high','high_low','retained'])}
  for t,k in K53.items():
   y=labs[t].loc[te].to_numpy()
   for m,p,th in points(i,j,t,'outer',labs[t].loc[tr].to_numpy()):
    for key,value in bootstats(y,p,th,w,m).items():r['|'.join([t,m,key])]=value
  tmp=folder.with_suffix('.tmp.npz');np.savez(tmp,**r);tmp.replace(folder)
  print(i,j,now(),mem(),flush=True)
 for i,j in series53:
  with np.load(local/f'bootstrap_{i}_{j}.npz') as z:
   for key in z:res[key]=res.get(key,0)+z[key]/15
 def add(t,m,f,z,ref='none'):
  assert np.isfinite(z).all()
  lo,hi=np.quantile(z,[.025,.975])
  rows.append(dict(task=t,method=m,metric=f,reference=ref,valid=len(z),lo=lo,hi=hi))
 for key,z in res.items():
  t,m,f=key.split('|');add(t,m,f,z)
  if m in models and f in ['roc_auc','macro_f1']:
   for b in bases:add(t,m,f,z-res['|'.join([t,b,f])],b)
 save(audit/'ci_raw.csv',rows)
 dump(audit/'bootstrap.json',dict(valid=2000,invalid=0,crosschecked=[1,1001],rng=53101,weights_sha256=hashlib.sha256(weights).hexdigest()))
if __name__=='__main__':
 with threadpool_limits(limits=1):boot()
