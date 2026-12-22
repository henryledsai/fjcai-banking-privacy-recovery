from official_b33 import *
def scorer(y,z):
    k=z.shape[1];n=len(y)
    g=[]
    for i in ([1] if k==2 else range(k)):
        pos=np.flatnonzero(y==i);neg=np.flatnonzero(y!=i)
        v=np.unique(z[:,i],return_inverse=True)[1]
        g.append((pos,neg,v[pos],v[neg],int(v.max()+1)))
    pred=z.argmax(1);cm=y*k+pred
    def apply(w):
        auc=0.
        for pos,neg,pi,ni,m in g:
            counts=np.bincount(ni,w[neg],minlength=m)
            rank=counts.cumsum()-counts*.5
            auc+=np.dot(w[pos],rank[pi])/(len(pos)*len(neg))
        if k==2:return [auc]
        a=np.bincount(cm,w,minlength=k*k).reshape(k,k)
        return [(2*a.diagonal()/(a.sum(0)+a.sum(1))).mean(),auc/k]
    return apply
def draws(y,seed,reps):
    rng=np.random.default_rng(np.random.SeedSequence([seed,3]))
    groups=[np.flatnonzero(y==i) for i in range(len(set(y)))]
    for _ in range(reps):
        yield np.bincount(np.concatenate([rng.choice(g,len(g)) for g in groups]),minlength=len(y)).astype(float)
def blocks(cfg):
    for seed in SEEDS:
        for t in T:
            names=[n for n,r in cfg['records'].items() if r['seed']==seed and r['target']==t]
            frames=[loadprob(n,cfg) for n in names]
            assert all(f.iloc[:,:2].equals(frames[0].iloc[:,:2]) for f in frames)
            yield seed,t,names,frames
def boot(cfg):
    start=time.time()
    for j,(seed,t,names,frames) in enumerate(blocks(cfg)):
        path=f'bootstrap/{t}_{seed}.csv'
        if not (O/path).exists():
            y=frames[0].label.values
            funcs=[scorer(y,f.iloc[:,2:].values) for f in frames]
            columns=[n+'_'+m for n in names for m in (['auc'] if t=='balance' else ['f1','ovr'])]
            vals=[]
            for i,w in enumerate(draws(y,seed,2000)):
                vals.append([v for fn in funcs for v in fn(w)])
                if i%500==499:progress('bootstrap',j*2000+i+1,18000,start)
            save(path,pd.DataFrame(vals,columns=columns))
            save(path+'.sha256',sha(O/path))
        assert sha(O/path)==(O/(path+'.sha256')).read_text() and len(table(path))==2000
    progress('bootstrap',18000,18000,start)
