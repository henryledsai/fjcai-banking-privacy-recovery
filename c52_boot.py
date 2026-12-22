from c52_fit import *
from sklearn.metrics import roc_auc_score
ratios=[1,2,5,10,20]
def prepare():
 d,y=inputs52()
 arrays=[]
 for (i,j),(tr,va,te) in splits(d,y):
  sub=np.searchsorted(d.index,te)
  for t,m in itertools.product(primary,models):
   for l in schemas:
    a=priv/name([i,j,t,m,l])
    assert sha(a/'outer.npz')==js(a/'done.json')['outer_sha']
    z=np.load(a/'outer.npz')
    p=z['p'];v=z['y']
    assert np.array_equal(z['row'],te) and np.array_equal(v,y[t].loc[te])
    th=js(a/'threshold.json')['threshold']
    if l=='V1':base=th
    u=np.unique(p,return_inverse=True)[1]
    ids=np.where(v==1)[0];neg=np.where(v==0)[0]
    errors=[]
    if t=='churn':
     for cut in (th,base):errors.extend([sub[(p>=cut)&(v==0)],sub[(p<cut)&(v==1)]])
    arrays.append((sub,v,p,u[ids],u[neg],sub[ids],sub[neg],u.max()+1,errors,th,base))
 return arrays
def draw(arr,w,check=False):
 aucs=[];counts=[]
 for sub,v,p,g,h1,pos,neg,n,errors,th,base in arr:
  a=np.bincount(g,w[pos],minlength=n);b=np.bincount(h1,w[neg],minlength=n)
  if not a.sum()*b.sum():return None
  score=a@(b.cumsum()-.5*b)/(a.sum()*b.sum())
  aucs.append(score)
  if errors:counts.append([w[e].sum() for e in errors])
  if check:
   idx=np.repeat(np.arange(len(v)),w[sub])
   near(score,roc_auc_score(v[idx],p[idx]))
   if errors:
    exact=[]
    for cut in (th,base):
     pred=p[idx]>=cut
     exact.extend([sum(pred & (v[idx]==0)),sum(~pred & (v[idx]==1))])
    np.testing.assert_array_equal(counts[-1],exact)
 a=np.array(aucs).reshape(3,5,2,2,2).mean(1).mean(0).reshape(-1,2)
 c=np.array(counts).reshape(3,5,2,2,2,2).sum(1).mean(0)*1000/w.sum()
 return np.vstack([a,*[ (c[...,0]+r*c[...,1]).transpose(0,2,1).reshape(-1,2) for r in ratios]])
def boot():
 assert js(root/'progress.json')['completed']==120
 verify()
 arr=prepare();point=draw(arr,np.ones(41010,dtype=int),True)
 rng=np.random.default_rng(53101);res=[];bad=[]
 for b in range(2000):
  w=np.bincount(rng.integers(41010,size=41010),minlength=41010)
  a=draw(arr,w,b in [0,999,1999])
  if a is None:bad.append(b)
  else:res.append(a)
  if b%500==0:print(b,now(),mem(),flush=True)
 dump(au/'bootstrap.json',dict(invalid=bad,valid=len(res),check=[1,1000,2000],unit='row_index',seed=53101))
 assert not bad
 np.save(priv/'bootstrap.npy',res)
 rows=[]
 specs=[(t,m,'auc','both',0) for t,m in itertools.product(primary,models)]+[('churn',m,'cost_1000',q,r) for r,m,q in itertools.product(ratios,models,'AB')]
 for (t,m,k,q,r),v,a in zip(specs,point,np.array(res).transpose(1,0,2)):
  row=dict(task=t,model=m,metric=k,policy=q,ratio=r,valid=len(res))
  for col,x,z in zip(['V1','V2','delta'],[*v,v[1]-v[0]],[*a.T,a[:,1]-a[:,0]]):
   lo,hi=np.quantile(z,[.025,.975])
   for value,alpha in zip([lo,hi],[.025,.975]):
    i=1999*alpha;u=int(i);s=sorted(z);near(value,s[u]+(i-u)*(s[u+1]-s[u]))
   row.update({col:x,col+'_lo':lo,col+'_hi':hi})
  rows.append(row)
 save(out/'bootstrap_intervals.csv',rows)
if __name__=='__main__':
 with threadpool_limits(limits=1):boot()
