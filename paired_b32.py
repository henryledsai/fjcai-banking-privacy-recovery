"""Paired statistical functions. Only exercised on synthetic unit fixtures in B3.2."""
import numpy as np
from sklearn.metrics import roc_auc_score,f1_score

def paired(raw,full,k,reps=200,seed=42):
    if k<2 or reps<1:raise ValueError('Invalid K or repetitions')
    cols=['row_index','label']+[f'p{i}' for i in range(k)]
    for frame in (raw,full):
        if list(frame)!=cols or frame.isna().any().any() or not frame.row_index.is_unique:
            raise ValueError('Unexpected columns, missing data or duplicate keys')
        if set(frame.label)!=set(range(k)):raise ValueError('Absent or invalid class')
        p=frame.iloc[:,2:].to_numpy()
        if not (np.isfinite(p).all() and np.all((p>=0)&(p<=1)) and np.allclose(p.sum(1),1,atol=1e-6,rtol=0)):
            raise ValueError('Invalid probability')
    if not raw[cols[:2]].reset_index(drop=True).equals(full[cols[:2]].reset_index(drop=True)):
        raise ValueError('Raw/Full row IDs or labels are not aligned')
    y=raw.label.to_numpy()
    classes=np.arange(k)
    groups=[np.flatnonzero(y==v) for v in classes]
    rng=np.random.default_rng(np.random.SeedSequence([seed,3]))
    arrays=[x.iloc[:,2:].to_numpy() for x in (raw,full)]
    def delta(ix):
        scores=[]
        for prob in arrays:
            z=prob[ix];actual=y[ix]
            if k==2:scores.append([roc_auc_score(actual,z[:,1])])
            else:scores.append([f1_score(actual,z.argmax(1),labels=classes,average='macro',zero_division=0),
                roc_auc_score(actual,z,labels=classes,average='macro',multi_class='ovr')])
        return np.subtract(scores[1],scores[0])
    result=[]
    for _ in range(reps):
        ix=np.concatenate([rng.choice(g,len(g),replace=True) for g in groups])
        result.append(delta(ix))
    point=delta(np.arange(len(y)))
    bounds=np.quantile(result,[.025,.975],axis=0)
    names=['roc_auc'] if k==2 else ['macro_f1','auc_ovr_macro']
    return {key:dict(delta=float(point[i]),lower=float(bounds[0,i]),upper=float(bounds[1,i])) for i,key in enumerate(names)}

