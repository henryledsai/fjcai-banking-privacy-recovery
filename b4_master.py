from b4_sources import *
targets=['Geographic','Gender','Age Group','Encoded Marital Status','Occupation','Balance Group']
labels=['geography','gender_female','age_ge50','married','occupation','balance']
families=['Logistic Regression','HistGradientBoosting','PhoBERT','ViDeBERTa','XLM-R','mDeBERTa-v3']
short=['LR','HGB','Pho First','Pho Mean','Vi First','Vi Mean','XLM-R First','XLM-R Mean','mDeBERTa First','mDeBERTa Mean']
fcodes=['LR','HGB','phobert','videberta','xlmr','mdeberta']
methods=families[:2]+[f+' '+p for f in families[2:] for p in ['First','Mean']]
seeds=[42,43,44];conditions=['Raw','Full']
paths=[G,B,F,H,W];phases=['Geographic','B2','B3','B3.3','B3.4']
mf=['comparison_60','metrics_24','metrics_96','metrics_36','metrics_144']
pf=['paired_intervals_30','paired_intervals_12','paired_intervals_48','paired_main_18','paired_main_72']
protocols=['TRANSFORMER_COMPARISON_PROTOCOL.md','MULTI_ATTRIBUTE_B2_PROTOCOL.md','MULTI_ATTRIBUTE_B3_PROTOCOL.md','EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md','EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md']
K=['target','method','condition','seed'];kp=['target','method','seed']
fields=['family','pooling','method_type','primary_metric','bootstrap_repetitions']
def metric(t):return 'macro_f1' if t in targets[3:5] else 'roc_auc'
def sign(lo,hi):return 'negative' if hi<0 else 'positive' if lo>0 else 'includes_zero'
def who(i,r):
    t=targets[0] if not i else targets[labels.index(r.target)]
    if i in [2,4]:f,p=r.family,r.pooling.title()
    elif r.model in fcodes[:2]:f,p=r.model,None
    else:
        n,p=r.model.split('-');f=fcodes[['Pho','Vi','XLMR','mDeBERTa'].index(n)+2]
    fam=families[fcodes.index(f)]
    return t,f,p,fam,fam+' '+p if p else fam
def readmap(path,cols):return rd(path).set_index(cols)
def build():
    b2=readmap(B/'validation_thresholds.csv',['target','model','condition','seed'])
    fk=['family','pooling','target','seed','condition']
    b3=readmap(F/'validation_thresholds.csv',fk)
    b33=readmap(R/'extended_attribute_b3_2/convergence.csv',['target','branch','model','condition','seed'])
    v=readmap(W/'protocol_versions.csv',fk);cv=readmap(W/'convergence.csv',fk)
    g=readmap(Z/'metrics.csv',['task','model','seed','condition'])
    defs=['origin_province = TP.HCM vs other','gender = female vs male','age >= 50','Nominal codes 0,1,2,3','10 original NFC categories','balance >= raw train median']
    schemas=[js(R/'phobert_official_seed42/run.json')['feature_order']]+[js(F/'locked.json')['fields']]*2+[js(U/'locked_protocol.json')['features'][t] for t in labels[3:]]
    save(M/'schemas.csv',[dict(target=t,position=j,field=f) for t,cols in zip(targets,schemas) for j,f in enumerate(cols,1)])
    rows=[];pairs=[]
    for i,d in enumerate(paths):
        source=d/(mf[i]+'.csv');ci=d/(pf[i]+'.csv')
        for line,r in enumerate(rd(source).itertuples(),2):
            t,f,p,fam,m=who(i,r);s=r.seed;c=r.condition;ti=targets.index(t)
            mx=150 if f=='HGB' else 5000 if f=='mdeberta' else 1000
            ver=phases[i];phase=ver;pr=protocols[i];recovered=False;sec=None
            if i==0:
                if p:
                    q=R/f'{f}_frozen_probe_seed{s}';artifact=q/'locked.json'
                    a=js(artifact);a=a.get('models',a)[c+'_'+p.lower()]
                    it=a['iterations'];sec=a['fit_seconds'];near(a['threshold'],r.threshold)
                    ref=rd(q/'metrics.csv');ref=ref[(ref.key==c+'_'+p.lower())&(ref.part=='test')].iloc[0]
                    near(r.roc_auc,ref.roc_auc)
                    ver='Frozen V2' if f=='mdeberta' else 'Frozen original'
                    pr=f.upper()+'_FROZEN_PROBE_PROTOCOL'+('_V2' if f=='mdeberta' else '')+'.md'
                else:
                    artifact=Z/'test_probabilities.csv.gz';it=None
                    ver='Reconstruction V2';pr='runs/reconstruction_check_080615/paper_audit/reconstruction_protocol.md'
                    ref=g.loc['geography',f,s,c];near(r.roc_auc,ref.roc_auc)
            elif i==1:
                a=b2.loc[r.target,f,c,s];it=a.iterations;artifact=B/a.file;near(a.threshold,r.threshold)
            elif i==2:
                a=b3.loc[f,r.pooling,r.target,s,c];it=a.n_iter;sec=a.fit_seconds;near(a.threshold,r.threshold)
                artifact=F/f/'probes'/f'{f}_{r.pooling}_{r.target}_{s}_{c}'/'fit.json'
            elif i==3:
                assert r.branch=='primary'
                a=b33.loc[r.target,'primary',f,c,s];it=a.n_iter;sec=a.fit_seconds
                artifact=H/'test_probabilities'/f'{r.target}_primary_{f}_{c}_{s}.csv.gz'
            else:
                key=f,r.pooling,r.target,s,c
                a=v.loc[key];it=a.n_iter;sec=cv.loc[key].fit_seconds;artifact=P(a.fit_record);mx=int(a.max_iter);recovered=bool(a.original_failed)
                if recovered:phase='B3.4.1';ver='Recovery V2';pr='EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md'
            if f=='mdeberta' and i:ver+=' / mDeBERTa V2'
            assert artifact.is_file() and P(pr).is_file(),(artifact,pr)
            rule=defs[ti]
            if ti==5:rule+=' '+str(js(U/'locked_protocol.json')['classes'][str(s)]['median_train'])
            vals={k:val for k,val in r._asdict().items() if k not in ['Index','model','target','branch','condition','family','pooling','seed']}
            for old,new in [('positive_rate','predicted_positive_rate'),('sd','probability_std'),('logloss','log_loss'),('distinct','distinct_probabilities')]:
                if old in vals:vals[new]=vals.pop(old)
            rows.append(dict(target=t,method=m,condition=c.title(),seed=s,family=fam,pooling=p,method_type='Frozen' if p else 'Tabular',source_phase=phase,source_file=source.as_posix(),source_line=line,protocol_version=ver,protocol=pr,feature_schema=f'{labels[ti]}_{len(schemas[ti])}',target_definition=rule,primary_metric=metric(t),score=vals[metric(t)],audit_status='passed',recovered=recovered,max_iter=mx,n_iter=it,fit_seconds=sec,bootstrap_repetitions=200 if i<3 else 2000,artifact=artifact.as_posix(),**vals))
        for line,r in enumerate(rd(ci).itertuples(),2):
            t,f,p,fam,m=who(i,r)
            delta,lo,hi=(r.delta_auc,r.lower_95,r.upper_95) if i<3 else (r.delta,r.lower,r.upper)
            assert np.isfinite([delta,lo,hi]).all() and lo<=hi
            row=dict(target=t,method=m,seed=r.seed,source_ci=ci.as_posix(),source_line=line,delta=delta,lower=lo,upper=hi,ci_class=sign(lo,hi),bootstrap_method='paired class-stratified percentile 95%',source_protocol=protocols[i])
            if i==4:assert r.metric==metric(t)
            if hasattr(r,'raw'):row.update(raw_ref=r.raw,full_ref=r.full)
            pairs.append(row)
    x=pd.DataFrame(rows);q=pd.DataFrame(pairs)
    assert len(x)==360 and set(x[K].itertuples(index=False,name=None))==set(itertools.product(targets,methods,conditions,seeds))
    assert x.recovered.sum()==10 and len(q)==180 and not q.duplicated(kp).any()
    assert x.groupby('target').size().eq(60).all() and x.score.between(0,1).all()
    x['n_iter']=x.n_iter.astype('Int64')
    q=q.merge(x.pivot(index=kp,columns='condition',values='score').reset_index(),on=kp,validate='1:1').merge(x.query('condition=="Raw"')[kp+fields],on=kp,validate='1:1')
    for c in conditions:
        use=q[c.lower()+'_ref'].notna();near(q.loc[use,c],q.loc[use,c.lower()+'_ref'])
        q=q.merge(x[x.condition==c][kp+['source_phase','protocol_version']].rename(columns={'source_phase':c+'_source','protocol_version':c+'_version'}),on=kp,validate='1:1')
    q=q.drop(columns=['raw_ref','full_ref'])
    q['recomputed_delta']=q.Full-q.Raw;near(q.recomputed_delta,q.delta)
    q['recovery_pair']=(q.Raw_source=='B3.4.1')|(q.Full_source=='B3.4.1')
    assert q.recovery_pair.sum()==9
    q.loc[q.recovery_pair,'source_protocol']=protocols[-1]+' + EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md'
    save(M/'experiments_360.csv',x)
    save(M/'protocol_provenance.csv',x.loc[:,:'artifact'].drop(columns='score'))
    save(M/'paired_main_180.csv',q)
    su=x.groupby(K[:-1]+fields,dropna=False).score.agg(['mean','std','min','max','count']).reset_index().rename(columns={'count':'n_seeds'})
    su['rank']=su.groupby(['target','condition'])['mean'].rank(method='min',ascending=False).astype(int)
    bases=rd(H/'baselines.csv')
    for b in ['majority','random_train_prior']:
        su[b]=su.target.map({t:bases[(bases.target==labels[targets.index(t)])&(bases.baseline==b)].macro_f1.mean() if metric(t)=='macro_f1' else (0.5 if b=='majority' else np.nan) for t in targets})
    su['reference']=su.random_train_prior.fillna(su.majority);su['gap']=su['mean']-su.reference
    su['below_reference']=su.gap<0
    ps=q.groupby(['target','method']+fields,dropna=False).agg(mean_delta=('delta','mean'),sd_delta=('delta','std'),min_delta=('delta','min'),max_delta=('delta','max'),n_seeds=('seed','size'),negative_ci=('upper',lambda a:(a<0).sum()),positive_ci=('lower',lambda a:(a>0).sum())).reset_index()
    ps['includes_zero']=3-ps.negative_ci-ps.positive_ci
    assert len(ps)==60 and len(su)==120 and ps.n_seeds.eq(3).all() and su.n_seeds.eq(3).all()
    rank=ps.copy()
    for c in conditions:
        a=su[su.condition==c][['target','method','mean','std','rank']].rename(columns={k:c.lower()+'_'+k for k in ['mean','std','rank']})
        rank=rank.merge(a,on=['target','method'],validate='1:1')
    near(rank.full_mean-rank.raw_mean,rank.mean_delta)
    rank['reduction_rank']=rank[rank.mean_delta<0].groupby('target').mean_delta.rank(method='min')
    save(M/'summary_120.csv',su);save(M/'model_rankings.csv',rank.sort_values(['target','full_rank']));save(M/'paired_summary_60.csv',ps)
    save(M/'baseline_gaps.csv',su.sort_values(['target','condition','gap']))
    top=[]
    for t in targets:
        a=rank[rank.target==t];z=a[a.mean_delta<0]
        rec=dict(target=t,metric=metric(t))
        for title,v,col,small in [('best_raw',a,'raw_mean',False),('best_full',a,'full_mean',False),('largest_reduction',z,'mean_delta',True),('smallest_reduction',z,'mean_delta',False),('most_stable_full',a,'full_std',True),('least_stable_full',a,'full_std',False)]:
            if len(v):
                row=v.loc[v[col].idxmin() if small else v[col].idxmax()]
                rec[title]=row.method;rec[title+'_value']=row[col]
            else:rec[title]=rec[title+'_value']=None
        top.append(rec)
    save(M/'target_comparison.csv',top)
    cis=[]
    for dim in ['target','family','method','pooling','method_type','bootstrap_repetitions']:
        for val,gp in q.groupby(dim,dropna=False):
            cis.append(dict(dimension=dim,value=val,total=len(gp),**{cl:int((gp.ci_class==cl).sum()) for cl in ['negative','includes_zero','positive']}))
    save(S/'ci_summary.csv',cis)
    save(S/'bootstrap_protocols.csv',q.groupby(['source_ci','source_protocol','bootstrap_repetitions','bootstrap_method']).size().reset_index(name='pairs'))
    print(pd.DataFrame(top).round(6).to_string(index=False))
    print(pd.DataFrame(cis).head(6))
if __name__=='__main__':build()
