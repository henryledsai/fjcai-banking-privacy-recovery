"""Validation-only replay. No model fitting."""
from pilot_b32 import *
import itertools,subprocess

def main():
    cfg=read(R/'locked_protocol.json')
    run=read(R/'run.json')
    assert run['status']=='fit_done' and run['completed']==48
    assert run['locked_sha256']==read(R/'started.json')['lock_sha256']==sha(R/'locked_protocol.json')
    assert cfg['utc']<read(R/'started.json')['utc'] and integrity()==cfg['hashes']
    expected=set((t,br,m,c,s) for t,br in D for m,c,s in itertools.product(['LR','HGB'],['raw','full'],SEEDS))
    recs=[read(f) for f in (R/'records').glob('*.json')]
    assert len(recs)==len(expected) and {tuple(r[x] for x in K) for r in recs}==expected
    checks=load('leakage_checks.csv')
    assert len(checks)==24 and checks[['excluded','flip_equal','noise_positions']].all().all()
    rows=[];pc=[];conv=[];manifest=[];control=[];errors=[];metrics_error=[];nprob=0
    for seed in SEEDS:
        d,tr,va=inputs(seed)
        mapping,median,ys=labels(d,tr,va)
        assert cfg['classes'][str(seed)]==dict(labels=mapping,median_train=median)
        for t in T:control.extend(baselines(ys[t].loc[tr].values,ys[t].loc[va].values,seed,t))
        for r in recs:
            if seed!=r['seed']:continue
            key={k:r[k] for k in K}
            t,br,m,c,_=key.values()
            name='_'.join(map(str,key.values()))
            assert r['hash_prob']==sha(R/r['path']) and r['hash_model']==sha(R/r['pipeline'])
            z=load(r['path'])
            y=ys[t].loc[va].to_numpy(int)
            assert len(z)==16000 and z.row_index.is_unique
            np.testing.assert_array_equal(z.row_index,va)
            np.testing.assert_array_equal(z.label,y)
            k=len(mapping[t])
            assert list(z)==['row_index','label']+[f'p{i}' for i in range(k)]
            probs=z.iloc[:,2:].to_numpy()
            validate(y,probs)
            nprob+=probs.size
            cols=cfg['features'][t+'_'+br]
            X=design(d,tr,va,seed,c,t,cols)
            model=joblib.load(R/r['pipeline'])
            assert list(model.feature_names_in_)==cols and list(model.classes_)==list(range(k))
            assert model[0].named_transformers_['numerical'][-1].n_samples_seen_==len(tr)
            assert r['converged'] and int(np.max(model[-1].n_iter_))==r['n_iter']
            err=float(np.abs(model.predict_proba(X.loc[va])-probs).max())
            errors.append(err);assert err<1e-12
            th=ev.choose_threshold(y,probs[:,1]) if k==2 else None
            assert th==r['threshold']
            vals,cm,per=measure(y,probs,th)
            for col,v in vals.items():
                metrics_error.append(abs(float(v)-float(r['metrics'][col])))
            assert np.array_equal(cm,r['cm']) and cm.sum()==16000
            mat=load('confusion_matrices/'+name+'.csv')
            np.testing.assert_array_equal(mat.iloc[:,:k],cm)
            np.testing.assert_array_equal(mat.true_code,np.arange(k))
            pred=probs.argmax(1) if k>2 else (probs[:,1]>=th).astype(int)
            for i,item in enumerate(per):
                for col,v in item.items():assert abs(r['per_class'][i][col]-v)<1e-12
                pc.append(dict(**key,label=mapping[t][i],**item))
            if k>2:
                assert abs(sm.f1_score(y,pred,labels=range(k),average='macro',zero_division=0)-vals['macro_f1'])<1e-12
                assert abs(np.mean([sm.roc_auc_score(y==i,probs[:,i]) for i in range(k)])-vals['auc_ovr_macro'])<1e-12
            else:
                assert abs(sm.f1_score(y,pred,zero_division=0)-vals['f1'])<1e-12
                assert abs(np.mean((probs[:,1]-y)**2)-vals['brier'])<1e-12
            rows.append(dict(**key,**vals))
            conv.append({x:r[x] for x in K+['solver','n_iter','converged','fit_seconds','max_sum_error']})
            manifest.append({x:r[x] for x in K+['path','pipeline','hash_prob','hash_model','threshold']})
    assert max(metrics_error)<1e-12
    ref=load('baseline_comparison.csv')
    pd.testing.assert_frame_equal(ref,pd.DataFrame(control),check_dtype=False,rtol=0,atol=1e-12)
    df=pd.DataFrame(rows).sort_values(K)
    main=df[df.branch=='primary'];abl=df[df.branch=='ablation']
    assert len(main)==36 and len(abl)==12
    by=K[:-1]
    sums=df.groupby(by)[list(df.columns[len(K):])].agg(['mean','std'])
    sums.columns=['_'.join(x) for x in sums.columns]
    keys=['model','condition','seed']
    diffs=['roc_auc','balanced_accuracy','f1','brier','log_loss','probability_std']
    ab=main[main.target=='balance'].set_index(keys)[diffs].join(abl.set_index(keys)[diffs],lsuffix='_with',rsuffix='_without')
    for col in diffs:ab[col+'_delta']=ab[col+'_with']-ab[col+'_without']
    assert len(ab)==12 and not ab.isna().any().any()
    df['primary_score']=df.macro_f1.fillna(df.roc_auc)
    rawfull=df.pivot(index=['target','branch','model','seed'],columns='condition',values='primary_score')
    rawfull['full_minus_raw']=rawfull.full-rawfull.raw
    assert len(rawfull)==24 and not rawfull.isna().any().any()
    subprocess.run([sys.executable,'-B','-m','unittest','test_pilot_b32'],check=True)
    for file,frame in [('metrics_36',main),('ablation_12',abl.dropna(axis=1,how='all')),('summary',sums.reset_index()),
      ('per_class_metrics',pc),('convergence',conv),('validation_manifest',manifest),('monthly_ir_paired',ab.reset_index()),
      ('raw_full_paired',rawfull.reset_index()),('balance_thresholds',df.loc[df.target=='balance',K+['threshold']])]:
        csv(file+'.csv',frame)
    assert integrity()==cfg['hashes']
    dump('audit.json',dict(utc=now(),status='passed',main=36,ablation=12,paired_raw_full=24,paired_ablation=12,
      validation_rows=len(df)*16000,scalar_probabilities=nprob,locks_verified=True,protocol_sha256=sha(DOC),
      checks=24,all_converged=True,probability_max_error=max(errors),metric_max_error=max(metrics_error),
      row_order=True,no_train_validation_overlap=True,thresholds_recomputed=24,per_class_rows=len(pc),
      missing_classes=0,test_used=False,prior_results_hashes_unchanged=180,unit_tests_passed=9,
      hashes={str(f):sha(f) for f in [*R.glob('*.csv'),R/'run.json',R/'locked_protocol.json',Path(__file__),Path('test_pilot_b32.py'),Path('paired_b32.py')]}))
    print('Verified',len(main),len(abl),nprob,max(errors),max(metrics_error))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()


