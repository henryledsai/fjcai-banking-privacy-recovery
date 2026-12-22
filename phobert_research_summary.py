"""Final descriptive analysis of frozen results. No estimator or encoder is fit."""
from pathlib import Path
import json,hashlib,itertools
import numpy as np,pandas as pd
from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss
from evaluation import paired_auc_interval
from protocol import load_data,DATASET
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
S=Path('runs/phobert_frozen_probe_summary')
F=S.parent/'phobert_research_final'
F.mkdir(exist_ok=True)
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(df,d,name):
    path=d/(name+'.csv')
    t=df.to_csv(index=False,lineterminator='\n')
    if path.exists():assert path.read_text(encoding='utf8')==t
    else:
        with path.open('x',encoding='utf8') as out:out.write(t)
seeds=[42,43,44];models=['LR','HGB','PhoBERT','First','Mean'];conds=['raw','full']
tables=[];diff=[];extras=[];dist=[];cost=[];prior=[];sets={};val=[]
_,targets,fingerprint=load_data(DATASET)
y=targets.geography.to_numpy()
splits=read(S.parent/'final_reconstruction/split_indices.csv')
official=S.parent/'phobert_official_summary'
for seed in seeds:
    d=S.parent/f'phobert_frozen_probe_seed{seed}'
    r=S.parent/f'phobert_official_seed{seed}'
    cfg=js(d/'run.json')
    assert cfg['audit']=='passed' and cfg['status']=='complete' and cfg['seed']==seed
    assert cfg['protocol']==sha(Path('PHOBERT_FROZEN_PROBE_PROTOCOL.md'))
    assert js(d/'pretrained.json')['dataset_sha256']==fingerprint
    src=js(d/'manifest.json')
    if seed==42:
        init=src['backbone_sha256_before']
        params=cfg['lr'].copy()
        raw={k:v['files'] for k,v in src['chunks'].items() if k.startswith('raw')}
    assert init==src['backbone_sha256_before']==src['backbone_sha256_after']
    assert cfg['lr']==dict(params,random_state=seed)
    assert raw=={k:v['files'] for k,v in src['chunks'].items() if k.startswith('raw')}
    assert len(src['chunks'])==40
    for item in src['chunks'].values():
        for f,h in item['files'].items():assert sha(d/f)==h
    sp=read(d/'split_indices.csv')
    pd.testing.assert_frame_equal(sp,splits[splits.seed==seed].reset_index(drop=True))
    pd.testing.assert_frame_equal(sp,read(r/'split_indices.csv'))
    tr=sp[sp.partition=='train'].row_index.to_numpy()
    te=sp[sp.partition=='test'].row_index.to_numpy()
    sets[seed]=set(te)
    yy=y[te]; p0=np.full(len(te),y[tr].mean())
    prior.append(dict(seed=seed,prior=p0[0],brier=brier_score_loss(yy,p0),logloss=log_loss(yy,p0)))
    tab=read(d/'comparison.csv').assign(seed=seed)
    tables.append(tab)
    diff.append(read(d/'paired_all.csv').assign(seed=seed))
    locks=js(d/'locked.json')
    e=read(d/'embedding_stats.csv')
    e['iterations']=e.key.map(lambda k:locks[k]['iterations'])
    e['fit_seconds']=e.key.map(lambda k:locks[k]['fit_seconds'])
    dist.append(e.assign(seed=seed))
    val.append(read(d/'metrics.csv').assign(seed=seed))
    cost.append(read(d/'cost.csv').assign(seed=seed))
    a=read(d/'test_probabilities.csv')
    b=read(r/'test_probabilities.csv.gz')
    for c in conds:
        preds={}
        for m in models[2:]:
            if m=='PhoBERT':g=b[b.condition==c]
            else:g=a[a.key==c+'_'+m.lower()]
            assert np.array_equal(g.row_index,te) and np.array_equal(g.label,yy) and g.seed.eq(seed).all()
            p=g.probability.to_numpy()
            if m=='PhoBERT':p=p.astype(np.float32).astype(float)
            preds[m]=p
            assert abs(roc_auc_score(yy,p)-tab.query('condition==@c and model==@m').roc_auc.item())<1e-12
        for plus,minus in [('First','PhoBERT'),('Mean','PhoBERT'),('Mean','First')]:
            ci=paired_auc_interval(yy,preds[minus],preds[plus],seed,200)
            extras.append(dict(seed=seed,condition=c,contrast=plus+' - '+minus,exploratory=True,**ci))
m=pd.concat(tables,ignore_index=True)
assert len(m)==30 and not m.duplicated(['model','condition','seed']).any()
pairs=pd.concat(diff,ignore_index=True)
assert len(pairs)==15
for q in pairs.itertuples():
    x=m[(m.model==q.model)&(m.seed==q.seed)].set_index('condition')
    assert abs(x.roc_auc.full-x.roc_auc.raw-q.delta_auc)<1e-12
stats=m.groupby(['model','condition']).agg({k:['mean','std'] for k in m.columns if k not in ('seed','model','condition')})
stats.columns=['_'.join(k) for k in stats.columns]
stats=stats.reset_index()
ds=pairs.groupby('model').delta_auc.agg(['mean','std','min','max']).reset_index()
ex=pd.DataFrame(extras)
probes=m[m.model.isin(models[-2:])]
constant=pd.DataFrame(prior)
emb=pd.concat(dist)
resources=pd.concat(cost)
training=read(official/'epochs.csv').groupby(['seed','condition']).agg(train_seconds=('training_seconds','sum'),peak_mib=('allocated_mib','max'),reserved_mib=('reserved_mib','max')).reset_index()
for df,name in [(m,'metrics30'),(stats,'summary'),(pairs,'paired_full_raw'),(ds,'delta_summary'),(ex,'exploratory_paired'),(constant,'constant'),(training,'finetune_cost'),(pd.DataFrame([dict(seed1=i,seed2=j,overlap=len(sets[i]&sets[j])) for i,j in itertools.combinations(seeds,2)]),'test_overlap')]:save(df,F,name)
for df,name in [(probes,'metrics12'),(pd.concat(val),'val_test'),(emb,'embeddings'),(resources,'cost'),(pairs[pairs.model.isin(models[-2:])],'paired'),(stats[stats.model.isin(models[-2:])],'summary')]:save(df,S,name)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.19,'axes.axisbelow':True,'legend.frameon':False})
colors=['#46668a','#935383','#be5227','#006d74','#598027']
def fig(n,k,w,h,title):
    f,axes=plt.subplots(n,k,figsize=(w,h),layout='constrained')
    f.suptitle(title,color='#173555',fontweight='bold',fontsize=14)
    return axes
def done(folder,name):
    path=folder/(name+'.png')
    if not path.exists():plt.savefig(path,dpi=300)
    plt.close()
    with Image.open(path) as im:assert abs(im.info['dpi'][0]-300)<.2;im.verify()
axes=fig(1,2,11,5,'ROC-AUC theo seed · Cùng hàng test trong từng ô so sánh')
for ax,c in zip(axes,conds):
    for j,mod in enumerate(models):
        g=m.query('condition==@c and model==@mod')
        ax.plot(g.seed,g.roc_auc,'o-',c=colors[j],label=mod)
    ax.set(title=c.title(),xlabel='Seed',xticks=seeds,ylim=(.49,.629),ylabel='ROC-AUC')
    ax.axhline(.5,ls=':',color='gray')
    ax.legend(ncol=3,loc='upper center',fontsize=9)
done(F,'auc')
axes=fig(1,2,11,4.6,'Độ phân tán xác suất test · Trục log')
for ax,c in zip(axes,conds):
    for j,mod in enumerate(models[2:]):
        g=m.query('condition==@c and model==@mod')
        ax.plot(g.seed,g.sd,marker=['o','^','s'][j],ls=['-',':','--'][j],c=colors[j+2],label=mod)
    ax.set(title=c.title(),xlabel='Seed',xticks=seeds,yscale='log',ylabel='SD xác suất',ylim=(1e-7,2))
    ax.legend(ncol=3,loc='upper center',fontsize=9)
done(F,'dispersion')
for rows,file,title in [(pairs,'full_raw','Full − Raw · ROC-AUC và CI 95% ghép cặp'),(ex,'exploratory','Khám phá hậu nghiệm · CI 95% chưa hiệu chỉnh đa so sánh')]:
    ax=fig(1,1,10,7,title)
    labels=[]
    for i,q in enumerate(rows.itertuples()):
        labels.append((q.model if file=='full_raw' else q.contrast+' · '+q.condition)+' · '+str(q.seed))
        col=colors[seeds.index(q.seed)]
        ax.plot([q.lower_95,q.upper_95],[i,i],c=col,lw=1.8)
        ax.scatter(q.delta_auc,i,c=col,s=24)
    ax.axvline(0,c='black',ls=':')
    ax.set(yticks=range(len(labels)),yticklabels=labels,xlabel='Chênh lệch ROC-AUC')
    ax.invert_yaxis()
    done(F,file)
axes=fig(1,2,12,5,'Chênh lệch với dự báo hằng theo train · Thấp hơn 0 là tốt hơn')
for ax,k in zip(axes,['brier','logloss']):
    labels=[]
    for i,(mod,c) in enumerate(itertools.product(models,conds)):
        g=m.query('condition==@c and model==@mod').sort_values('seed')
        labels.append(mod+' · '+c)
        for j,seed in enumerate(seeds):
            ax.scatter(g[k].iloc[j]-constant[k].iloc[j],i+(j-1)*.18,c=colors[j],s=20,label=str(seed) if i==0 else None)
    ax.set(yticks=range(10),yticklabels=labels,xlabel=k,ylim=(-.5,11))
    ax.axvline(0,ls=':',color='black');ax.legend(ncol=3)
done(F,'quality')
axes=fig(1,2,11,4.6,'Frozen probe · Validation và test')
for ax,c in zip(axes,conds):
    for j,method in enumerate(['first','mean']):
        for part in ['validation','test']:
            g=pd.concat(val)
            g=g[(g.key==c+'_'+method)&(g.part==part)]
            ax.plot(g.seed,g.roc_auc,ls=':' if part=='validation' else '-',marker='o',c=colors[j+3],label=method.title()+' '+part)
    ax.set(title=c.title(),xticks=seeds,xlabel='Seed',ylabel='ROC-AUC',ylim=(.49,max(.59,g.roc_auc.max()+.03)))
    ax.legend(ncol=2,fontsize=9)
done(S,'probe_auc')
print('Verified',len(m),len(pairs),len(ex))
