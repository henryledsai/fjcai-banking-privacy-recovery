from c53_fit import *
from scipy.stats import rankdata
from scipy.special import xlogy
bases=['majority','prior','random']
methods=models+bases
def baseline(y,k,n,i,j,t,part):
 prior=np.bincount(y,minlength=k)/len(y)
 z=np.random.default_rng([53103,i,j,list(K53).index(t),int(part=='outer')]).choice(k,n,p=prior)
 return dict(majority=np.tile(np.eye(k)[prior.argmax()],(n,1)),prior=np.tile(prior,(n,1)),random=np.eye(k)[z])
def points(i,j,t,part,train):
 k=K53[t]
 for m in models:
  a=loc(i,j,t,m)
  rec=js(a/('threshold.json' if t=='geography' else 'locked.json'))
  with np.load(a/(part+'.npz')) as f:p=f['p']
  if t=='geography':p=np.stack([1-p,p],axis=1)
  yield m,p,rec['threshold']
 for m,p in baseline(train,k,8202,i,j,t,part).items():yield m,p,.5 if k==2 else None
def decide(p,th):return p.argmax(1) if th is None else (p[:,1]>=th).astype(int)
def safe(a,b):return np.divide(a,b,out=np.zeros_like(a,dtype=float),where=b!=0)
def rankauc(y,p):
 a=y.sum()
 return (rankdata(p)[y==1].sum()-a*(a+1)/2)/(a*(len(y)-a))
def score(y,p,th,tag):
 k=p.shape[1];pred=decide(p,th);n=len(y)
 cm=np.bincount(y*k+pred,minlength=k*k).reshape(k,k)
 true=cm.sum(1);freq=cm.sum(0);hit=cm.diagonal()
 pp=safe(hit,freq);rc=hit/true;f1=2*hit/(true+freq)
 check=sm.precision_recall_fscore_support(y,pred,zero_division=0)
 for a,b in zip([pp,rc,f1,true],check):near(a,b)
 np.testing.assert_array_equal(sm.confusion_matrix(y,pred),cm)
 aucs=[rankauc(y==c,p[:,c]) for c in range(k)]
 r=dict(**tag,accuracy=hit.sum()/n,balanced_accuracy=rc.mean(),log_loss=sm.log_loss(y,p),predicted_classes=int((freq>0).sum()),top_share=freq.max()/n,majority_share=freq[tag['majority_id']]/n)
 near(-np.log(np.maximum(p[np.arange(n),y],np.finfo(float).eps)).mean(),r['log_loss'])
 near(r['accuracy'],sm.accuracy_score(y,pred));near(r['balanced_accuracy'],sm.balanced_accuracy_score(y,pred))
 bins=[]
 if k==2:
  v=p[:,1];prec,rec,_=sm.precision_recall_curve(y,v)
  bi=np.minimum((10*v).astype(int),9);ece=0
  for b in range(10):
   g=bi==b;ece+=abs((v[g]-y[g]).sum())/n
   bins.append(dict(**tag,bin_id=b,count=g.sum(),prob=v[g].mean() if g.any() else np.nan,observed=y[g].mean() if g.any() else np.nan))
  r.update(threshold=th,roc_auc=aucs[1],ap=sm.average_precision_score(y,v),pr_auc=sm.auc(rec,prec),precision=pp[1],recall=rc[1],f1=f1[1],brier=((v-y)**2).mean(),bias=(v-y).mean(),ece=ece,tn=cm[0,0],fp=cm[0,1],fn=cm[1,0],tp=cm[1,1],predicted_positive_rate=freq[1]/n)
  ref=ev.measure(y,v,th)
  for key in ref:
   if key!='prevalence':near(ref[key],r[key])
  near(r['brier'],sm.brier_score_loss(y,v))
  ix=np.argsort(-v);e=np.r_[np.where(np.diff(v[ix]))[0],n-1]
  tp=y[ix].cumsum()[e];q=np.r_[1,tp/(e+1)];h1=np.r_[0,tp/y.sum()]
  near(r['ap'],np.diff(h1)@q[1:]);near(r['pr_auc'],np.trapezoid(q,h1))
  r['primary']=r['roc_auc']
 else:
  r.update(macro_f1=f1.mean(),weighted_f1=f1@true/n,micro_f1=hit.sum()/n,macro_auc_ovr=np.mean(aucs))
  for m in ['macro','weighted','micro']:near(r[m+'_f1'],sm.f1_score(y,pred,average=m))
  near(r['macro_auc_ovr'],sm.roc_auc_score(y,p,multi_class='ovr'))
  r['primary']=r['macro_f1']
 cl=[dict(**tag,class_id=c,label=occ[c] if tag['task']=='occupation' else str(c),support=true[c],predicted=freq[c],share=freq[c]/n,precision=pp[c],recall=rc[c],f1=f1[c],auc=aucs[c]) for c in range(k)]
 mat=[dict(**tag,actual=c,predicted=l,count=cm[c,l]) for c,l in np.ndindex(k,k)]
 return r,cl,mat,bins
def exposure(i,j,d,tr,te,a):
 raw=d.loc[te,'balance'].to_numpy();v=a.loc[te,'balance'].to_numpy()
 med=d.loc[tr,'balance'].median();err=abs(v-raw);nz=raw!=0;rel=err[nz]/abs(raw[nz])
 lo=raw<med;up=lo&(v>=med);down=(~lo)&(v<med)
 tag=dict(repeat=i,fold=j)
 r=dict(**tag,median_train=med,mae=err.mean(),median_ae=np.median(err),rmse=np.sqrt(np.mean(err**2)),zeros=sum(~nz),mean_relative=rel.mean(),spearman=spearmanr(raw,v).statistic,pearson=np.corrcoef(raw,v)[0,1],retained=np.mean(lo==(v<med)),low_high=up.mean(),high_low=down.mean(),low_high_given_low=up.sum()/lo.sum(),high_low_given_high=down.sum()/(~lo).sum(),n_up=up.sum(),n_down=down.sum())
 for q in [50,90,95,99]:
  r['ae_q'+str(q)]=np.percentile(err,q);r['rel_q'+str(q)]=np.percentile(rel,q)
 edges=np.quantile(abs(d.loc[tr,'balance']-med),[.01,.05,.10,.25,.50])
 b=np.searchsorted(edges,abs(raw-med),side='right');dist=[]
 for l in range(6):
  sel=b==l
  dist.append(dict(**tag,band=l,left=np.r_[0,edges][l],right=np.r_[edges,np.inf][l],n=sel.sum(),up=up[sel].sum(),down=down[sel].sum(),rate=np.mean((up|down)[sel])))
 bins=[0,.25,.5,.75,1,1.5,2,2.5,3,np.inf]
 hist=[dict(**tag,lower_pct=bins[q],upper_pct=bins[q+1],n=c) for q,c in enumerate(np.histogram(100*rel,bins)[0])]
 near(r['retained']+r['low_high']+r['high_low'],1)
 assert sum(z['n'] for z in hist)==nz.sum() and sum(z['n'] for z in dist)==len(te)
 return r,dist,hist
def evaluate():
 check53();d=dataset();perf=[];cls=[];cms=[];cal=[];direct=[];bands=[];hist=[];logs=[]
 oldm=rd(out/'metrics_long.csv');oldm=oldm[(oldm.task=='geography')&(oldm.pipeline=='V2')&(oldm.policy=='A')].set_index(['repeat','fold','model','part'])
 for i,j in series53:
  if j==1:vs=views(d,i)
  tr,va,te=idx(i,j);labs,med=labels53(d,tr)
  e,b,hist1=exposure(i,j,d,tr,te,vs[20]);direct.append(e);bands+=b;hist+=hist1
  for t,k in K53.items():
   train=labs[t].loc[tr].to_numpy()
   for part,ids in [('inner',va),('outer',te)]:
    y=labs[t].loc[ids].to_numpy()
    for m,p,th in points(i,j,t,part,train):
     tag=dict(repeat=i,fold=j,task=t,method=m,part=part,majority_id=np.bincount(train).argmax())
     if m in models:
      a=loc(i,j,t,m);z=np.load(a/(part+'.npz'))
      assert np.array_equal(ids,z['row']) and np.array_equal(y,z['y'])
      if part=='inner' and k==2:assert th==ev.choose_threshold(y,p[:,1])
      if t!='geography':
       r=js(a/'locked.json');end=js(a/'done.json')
       assert sha(a/'locked.json')==end['lock_sha'] and sha(a/'fit.joblib')==r['fit_sha'] and r['protocol']==sha(lock53)
       assert sha(a/(part+'.npz'))==(r if part=='inner' else end)[part+'_sha']
       assert js(lock53)['timestamp']<r['start']<=r['locked']<=end['begin']
       if part=='inner':logs.append(dict(**tag,**r,**end))
     row,c,mat,b=score(y,p,th,tag)
     if m in models and t=='geography':
      for f,v in oldm.loc[(i,j,m,part)].items():
       if f in row and f not in tag:near(row[f],v)
     perf.append(row);cls+=c;cms+=mat;cal+=b
  print(i,j,flush=True)
 for f,z in [('fold_metrics',perf),('class_metrics',cls),('confusion_matrices',cms),('calibration',cal),('direct_balance',direct),('distance',bands),('relative_error',hist),('fit_audit',logs)]:save(data/(f+'.csv'),z)
if __name__=='__main__':evaluate()
