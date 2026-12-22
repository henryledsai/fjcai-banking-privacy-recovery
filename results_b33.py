from bootstrap_b33 import *
def pairdefs():
    for seed in SEEDS:
        for model in ['LR','HGB']:
            for t,b in D:
                yield ('main' if b=='primary' else 'ablation_raw_full'),t,seed,model,'full-raw',*[f'{t}_{b}_{model}_{c}_{seed}' for c in ['full','raw']]
            for c in ['raw','full']:
                yield 'monthly_ir','balance',seed,model,c,*[f'balance_{b}_{model}_{c}_{seed}' for b in ['primary','ablation']]
def summary(df,keys):
    a=df.drop(columns='seed').groupby(keys).agg(['mean','std'])
    a.columns=['_'.join(z) for z in a.columns]
    return a.reset_index()
def results(cfg):
    baseline=[];metrics=[];pcs=[];comparisons=[];pilot=[]
    for seed in SEEDS:
        d,tr,te,ys=testdata(seed,cfg)
        for t in T:baseline.extend(baselines(ys[t].loc[tr].values,ys[t].loc[te].values,seed,t))
    save('baselines.csv',pd.DataFrame(baseline))
    old=pd.concat([load(n+'.csv') for n in ['metrics_36','ablation_12']]).set_index(K)
    for name,r in cfg['records'].items():
        key={k:r[k] for k in K};t=r['target'];seed=r['seed']
        f=loadprob(name,cfg);z=f.iloc[:,2:].values;y=f.label.values
        m,cm,pc=measure(y,z,r['threshold'])
        if t=='balance':
            m['predicted_positive_rate']=cm[:,1].sum()/len(y)
            m.update({f'p1_q{i}':v for i,v in zip([0,5,25,50,75,95,100],np.percentile(z[:,1],[0,5,25,50,75,95,100]))})
        for row in pc:
            i=row['code']
            pcs.append(dict(**key,**row,label=cfg['classes'][str(seed)]['labels'][t][i],predicted_share=row['predicted']/len(y),auc_ovr=sm.roc_auc_score(y==i,z[:,i])))
        save('confusion_matrices/'+name+'.csv',pd.DataFrame(cm,columns=[f'pred_{i}' for i in range(len(cm))]).assign(true_code=range(len(cm))))
        metrics.append(dict(**key,**m))
        metric=cfg['primary'][t]
        for a in baseline:
            if a['target']==t and a['seed']==seed:
                comparisons.append(dict(**key,baseline=a['baseline'],metric=metric,score=m[metric],reference=a[metric],delta=m[metric]-a[metric]))
        val=old.loc[tuple(key.values()),metric]
        pilot.append(dict(**key,metric=metric,validation=val,test=m[metric],delta=m[metric]-val))
    df=pd.DataFrame(metrics)
    assert len(df)==48 and not df.duplicated(K).any()
    for b,n in [('primary','metrics_36'),('ablation','ablation_12')]:
        save(n+'.csv',df[df.branch==b].dropna(axis=1,how='all'))
    save('summary.csv',summary(df,K[:-1]))
    save('per_class_metrics.csv',pd.DataFrame(pcs))
    save('unpredicted.csv',pd.DataFrame(pcs).query('predicted==0'))
    save('baseline_comparison.csv',pd.DataFrame(comparisons))
    save('validation_test.csv',pd.DataFrame(pilot))
    scores=dict(zip(cfg['records'],metrics));pairs=[]
    for family,t,s,m,c,left,right in pairdefs():
        x=table(f'bootstrap/{t}_{s}.csv')
        a=dict(family=family,target=t,seed=s,model=m,condition=c,left=left,right=right,metric=cfg['primary'][t])
        for metric,suffix,prefix in ([('roc_auc','auc','')] if t=='balance' else [('macro_f1','f1',''),('auc_ovr_macro','ovr','ovr_')]):
            diff=x[left+'_'+suffix]-x[right+'_'+suffix]
            low,high=np.quantile(diff,[.025,.975])
            l,h=np.quantile(diff.iloc[:200],[.025,.975])
            a.update({prefix+k:v for k,v in dict(delta=scores[left][metric]-scores[right][metric],lower=low,upper=high,lower200=l,upper200=h).items()})
        if t=='balance':
            for k in ['brier','log_loss','balanced_accuracy','f1']:a['delta_'+k]=scores[left][k]-scores[right][k]
        pairs.append(a)
    for g,n in B['families'].items():
        part=pd.DataFrame(pairs).query('family==@g').dropna(axis=1,how='all')
        assert len(part)==n
        save(f'paired_{g}_{n}.csv',part)
    save('paired_summary.csv',summary(pd.DataFrame(pairs).drop(columns=['left','right']).filter(regex='^(family|target|model|seed|condition|metric|delta.*|ovr_delta)$'),['family','target','model','condition','metric']))
if __name__=='__main__':
    with guard(),threadpool_limits(limits=1):results(verify())
