from c53_eval import *
def replay():
 check53();d=dataset();log=[]
 for i,j in series53:
  if j==1:vs=views(d,i)
  tr,va,te=idx(i,j);labs,median=labels53(d,tr)
  for t,m in itertools.product(new,models):
   a=loc(i,j,t,m)
   while not (a/'done.json').exists():
    assert not js(home/'progress.json')['failed'];time.sleep(2)
   r=js(a/'locked.json')
   assert sha(a/'fit.joblib')==r['fit_sha'] and r['schema_hash']==digest(schema(t))
   p=joblib.load(a/'fit.joblib')
   assert int(np.max(p[-1].n_iter_))==r['iterations'] and (0<r['iterations']<1000 if m=='LR' else r['iterations']==150)
   x=vs[len(schema(t))]
   assert list(p.feature_names_in_)==schema(t)
   for role,sub,c in p[0].transformers_:
    if role=='numerical':
     near(sub[0].statistics_,x.loc[tr,c].median().to_numpy());assert sub[1].n_samples_seen_==24606
    else:
     for key,cats in zip(c,sub[1].categories_):assert set(cats)==set(x.loc[tr,key])
   for part,v in [('inner',va),('outer',te)]:
    z=np.load(a/(part+'.npz'))
    np.testing.assert_array_equal(v,z['row'])
    np.testing.assert_array_equal(z['y'],labs[t].loc[v])
    np.testing.assert_array_equal(z['p'],values(p,features(x,v),K53[t]))
    if K53[t]==2 and part=='inner':
     y=z['y'];prb=z['p'][:,1];o=np.argsort(-prb);end=np.r_[np.where(np.diff(prb[o]))[0],len(y)-1]
     tp=y[o].cumsum()[end]
     b=np.r_[.5*(1+tp/y.sum()-(end+1-tp)/(len(y)-y.sum())),sm.balanced_accuracy_score(y,prb>=.5)]
     assert min(np.r_[prb[o][end],.5][np.isclose(b,b.max())],key=lambda q:(abs(q-.5),q))==r['threshold']
    log.append(dict(repeat=i,fold=j,task=t,model=m,part=part,n=len(v),values=z['p'].size,exact=True))
  print(i,j,flush=True)
 save(audit/'replay.csv',log)
if __name__=='__main__':
 with threadpool_limits(limits=1):replay()
