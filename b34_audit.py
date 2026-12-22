from b34_probe import *
from bootstrap_b33 import scorer,draws
from audit_b33 import reference,near,rankdata
from sklearn import metrics as sm
def metrics(y,z,th):
    m,cm,pc=pilot.measure(y,z,th)
    k=z.shape[1];pred=z.argmax(1) if k>2 else (z[:,1]>=th).astype(int)
    assert len(y)==16000 and np.array_equal(cm,np.bincount(k*y+pred,minlength=k*k).reshape(k,k))
    pr=cm.diagonal()/cm.sum(0).clip(1);rc=cm.diagonal()/cm.sum(1);f1=2*cm.diagonal()/(cm.sum(0)+cm.sum(1))
    auc=[]
    for i,row in enumerate(pc):
        positive=y==i;count=int(positive.sum())
        auc.append((rankdata(z[:,i])[positive].sum()-count*(count+1)/2)/(count*(len(y)-count)))
        row.update(auc_ovr=sm.roc_auc_score(positive,z[:,i]),variance=z[:,i].var(),predicted_share=row['predicted']/len(y))
        near([row['precision'],row['recall'],row['f1'],row['auc_ovr'],row['support'],row['predicted']],[pr[i],rc[i],f1[i],auc[i],count,(pred==i).sum()])
    ref=dict(accuracy=np.mean(pred==y),balanced_accuracy=rc.mean(),log_loss=-np.log(z[np.arange(len(y)),y].clip(np.finfo(float).eps,1-np.finfo(float).eps)).mean())
    if k>2:ref.update(macro_precision=pr.mean(),macro_recall=rc.mean(),macro_f1=f1.mean(),weighted_f1=np.mean(f1[y]),auc_ovr_macro=np.mean(auc))
    else:
        x=z[:,1];order=np.argsort(-x);v=x[order];end=np.r_[v[:-1]!=v[1:],True]
        tp=y[order].cumsum()[end];r=np.r_[0,tp/y.sum()];p=tp/np.arange(1,len(y)+1)[end]
        ref.update(precision=pr[1],recall=rc[1],f1=f1[1],roc_auc=auc[1],brier=np.mean((x-y)**2),ap=p@np.diff(r),pr_auc=np.trapezoid(np.r_[1.,p],r),probability_std=x.std(),prevalence=y.mean(),threshold=th)
        ref.update(dict(zip(['tn','fp','fn','tp'],cm.ravel())))
        m.update(predicted_positive_rate=pred.mean(),**{f'p1_q{q}':np.percentile(x,q) for q in [0,5,25,50,75,95,100]})
    for col,v in ref.items():near(m[col],v)
    m.update(collapse=int(len(set(pred))==1),missing_predictions=int((cm.sum(0)==0).sum()),max_probability_variance=float(z.var(0).max()))
    return m,cm,pc
def pair(k,records):
    s=k[-1];t=k[2]
    a,r=get((*k,'raw'),'test');v,h=get((*k,'full'),'test')
    assert np.array_equal(a,v)
    funcs=[scorer(a,z) for z in [r,h]]
    d=np.array([np.subtract(funcs[1](w),funcs[0](w)) for w in draws(a,s,2000)])
    rng=np.random.Generator(np.random.PCG64([s,3]))
    groups=[np.where(a==i)[0] for i in range(r.shape[1])]
    refs=[reference(a,z) for z in [r,h]]
    other=[]
    for _ in range(2000):
        w=np.zeros(len(a),dtype=np.int64)
        for g in groups:w[g]=np.bincount(rng.integers(len(g),size=len(g)),minlength=len(g))
        other.append(np.subtract(refs[1](w),refs[0](w)))
    near(d,other)
    names=['roc_auc'] if t=='balance' else ['macro_f1','auc_ovr_macro']
    out=[]
    for i,col in enumerate(names):
        lo,hi=np.quantile(d[:,i],[.025,.975])
        near([lo,hi],np.percentile(np.asarray(other)[:,i],[2.5,97.5]))
        raw,full=[records[(*k,c)][col] for c in ['raw','full']]
        near(np.subtract(funcs[1](np.ones(len(a))),funcs[0](np.ones(len(a))))[i],full-raw)
        out.append(dict(zip(K[:-1],k),metric=col,raw=raw,full=full,delta=full-raw,lower=lo,upper=hi,max_error=float(abs(d-np.asarray(other)).max())))
    csv(N/'bootstrap'/('_'.join(map(str,k))+'.csv'),pd.DataFrame(d,columns=names))
    return out
def run():
    lock=verify();assert sourcecheck()==lock['sources']
    check(lock['inputs']);check(lock['smoke'])
    seal=read(N/'models_locked.json');check(seal['fits']);check(seal['failures'])
    assert seal['lock']==sha(L)
    assert np.array_equal(np.load(N/'row_index.npy'),np.arange(80000))
    costs=[];ser=[];embs=[];records={};per=[];base=[];conv=[]
    old=load(OLD/'baselines.csv')
    data=pd.read_csv(pilot.p.DATASET)
    for t,s in itertools.product(Y,seeds):
        y=labels(t,s,data);tr,va,te=idx(s)
        assert np.array_equal(y,np.load(N/f'y_{t}_{s}.npy'))
        for row in pilot.baselines(y[tr],y[te],s,t):
            a=old[(old.target==t)&(old.seed==s)&(old.baseline==row['baseline'])].iloc[0]
            for col,val in row.items():
                if col not in ['target','baseline']:near(val,a[col])
    for f in A:
        check(models[f]['files'])
        for t in Y:
            if not cert(f,t).exists():continue
            update('audit_matrix',family=f,target=t)
            item=read(cert(f,t));check(item['files'])
            assert item['before']==item['after']==models[f]['backbone']
            for name in T:
                d=cert(f,t).parent/name
                check(read(d/'complete.json')['files'])
                diag=read(d/'serialization.json');ser.append(diag)
                assert diag['source']==sha(inputpath(t,name)) and diag['max']<=256
                chunks=[read(d/f'{i}.json') for i in range(0,80000,4000)]
                assert all(u['repeat']<1e-5 and u['ids']==diag['id_sha256'] for u in chunks)
                cost=dict(family=f,target=t,representation=name,serialization_s=diag['seconds'],forward_s=sum(u['seconds'] for u in chunks),peak_ram_mib=max(u['peak_ram'] for u in chunks),reserved_mib=max(u['reserved'] for u in chunks),allocated_mib=max(u['allocated'] for u in chunks),min_batch=min(u['batch'] for u in chunks),fit_s=0.)
                for p in P:
                    x=matrix(f,t,name,p)
                    checksum=hashlib.sha256(memoryview(x)).hexdigest()
                    embs.append(dict(family=f,target=t,representation=name,pooling=p,sha256=checksum,rows=80000,width=768,dtype='float32',row_hash=sha(N/'row_index.npy'),std=x.std(dtype=float),repeat=max(u['repeat'] for u in chunks)))
                    for k in keys():
                        if k[:3]!=(f,p,t) or tag(k[-1],k[-2])!=name:continue
                        info=dict(zip(K,k));path=root(k)
                        if not (path/'test.json').exists():
                            conv.append(dict(**info,passed=False));continue
                        assert (path/'fit.json').as_posix() in seal['fits']
                        fit=read(path/'fit.json');test=read(path/'test.json')
                        check(test['files']);assert test['seal']==sha(N/'models_locked.json') and fit['utc']<=seal['utc']<=test['utc']
                        model=checkfit(k,x)
                        y,z=get(k,'test');te=idx(k[3])[2]
                        # Verify stored probabilities by an independent forward through the fitted linear map.
                        from scipy.special import expit,softmax
                        logits=((x[te].astype(float)-model[0].mean_)/model[0].scale_)@model[-1].coef_.T+model[-1].intercept_
                        pred=softmax(logits,axis=1) if t!='balance' else np.column_stack([1-expit(logits[:,0]),expit(logits[:,0])])
                        near(z,pred)
                        vals,cm,rows=metrics(y,z,fit['threshold'])
                        assert k not in records
                        records[k]=dict(**info,**vals)
                        csv(N/'confusion_matrices'/(ident(*k)+'.csv'),pd.DataFrame(cm,columns=[f'pred_{i}' for i in range(len(cm))]).assign(true_code=range(len(cm))))
                        per.extend(dict(**info,**row,label=cfg['classes'][str(k[3])]['labels'][t][row['code']]) for row in rows)
                        cost['fit_s']+=fit['fit_seconds']
                        conv.append(dict(**info,passed=True,n_iter=fit['n_iter'],fit_seconds=fit['fit_seconds'],threshold=fit['threshold'],ram_mib=fit['ram_mib']))
                        for a in old[(old.target==t)&(old.seed==k[3])].to_dict('records'):
                            col=cfg['primary'][t]
                            base.append(dict(**info,baseline=a['baseline'],metric=col,score=vals[col],reference=a[col],delta=vals[col]-a[col]))
                    del x
                costs.append(cost)
    assert records
    for file,rows in [('convergence',conv),('computational_cost',costs),('embedding_manifest',embs),('serialization_diagnostics',ser),('per_class_metrics',per),('baseline_comparison',base)]:csv(N/(file+'.csv'),rows)
    csv(N/'class_distributions.csv',pd.DataFrame(per)[K+['code','label','support','predicted','predicted_share']])
    m=pd.DataFrame(records.values())
    csv(N/'metrics_144.csv',m)
    agg=m.drop(columns='seed').groupby(K[:3]+['condition']).agg(['mean','std'])
    agg.columns=['_'.join(u) for u in agg.columns]
    csv(N/'summary.csv',agg.reset_index())
    main=[];secondary=[]
    for k in [r[:-1] for r in keys() if r[-1]=='raw']:
        if not all((*k,c) in records for c in ['raw','full']):continue
        res=pair(k,records);main.append(res[0]);secondary.extend(res[1:])
        update('bootstrap_audit',pairs=len(main))
    csv(N/'paired_main_72.csv',main);csv(N/'paired_secondary.csv',secondary)
    assert len(set(tuple(r[i] for i in K[:-1]) for r in main))==len(main)
    ok=set(records)==set(keys()) and len(main)==72 and len(secondary)==48 and len(embs)==96 and len(ser)==48
    for file,cols in [('metrics_144',K),('paired_main_72',K[:-1]),('paired_secondary',K[:-1])]:
        df=load(N/(file+'.csv'))
        assert not df.duplicated(cols).any()
        if file=='metrics_144':
            for r in df.to_dict('records'):
                for col,val in records[tuple(r[a] for a in K)].items():
                    if col not in K:near(val,r[col])
    assert sourcecheck()==lock['sources']
    put(N/'audit.json',dict(utc=now(),status='passed' if ok else 'partial',valid=len(records),paired=len(main),secondary=len(secondary),matrices=len(embs),forward=len(ser),validation_rows=len(records)*16000,test_rows=len(records)*16000,thresholds=sum(k[2]=='balance' for k in records),prior=216,ablation=12,bootstrap_max_error=max(v['max_error'] for v in main),missing=[k for k in keys() if k not in records],lock=sha(L),hashes=hashes([*[f for f in N.glob('*.csv') if f.name not in ['steps.csv','gpu_monitoring.csv']],*N.glob('bootstrap/*.csv'),*N.glob('confusion_matrices/*.csv')]) | {}))
if __name__=='__main__':
    with mutex(N.resolve()/'worker.lock'),threadpool_limits(limits=1):run()
