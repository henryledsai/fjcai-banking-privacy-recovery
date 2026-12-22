"""Supplementary intervals. Marginal only, same resamples and fixed points."""
from c53_boot import *
def average_pr(y,v,w):
 u,b=np.unique(-v,return_inverse=True);n=len(u)
 ids=np.flatnonzero(y);pos=b[ids];out=[]
 for z in w:
  wt=np.bincount(b,z,minlength=n);ht=np.bincount(pos,z[ids],minlength=n)
  use=wt>0
  a=ht[use];pr=a.cumsum()/wt[use].cumsum()
  ap=a@pr/a.sum();out.append((ap,.5*(ap+(a[0]+a[1:]@pr[:-1])/a.sum())))
 return np.array(out).T
def direct_stats(raw,v,med,w):
 e=abs(v-raw);u=raw!=0;rel=e[u]/abs(raw[u]);lo=raw<med
 def quant(z,ws):
  order=z.argsort();s=z[order]
  levels=np.array([.5,.9,.95,.99])
  result=[]
  for a in ws:
   c=a[order].cumsum();rank=levels*(float(c[-1])-1);l=rank.astype(int)
   result.append(s[c.searchsorted(l+1)]+(rank-l)*(s[c.searchsorted(np.ceil(rank).astype(int)+1)]-s[c.searchsorted(l+1)]))
  return np.array(result).T
 r={};row=w.sum(1)
 for field,b in [('ae',quant(e,w)),('rel',quant(rel,w[:,u]))]:
  for q,y in zip([50,90,95,99],b):r[field+'_q'+str(q)]=y
 r['median_ae']=r['ae_q50'];r['rmse']=np.sqrt((w@(e**2))/row)
 r['mean_relative']=(w[:,u]@rel)/w[:,u].sum(1)
 r['low_high_given_low']=(w@(lo&(v>=med)).astype(float))/(w@lo.astype(float))
 r['high_low_given_high']=(w@(~lo&(v<med)).astype(float))/(w@(~lo).astype(float))
 a,b,c,d1,f=((w@np.column_stack([raw,v,raw.astype(float)**2,v*v,raw*v]))/row[:,None]).T
 r['pearson']=(f-a*b)/np.sqrt((c-a*a)*(d1-b*b))
 x,y=[np.unique(z,return_inverse=True)[1] for z in (raw,v)]
 def ranks(g,z):
  cnt=np.bincount(g,z);return (cnt.cumsum()-.5*cnt-.5*cnt.sum())[g]
 rho=[]
 for z in w:
  a=ranks(x,z);b=ranks(y,z);rho.append((z*a)@b/np.sqrt(((z*a)@a)*((z*b)@b)))
 r['spearman']=np.array(rho)
 return r
def extra():
 check53();d=dataset();weights=draws53();res={}
 for i,j in series53:
  tr,va,te=idx(i,j);labs,med=labels53(d,tr)
  w=np.ascontiguousarray(weights[:,d.index.get_indexer(te)])
  raw=d.loc[te,'balance'].to_numpy();v=policy.release(d.loc[te],41+i).balance.to_numpy()
  for k,x in direct_stats(raw,v,med,w).items():res['direct','A',k]=res.get(('direct','A',k),0)+x/15
  for t,k in K53.items():
   y=labs[t].loc[te].to_numpy()
   for m,p,th in points(i,j,t,'outer',labs[t].loc[tr].to_numpy()):
    if k==2:
     ap,pr1=average_pr(y,p[:,1],w)
     vals=dict(ap=ap,pr_auc=pr1)
    else:
     vals=dict(macro_auc_ovr=np.mean([weighted_auc(y==c,p[:,c],w) for c in range(k)],axis=0))
    if j==1:
     z=np.repeat(np.arange(len(y)),w[0].astype(int))
     if k==2:
      prec,rec,_=sm.precision_recall_curve(y[z],p[z,1]);near(sm.auc(rec,prec),pr1[0]);near(sm.average_precision_score(y[z],p[z,1]),ap[0])
     else:near(vals['macro_auc_ovr'][0],sm.roc_auc_score(y[z],p[z],multi_class='ovr'))
    for f,z in vals.items():res[t,m,f]=res.get((t,m,f),0)+z/15
  print(i,j,now(),mem(),flush=True)
 save(audit/'extra.csv',[dict(task=t,method=m,metric=f,reference='none',valid=len(z),lo=np.quantile(z,.025),hi=np.quantile(z,.975)) for (t,m,f),z in res.items()])
if __name__=='__main__':
 with threadpool_limits(limits=1):extra()
