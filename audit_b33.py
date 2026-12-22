from results_b33 import *
from scipy.stats import rankdata
def reference(y,z):
    k=z.shape[1];parts=[]
    for code in ([1] if k==2 else range(k)):
        a=np.flatnonzero(y==code);b=np.flatnonzero(y!=code)
        b=b[z[b,code].argsort()]
        lo,hi=[np.searchsorted(z[b,code],z[a,code],side=side) for side in ['left','right']]
        parts.append((a,b,lo,hi))
    pred=z.argmax(1);support=np.bincount(y);hit=np.flatnonzero(pred==y)
    def stat(w):
        total=0.
        for a,b,lo,hi in parts:
            acc=np.empty(len(b)+1,dtype=np.int64);acc[0]=0
            np.cumsum(w[b],out=acc[1:])
            total+=np.dot(w[a],acc[lo]+acc[hi])/(2*len(a)*len(b))
        if k==2:return [total]
        tp=np.bincount(y[hit],w[hit],minlength=k)
        return [(2*tp/(support+np.bincount(pred,w,minlength=k))).mean(),total/k]
    return stat
def near(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
def audit(cfg):
    start=time.time()
    df=pd.concat([table(f+'.csv') for f in ['metrics_36','ablation_12']])
    assert len(df)==48 and not df.duplicated(K).any()
    pc=table('per_class_metrics.csv')
    assert len(pc)==216 and not pc.duplicated(K+['code']).any()
    ids=pd.read_csv(S);data=pd.read_csv(p.DATASET)
    pairs=pd.concat([table(f'paired_{g}_{n}.csv') for g,n in B['families'].items()])
    assert len(pairs)==36 and not pairs.duplicated(['left','right']).any()
    count=0;total=0;error=0.;errsum=0.;scores={};refs={};overlaps={}
    for s in SEEDS:
        idx=set(ids.loc[(ids.seed==s)&(ids.partition=='test'),'row_index'])
        for j in SEEDS:
            if s<j:overlaps[f'{s}-{j}']=len(idx&set(ids.loc[(ids.seed==j)&(ids.partition=='test'),'row_index']))
    for j,(seed,t,names,frames) in enumerate(blocks(cfg)):
        test=ids.loc[(ids.seed==seed)&(ids.partition=='test'),'row_index'].values
        rows=data.iloc[test];rules=cfg['classes'][str(seed)]
        y=(rows.balance>=rules['median_train']).astype(int).values if t=='balance' else rows.married.values if t=='married' else pd.Categorical(rows.occupation,categories=rules['labels'][t]).codes.astype(int)
        k=len(rules['labels'][t]);assert set(y)==set(range(k))
        fns=[]
        for n,f in zip(names,frames):
            r=cfg['records'][n];key=tuple(r[l] for l in K)
            a=df.set_index(K).loc[key].dropna()
            assert np.array_equal(test,f.row_index) and np.array_equal(y,f.label)
            z=f.iloc[:,2:].values;count+=len(z);total+=z.size
            errsum=max(errsum,float(abs(z.sum(1)-1).max()))
            pred=(z[:,1]>=r['threshold']).astype(int) if k==2 else np.argmax(z,axis=1)
            cm=np.bincount(y*k+pred,minlength=k*k).reshape(k,k)
            assert np.array_equal(cm,table('confusion_matrices/'+n+'.csv').set_index('true_code').values)
            p1=cm.diagonal()/cm.sum(0).clip(1);rec=cm.diagonal()/cm.sum(1);f1=2*cm.diagonal()/(cm.sum(0)+cm.sum(1))
            auc=[]
            sub=pc.set_index(K).sort_index().loc[key].sort_values('code')
            for i in range(k):
                b=y==i;u=b.sum();auc.append((rankdata(z[:,i])[b].sum()-u*(u+1)/2)/(u*(len(y)-u)))
                near(sub.iloc[i][['support','predicted','precision','recall','f1','auc_ovr','predicted_share']].values.astype(float),[u,cm[:,i].sum(),p1[i],rec[i],f1[i],auc[i],cm[:,i].sum()/len(y)])
                assert sub.iloc[i].label==rules['labels'][t][i]
            ref=dict(accuracy=np.mean(y==pred),balanced_accuracy=rec.mean(),log_loss=-np.log(z[np.arange(len(y)),y].clip(np.finfo(float).eps,1-np.finfo(float).eps)).mean())
            if k==2:
                x=z[:,1];idx=np.argsort(-x);end=np.r_[x[idx][1:]!=x[idx][:-1],True]
                tp=y[idx].cumsum()[end];pr=tp/np.arange(1,len(y)+1)[end];rr=np.r_[0,tp/y.sum()]
                ref.update(threshold=r['threshold'],precision=p1[1],recall=rec[1],f1=f1[1],roc_auc=auc[1],ap=np.dot(np.diff(rr),pr),pr_auc=np.trapezoid(np.r_[1.,pr],rr),prevalence=y.mean(),brier=np.mean((y-x)**2),probability_std=np.std(x),predicted_positive_rate=pred.mean())
                ref.update(dict(zip(['tn','fp','fn','tp'],cm.ravel())))
                for q in [0,5,25,50,75,95,100]:ref[f'p1_q{q}']=np.quantile(x,q/100)
            else:ref.update(macro_precision=p1.mean(),macro_recall=rec.mean(),macro_f1=f1.mean(),weighted_f1=np.mean(f1[y]),auc_ovr_macro=np.mean(auc))
            assert set(a.index)==set(ref)
            near(a[list(ref)].values,list(ref.values()))
            scores[n]=ref;fns.append(reference(y,z))
        rng=np.random.Generator(np.random.PCG64([seed,3]))
        groups=[np.where(y==i)[0] for i in range(k)]
        draws2=[]
        for _ in range(2000):
            w=np.zeros(len(y),dtype=np.int64)
            for g in groups:
                w[g]=np.bincount(rng.integers(len(g),size=len(g)),minlength=len(g))
            draws2.append([fn(w) for fn in fns])
        samples=np.asarray(draws2)
        stored=table(f'bootstrap/{t}_{seed}.csv').values
        err=float(abs(stored-samples.reshape(2000,-1)).max());error=max(error,err)
        assert err<=1e-12
        for i,n in enumerate(names):refs[n]=samples[:,i,:]
        progress('audit',j+1,9,start)
    assert count==768000 and total==3456000
    for a in pairs.itertuples():
        l,h=a.left,a.right
        L,H=[cfg['records'][n] for n in (l,h)]
        for r in [L,H]:assert (r['seed'],r['model'],r['target'])==(a.seed,a.model,a.target)
        if a.family=='monthly_ir':assert L['condition']==H['condition']==a.condition and (L['branch'],H['branch'])==('primary','ablation')
        else:assert (L['condition'],H['condition'])==('full','raw') and L['branch']==H['branch']==('primary' if a.family=='main' else 'ablation')
        d=refs[l]-refs[h]
        for i,key in enumerate([a.metric]+(['auc_ovr_macro'] if a.target!='balance' else [])):
            prefix='ovr_' if i else ''
            near(getattr(a,prefix+'delta'),scores[l][key]-scores[h][key])
            for nr,suffix in [(2000,''),(200,'200')]:
                near([getattr(a,prefix+v+suffix) for v in ['lower','upper']],np.percentile(d[:nr,i],[2.5,97.5]))
        if a.target=='balance':
            for v in ['brier','log_loss','f1','balanced_accuracy']:near(getattr(a,'delta_'+v),scores[l][v]-scores[h][v])
    assert verify()==cfg and read(O/'predictions.json')=={n:sha(O/probfile(n)) for n in scores}
    save('audit.json',dict(status='passed',utc=now(),seconds=time.time()-start,models=48,validation_max_error=max(read(O/'reuse.json')['errors'].values()),old_metrics=180,old_ci=90,hashes_before_after=True,main=36,ablation=12,rows=count,probabilities=total,sum_max_error=errsum,thresholds=24,per_class=len(pc),pairs=B['families'],secondary=12,bootstrap_max_error=error,overlap=overlaps,tolerance=1e-12,code=sha(__file__)))
if __name__=='__main__':
    with guard(),threadpool_limits(limits=1):audit(verify())
