from b34_common import *
def remaining():
    rows=[]
    for k in keys():
        info=dict(zip(K,k));d=root(k);p=d/'failure.json';q=d/'fit.json'
        if p.exists():
            a=read(p)
            assert tuple(a['probe'])==k and not q.exists() and not proba(k,'test').exists() and not proba(k,'validation').exists()
            rows.append(dict(**info,reason=a['error'].splitlines()[0],max_iter=models[k[0]]['lr']['max_iter'],seconds=a['seconds'],path=p.as_posix()))
        elif not (d/'test.json').exists():rows.append(dict(**info,reason='incomplete'))
    return rows
def extras(a,metrics,pairs):
    failed=remaining()
    assert len(failed)+a['valid']==144
    csv(N/'failed_probes.csv',failed)
    g=metrics.groupby(K[:3]+['condition']).size().reset_index(name='valid_seeds')
    grid=pd.DataFrame(keys(),columns=K).drop(columns='seed').drop_duplicates()
    csv(N/'coverage.csv',grid.merge(g,how='left').fillna(0))
    rows=[]
    for f,p,t in itertools.product(A,P,Y):
        z=metrics[(metrics.family==f)&(metrics.pooling==p)&(metrics.target==t)]
        q=pairs[(pairs.family==f)&(pairs.pooling==p)&(pairs.target==t)]
        rows.append(dict(family=f,pooling=p,target=t,valid=len(z),pairs=len(q),seed_pair=','.join(map(str,q.seed)),negative=int((q.upper<0).sum()),positive=int((q.lower>0).sum()),contains_zero=int(((q.lower<=0)&(q.upper>=0)).sum())))
    csv(N/'pair_coverage.csv',rows)
    return failed
