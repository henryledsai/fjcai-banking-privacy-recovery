from c4_common import *
def validate_lock():
 legacy()
 assert sha(P4/'locked_protocol.json')==read(P4/'locked_protocol.sha256')
 ck=js(P4/'locked_protocol.json')
 assert sha(A4/'before.json')==ck['sources_sha256'] and ck['schemas']==cols and sha(doc4)==ck['protocol_sha256']
 for f,h in js(A4/'before.json').items():assert sha(f)==h,f
 return ck
def run():
 ck=validate_lock()
 assert len([r for r in ck['configurations'] if r['source']=='new'])==12
 for s in seeds:
  try:
   assert verify_release(s)['release_sha256']==rd(A4/'leakage_checks.csv').set_index('seed').loc[s,'release_sha256']
   d,tr,va,labs=inputs4(s)
   a=policy.release(d,s);it=d.index.get_indexer(tr);iv=d.index.get_indexer(va)
   assert min(it)>=0 and min(iv)>=0 and list(a)==cols['V2']
  except Exception as e:
   dump(A4/f'blocked_{s}.json',dict(seed=s,error=type(e).__name__,trace=traceback.format_exc()[-500:]));continue
  for cfg in ck['configurations']:
   if cfg['source']!='new' or cfg['seed']!=s:continue
   t=cfg['task'];l=cfg['model'];stem=f'{t}_{l}_{s}'
   prefix=A4/'local'/stem;record=prefix.with_suffix('.json')
   if record.exists():continue
   rec={k:cfg[k] for k in key4+['fingerprint']};rec.update(start_utc=now(),passed=False)
   try:
    y=labs[t].loc[va].to_numpy();train=labs[t].loc[tr].to_numpy()
    pipe=ev.make_model(a,l,s)
    assert pipe[-1].get_params()=={k:(s if k=='random_state' else v) for k,v in ck['parameters'][l].items() if k!='preprocessor'}
    with prefix.with_suffix('.started').open('x') as f:f.write(rec['start_utc'])
    start=time.perf_counter()
    with warnings.catch_warnings():
     warnings.simplefilter('error',ConvergenceWarning)
     pipe.fit(a.iloc[it],train)
    rec['fit_seconds']=time.perf_counter()-start
    n=int(np.asarray(pipe[-1].n_iter_).max());rec['n_iter']=n
    assert (n<1000 if l=='LR' else n==150) and list(pipe.classes_)==[0,1] and list(pipe.feature_names_in_)==cols['V2']
    pp=pipe.predict_proba(a.iloc[iv]);near(pp.sum(axis=1),1)
    assert np.isfinite(pp).all() and pp.min()>=0 and pp.max()<=1
    p=pp[:,1];th=ev.choose_threshold(y,p)
    mp=M4/(stem+'.joblib');vp=V4/(stem+'.csv.gz')
    joblib.dump(pipe,mp,compress=3)
    pd.DataFrame(dict(row_index=va,label=y,probability=p,threshold=th)).to_csv(vp,index=False)
    rec.update(model_sha256=sha(mp),validation_sha256=sha(vp),threshold=th,passed=True)
   except Exception as e:
    rec.update(error=type(e).__name__,trace=traceback.format_exc()[-500:])
   rec['end_utc']=now();dump(record,rec);print(stem,rec.get('n_iter'),rec['passed'],rec.get('trace',''),flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):run()
