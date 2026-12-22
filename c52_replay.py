"""Audit only. No fit or changes to checkpoints."""
from c52_metrics import *
def replay():
 verify()
 d,y=inputs52();log=[];seen=set()
 assert len(list(priv.glob('*/start.json')))==120 and not list(priv.glob('*/failure.json'))
 for (i,j),(tr,va,te) in splits(d,y):
  ids=np.load(priv/f'split_{i}_{j}.npz')
  for v,f in zip([tr,va,te],['train','inner','outer']):np.testing.assert_array_equal(v,ids[f])
  for part,v in [('inner',va),('outer',te)]:
   x=release(d,tr,v,41+i)
   for t,m,l in itertools.product(primary,models,schemas):
    a=priv/name([i,j,t,m,l]);r=js(a/'threshold.json');p=joblib.load(a/'fitted.joblib')
    assert sha(a/'fitted.joblib')==r['model_sha']
    assert r['model_sha'] not in seen or part=='outer'
    seen.add(r['model_sha'])
    for _,sub,c in p[0].transformers_:
     imp=sub[0]
     if _=='numerical':near(imp.statistics_,x[l].loc[tr,c].median().to_numpy())
     else:
      for col,cats in zip(c,sub[1].categories_):assert set(cats)==set(x[l].loc[tr,col])
    z=np.load(a/(part+'.npz'))
    np.testing.assert_array_equal(p.predict_proba(features(x[l],v))[:,1],z['p'])
    log.append(dict(repeat=i,fold=j,part=part,task=t,model=m,pipeline=l,rows=len(v),exact=True))
  print(i,j,flush=True)
 assert len(seen)==120
 save(au/'replay.csv',log)
if __name__=='__main__':
 with threadpool_limits(limits=1):replay()
