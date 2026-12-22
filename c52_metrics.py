from c52_boot import *
from sklearn import metrics as sm
def table(k):return rd(out/(k+'.csv'))
def calc(y,p,t,rate):
 a=ev.measure(y,p,t)
 z=p>=t
 a.update(accuracy=(z==y).mean(),predicted_positive_rate=z.mean(),brier=brier_score_loss(y,p),log_loss=log_loss(y,p),bias=p.mean()-y.mean(),constant_brier=((y-rate)**2).mean(),constant_log_loss=log_loss(y,np.full(len(y),rate)))
 idx=np.minimum((10*p).astype(int),9);bins=[]
 for b in range(10):
  mask=idx==b
  bins.append(dict(bin_id=b,n=mask.sum(),mean_p=p[mask].mean() if mask.any() else np.nan,observed=y[mask].mean() if mask.any() else np.nan))
 a['ece']=sum(r['n']*abs(r['observed']-r['mean_p']) for r in bins if r['n'])/len(y)
 assert z.any()
 # second path via rank sums, grouped precision/recall and sklearn classification scores
 from scipy.stats import rankdata
 pos=y.sum();neg=len(y)-pos
 rank=(rankdata(p)[y==1].sum()-pos*(pos+1)/2)/(pos*neg)
 order=np.argsort(-p);end=np.r_[np.where(np.diff(p[order]))[0],len(p)-1]
 tp=y[order].cumsum()[end];prc=np.r_[1,tp/(end+1)];rec=np.r_[0,tp/pos]
 e=0
 for lo,hi in zip(np.arange(10)/10,np.arange(1,11)/10):
  u=(p>=lo)&((p<hi) if hi<1 else True)
  e+=abs((p[u]-y[u]).sum())/len(y)
 for k,v in dict(roc_auc=rank,ap=np.diff(rec)@prc[1:],pr_auc=np.trapezoid(prc,rec),precision=sm.precision_score(y,z),recall=sm.recall_score(y,z),accuracy=sm.accuracy_score(y,z),balanced_accuracy=sm.balanced_accuracy_score(y,z),f1=sm.f1_score(y,z),brier=np.mean((p-y)**2),log_loss=-np.mean(np.log(np.where(y,p,1-p))),ece=e,bias=np.mean(p-y),predicted_positive_rate=z.sum()/len(z),fp=sum(z&(y==0)),fn=sum(~z&(y==1)),tp=sum(z&(y==1)),tn=sum(~z&(y==0))).items():near(a[k],v)
 return a,bins
def transitions(y,a,b):
 mat=np.bincount(y*4+2*a+b,minlength=8).reshape(2,2,2)
 r={f'y{i}_{j}{k}':mat[i,j,k] for i,j,k in np.ndindex(mat.shape)}
 n=mat.sum(0);d=(a!=b)
 r.update(changed=d.sum(),up=n[0,1],down=n[1,0],correct_to_wrong=((a==y)&d).sum(),wrong_to_correct=((a!=y)&d).sum(),delta_fp=numpy_delta(a,b,y,0),delta_fn=numpy_delta(a,b,y,1))
 assert r['changed']==r['up']+r['down']==r['correct_to_wrong']+r['wrong_to_correct']
 assert r['delta_fp']+r['delta_fn']==r['correct_to_wrong']-r['wrong_to_correct']
 return r
def numpy_delta(a,b,y,c):return ((b!=y)&(y==c)).sum()-((a!=y)&(y==c)).sum()
def run52():
 verify()
 d,y=inputs52();cfg=js(lk)
 logs=[];perf=[];wide=[];cal=[];dec=[];pair=[];thresholds=[]
 for (i,j),(tr,va,te) in splits(d,y):
  for t,m in itertools.product(primary,models):
   k=dict(zip(keys,[i,j,t,m]));by={};pred={}
   for l in schemas:
    a=priv/name([i,j,t,m,l]);r=js(a/'threshold.json');done=js(a/'done.json')
    assert cfg['utc']<r['start']<=r['locked']<=done['begin'] and sha(lk)==r['lock'] and sha(a/'threshold.json')==done['threshold_sha']
    assert sha(a/'fitted.joblib')==r['model_sha'] and r['id']==a.name
    pipe=joblib.load(a/'fitted.joblib')
    assert list(pipe.feature_names_in_)==schemas[l] and pipe[0].named_transformers_['numerical'][-1].n_samples_seen_==24606
    n=int(np.asarray(pipe[-1].n_iter_).item())
    assert n==r['iterations'] and (0<n<1000 if m=='LR' else n==150)
    near(r['train_rate'],y[t].loc[tr].mean())
    logs.append(dict(**k,pipeline=l,passed=True,**r,**done))
    row=dict(**k,pipeline=l);cut=r['threshold']
    if l=='V1':base=cut
    for part,v in [('inner',va),('outer',te)]:
     f=a/(part+'.npz')
     assert sha(f)==(r if part=='inner' else done)[part+'_sha']
     z=np.load(f);p=z['p'];u=z['y']
     assert np.array_equal(z['row'],v) and np.array_equal(u,y[t].loc[v]) and p.shape==(8202,) and p.dtype==np.float64 and ((p>=0)&(p<=1)).all()
     if part=='inner':
      assert ev.choose_threshold(u,p)==cut
      s=np.argsort(-p);e=np.r_[np.where(np.diff(p[s]))[0],len(p)-1];tp=u[s].cumsum()[e]
      score=np.r_[.5*(1+tp/u.sum()-(e+1-tp)/(len(u)-u.sum())),sm.balanced_accuracy_score(u,p>=.5)]
      assert min(np.r_[p[s][e],.5][np.isclose(score,score.max())],key=lambda x:(abs(x-.5),x))==cut
     pred[l,part]=p
     for q,th in [('A',cut),('B',base)]:
      tags=dict(**k,part=part,pipeline=l,policy=q)
      a1,bins=calc(u,p,th,r['train_rate'])
      by[l,part,q]=a1;perf.append(dict(**tags,**a1))
      if q=='A':cal.extend(dict(**k,part=part,pipeline=l,**b) for b in bins)
      row.update({part+'_'+q+'_'+key:val for key,val in a1.items()})
    wide.append(row)
   r=dict(k)
   for part,v in [('inner',va),('outer',te)]:
    u=y[t].loc[v].to_numpy();p,b=pred['V1',part],pred['V2',part]
    for q,left,right in [('A',p>=base,b>=cut),('B',p>=base,b>=base),('threshold_only',b>=base,b>=cut)]:
     tag=dict(**k,part=part,policy=q)
     z=transitions(u,left,right)
     f,g=by['V2' if q=='threshold_only' else 'V1',part,'B'],by['V2',part,'B' if q=='B' else 'A']
     assert all(z['delta_'+s]==g[s]-f[s] for s in ('fp','fn'))
     dec.append(dict(**tag,**z))
     thresholds.append(dict(**tag,V1=base,V2=cut,applied_left=f['threshold'],applied_right=g['threshold'],mean_abs_dp=abs(p-b).mean() if q!='threshold_only' else 0,**{'delta_'+s:g[s]-f[s] for s in g}))
     if q!='threshold_only':
      for s in g:
       if q=='A' or s in metrics[3:8]+metrics[10:]:r[part+'_'+q+'_delta_'+s]=g[s]-f[s]
      if part=='outer' and q=='A':r.update(V1=f['roc_auc'],V2=g['roc_auc'],delta=g['roc_auc']-f['roc_auc'])
   pair.append(r)
 assert len(wide)==120 and len(pair)==60
 save(out/'metrics_120.csv',wide);save(out/'metrics_long.csv',perf);save(out/'paired_comparisons_60.csv',pair)
 save(out/'threshold_analysis.csv',thresholds);save(out/'decision_transitions.csv',dec);save(out/'calibration.csv',cal)
 save(out/'convergence.csv',logs)
 save(out/'computational_cost.csv',pd.DataFrame(logs)[keys+['pipeline','fit_seconds','cpu_seconds','available_MiB','peak_process_MiB','disk_free_MiB']])
if __name__=='__main__':run52()
