from run341 import *
from b34_audit import metrics,scorer,draws,reference,near
from scipy.special import softmax
def pair341(key,records):
    parts=[]
    for c in ['raw','full']:
        k=(*key,c);y,z=(readpred if k in wanted else get)(k,'test')
        parts.append((y,z))
    y,x=parts[0];labels2,z=parts[1]
    assert np.array_equal(y,labels2) and x.shape==z.shape
    seed=key[-1];raw=scorer(y,x);full=scorer(y,z)
    diffs=np.asarray([np.subtract(full(w),raw(w)) for w in draws(y,seed,2000)])
    rr=reference(y,x);ff=reference(y,z)
    rng=np.random.Generator(np.random.PCG64([seed,3]))
    groups=[np.where(y==i)[0] for i in range(x.shape[1])]
    other=[]
    for i in range(2000):
        w=np.zeros(len(y),np.int64)
        for g in groups:w[g]=np.bincount(rng.integers(len(g),size=len(g)),minlength=len(g))
        other.append(np.subtract(ff(w),rr(w)))
    near(other,diffs)
    out=[];cols=['macro_f1','auc_ovr_macro']
    for i,col in enumerate(cols):
        a,b=[records[(*key,c)][col] for c in ['raw','full']]
        low,high=np.quantile(diffs[:,i],[.025,.975])
        near([low,high],np.percentile(np.asarray(other)[:,i],[2.5,97.5]))
        near(b-a,np.subtract(full(np.ones(len(y))),raw(np.ones(len(y))))[i])
        out.append(dict(zip(K[:-1],key),metric=col,raw=a,full=b,delta=b-a,lower=low,upper=high,max_error=float(abs(diffs-other).max())))
    csv(D/'bootstrap'/('_'.join(map(str,key))+'.csv'),pd.DataFrame(diffs,columns=cols))
    return out
def concat_checked(old,new,path,cols):
    frame=pd.concat([old,new],ignore_index=True)
    assert not frame.duplicated(cols).any()
    csv(path,frame)
    out=load(path)
    for src in [old,new]:
        a=src.set_index(cols)
        b=out.set_index(cols).loc[a.index,a.columns]
        pd.testing.assert_frame_equal(a,b,check_exact=True,check_dtype=False)
    return out
def audit():
    lock=locked();assert historical()==lock['sources']
    assert [checked_embedding(tuple(m['key']))['sha256'] for m in lock['matrices']]==[m['sha256'] for m in lock['matrices']]
    seal=read(D/'models_locked.json');assert seal['lock']==sha(LOCK);check(seal['fits'])
    records={};pc=[];conv=[];baselines=[];provenance=[];passed=[]
    old=load(N/'metrics_144.csv');failed=load(N/'failed_probes.csv')
    ref=load(OLD/'baselines.csv')
    oldmap={tuple(row[i] for i in K):row for row in old.to_dict('records')}
    for k in keys():
        new=k in wanted;info=dict(zip(K,k))
        path=folder(k) if new else root(k)
        fit=read(path/('record.json' if new else 'fit.json'))
        assert tuple(fit[col] for col in K)==k
        if new:
            conv.append({n:v for n,v in fit.items() if n not in ['hashes','validation']}|{('validation_'+n):v for n,v in fit.get('validation',{}).items()})
            if not fit['passed']:
                assert not predpath(k,'test').exists()
                continue
            assert (path/'record.json').as_posix() in seal['fits'] and fit['runner_sha256']==seal['runner']==sha('run341.py')
            model=checkmodel(k)
            test=read(path/'test.json')
            assert lock['utc']<fit['utc']<=seal['utc']<=test['utc'] and test['seal']==sha(D/'models_locked.json')
            check(test['hashes'])
            y,z=readpred(k,'test')
            X=prepare_x(k,idx(k[3])[2])
            near(z,softmax(((X-model[0].mean_)/model[0].scale_)@model[-1].coef_.T+model[-1].intercept_,axis=1))
            del X;gc.collect()
            passed.append(k)
        else:
            check(fit['files']);check(read(path/'test.json')['files'])
            get(k,'validation')
            y,z=get(k,'test')
        vals,cm,rows=metrics(y,z,fit.get('threshold'))
        records[k]=dict(**info,**vals)
        if new:
            csv(D/'confusion_matrices'/(ident(*k)+'.csv'),pd.DataFrame(cm,columns=[f'pred_{i}' for i in range(len(cm))]).assign(true_code=range(len(cm))))
            pc.extend(dict(**info,**r,label=cfg['classes'][str(k[3])]['labels'][k[2]][r['code']]) for r in rows)
            for a in ref[(ref.target==k[2])&(ref.seed==k[3])].to_dict('records'):
                baselines.append(dict(**info,baseline=a['baseline'],metric='macro_f1',score=vals['macro_f1'],reference=a['macro_f1'],delta=vals['macro_f1']-a['macro_f1']))
        else:
            for col,val in vals.items():near(oldmap[k][col],val)
            assert np.array_equal(cm,load(N/'confusion_matrices'/(ident(*k)+'.csv')).values[:,:-1])
        mx=models[k[0]]['lr']['max_iter']
        provenance.append(dict(**info,source='Recovery B3.4.1 V2' if new else 'Original B3.4',original_max_iter=mx,max_iter=5000 if new else mx,n_iter=fit['n_iter'],original_failed=new,failed_record=(root(k)/'failure.json').as_posix() if new else '',model_hash=sha(path/('fitted.joblib' if new else 'pipeline.joblib')),fit_record=(path/('record.json' if new else 'fit.json')).as_posix(),test_file=(predpath if new else proba)(k,'test').as_posix(),validation_file=(predpath if new else proba)(k,'validation').as_posix()))
    assert len(records)==134+len(passed) and len(seal['fits'])==len(passed)
    csv(D/'recovery_convergence.csv',conv)
    csv(D/'recovered_metrics.csv',[records[k] for k in passed])
    csv(D/'per_class_metrics.csv',pc);csv(D/'baseline_comparison.csv',baselines)
    main=[];sec=[]
    for key in sorted(set(k[:-1] for k in wanted)):
        if all((*key,c) in records for c in ['raw','full']):
            a,b=pair341(key,records);main.append(a);sec.append(b)
            monitor('audit_bootstrap',pairs=len(main))
    csv(D/'recovery_paired_main.csv',main);csv(D/'recovery_paired_secondary.csv',sec)
    assert historical()==lock['sources']
    ok=len(passed)==10 and len(main)==len(sec)==9
    report=dict(utc=now(),status='passed' if ok else 'partial',protocol=sha(LOCK),original=134,attempted=10,valid=len(passed),scored=len(passed),validation_rows=16000*len(passed),test_rows=16000*len(passed),pairs=len(main),secondary=len(sec),bootstrap_max_error=max((a['max_error'] for a in main),default=None),old_pairs=63,old_secondary=39,original_metrics_recomputed_from_files=134,old_test_rescored=0,old_unchanged=True,matrices_verified=5,prior=216,ablation=12)
    if ok:
        C.mkdir(exist_ok=True)
        m=concat_checked(old,load(D/'recovered_metrics.csv'),C/'metrics_144.csv',K)
        assert len(m)==144 and tuples(m)==set(keys())
        csv(C/'protocol_versions.csv',provenance)
        cv=load(N/'convergence.csv');r=load(D/'recovery_convergence.csv')
        cv2=concat_checked(cv[cv.passed],r[K+['passed','n_iter','fit_seconds','peak_ram_mib']].rename(columns={'peak_ram_mib':'ram_mib'}),C/'convergence.csv',K)
        assert cv2.passed.all() and len(cv2)==144
        g=m.drop(columns='seed').groupby(K[:3]+['condition'])
        assert (g.size()==3).all()
        agg=g.agg(['mean','std']);agg.columns=['_'.join(col) for col in agg.columns];csv(C/'summary.csv',agg.reset_index())
        per=concat_checked(load(N/'per_class_metrics.csv'),load(D/'per_class_metrics.csv'),C/'per_class_metrics.csv',K+['code'])
        assert len(per)==768
        csv(C/'class_distributions.csv',per[K+['code','label','support','predicted','predicted_share']])
        concat_checked(load(N/'baseline_comparison.csv'),load(D/'baseline_comparison.csv'),C/'baseline_comparison.csv',K+['baseline'])
        for suffix,prior,dest,n in [('main','paired_main_72','paired_main_72',72),('secondary','paired_secondary','paired_secondary_48',48)]:
            allpairs=concat_checked(load(N/(prior+'.csv')),load(D/f'recovery_paired_{suffix}.csv'),C/(dest+'.csv'),K[:-1])
            assert len(allpairs)==n
            for row in allpairs.to_dict('records'):
                pairkey=tuple(row[col] for col in K[:-1])
                a,b=[records[(*pairkey,c)][row['metric']] for c in ['raw','full']]
                near([a,b,b-a],[row['raw'],row['full'],row['delta']])
                home=D if pairkey in {k[:-1] for k in wanted} else N
                draws_i=load(home/'bootstrap'/('_'.join(map(str,pairkey))+'.csv'))[row['metric']]
                assert len(draws_i)==2000
                near(np.quantile(draws_i,[.025,.975]),[row['lower'],row['upper']])
        for k in keys():
            path=Path('confusion_matrices')/(ident(*k)+'.csv')
            (C/path).parent.mkdir(exist_ok=True)
            shutil.copyfile((D if k in wanted else N)/path,C/path)
        put(C/'audit.json',dict(status='passed',utc=now(),valid=144,paired=72,secondary=48,validation_rows=2304000,test_rows=2304000,prior=216,official=360,ablation=12,source=H,lock=sha(LOCK),original_failures=10,recovered=10,old_metrics_and_intervals_exact=True,unique_keys=True))
    put(D/'recovery_audit.json',report)
    monitor('audited',**{k:v for k,v in report.items() if k!='utc'})
if __name__=='__main__':
    with mutex(D.resolve()/'cpu.lock'),threadpool_limits(limits=1):audit()
