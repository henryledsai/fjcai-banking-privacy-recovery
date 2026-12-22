"""Read-only verification of inputs, saved probes and reference predictions."""
from pathlib import Path
import json,hashlib,datetime,joblib
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from sklearn.metrics import *
from protocol import load_data,DATASET
from evaluation import choose_threshold,paired_auc_interval
import sys
seed=int(sys.argv[1])
assert seed in (42,43,44)
P=Path(f'runs/phobert_frozen_probe_seed{seed}')
D=Path(f'runs/mdeberta_frozen_probe_seed{seed}')
R=D.parent/f'phobert_official_seed{seed}'
B=D.parent/'final_reconstruction'
A=D.parent/f'phobert_diagnostics_seed{seed}'
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert __debug__
cfg=js(D/'run.json')
assert cfg['source']==sha(Path('mdeberta_fit_v2.py')) and cfg['protocol']==sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md'))
assert cfg['lr']==dict(js(P/'config.json')['lr'],max_iter=5000)
assert cfg['inputs']==sha(Path('mdeberta_data.py')) and cfg['seed']==seed
alignment=read(D/'alignment.csv')
assert len(alignment)==80 and alignment.n.sum()==1280 and alignment.max_abs.max()<1e-5
assert sha(Path(f'runs/mdeberta_prepare_42/full_{seed}.npz'))==js(D/'inputs.json')['full_ids']
split=read(D/'split_indices.csv')
pd.testing.assert_frame_equal(split,read(B/'split_indices.csv').query('seed==@seed').reset_index(drop=True))
pd.testing.assert_frame_equal(split,read(R/'split_indices.csv'))
assert split.row_index.nunique()==len(split)==80000
_,targets,h=load_data(DATASET)
assert h==js(D/'pretrained.json')['dataset_sha256']
y=targets.geography.to_numpy()
idx={part:g.row_index.to_numpy() for part,g in split.groupby('partition')}
tr=idx['train']
manifest=js(D/'manifest_v2.json')
assert manifest['backbone_sha256_before']==manifest['backbone_sha256_after']==js(D/'pretrained.json')['sha256']
assert len(manifest['chunks'])==40 and manifest['config']==js(D/'config_v2.json')
assert manifest['backbone_sha256_before']==js(Path('runs/mdeberta_prepare_42/model.json'))['backbone']
assert len(read(D/'paired.csv'))==2
for row in manifest['chunks'].values():
    for f,v in row['files'].items():assert sha(D/f)==v
locked=js(D/'locked.json')
assert cfg['serialization']==locked['serialization']==js(Path('runs/mdeberta_prepare_42/locked.json'))['serialization']
assert locked['protocol']==cfg['protocol']
locks=locked['models']
assert len(locks)==4 and (D/'locked.json').stat().st_mtime_ns<=(D/'test_probabilities.csv').stat().st_mtime_ns
saved=read(D/'metrics.csv')
outputs={part:read(D/(part+'_probabilities.csv')) for part in ['validation','test']}
assert len(saved)==8 and all(len(g)==64000 and g.seed.eq(seed).all() for g in outputs.values())
def score(y,p,t):
    z=p>=t
    tn,fp,fn,tp=confusion_matrix(y,z).ravel()
    pr,re,_=precision_recall_curve(y,p)
    return dict(threshold=t,accuracy=accuracy_score(y,z),precision=precision_score(y,z,zero_division=0),recall=recall_score(y,z),f1=f1_score(y,z),balanced_accuracy=balanced_accuracy_score(y,z),roc_auc=roc_auc_score(y,p),ap=average_precision_score(y,p),pr_auc=auc(re,pr),brier=brier_score_loss(y,p),logloss=log_loss(y,p),sd=p.std(),distinct=len(np.unique(p)),tn=tn,fp=fp,fn=fn,tp=tp)
def check(row,v):
    for k,x in v.items():
        if k in row:assert abs(row[k]-x)<1e-12,(k,row[k],x)
pred={}
for key,lock in locks.items():
    f=D/(key+'.joblib')
    assert sha(f)==lock['sha256']
    model,seconds=joblib.load(f)
    X=np.concatenate([np.load(D/f'{key}_{a}.npy') for a in range(0,80000,4000)]).astype(float)
    assert len(set(v.tobytes() for v in X.astype('float32')))==read(D/'embedding_stats.csv').set_index('key').loc[key,'distinct_vectors']
    assert X.shape==(80000,768) and np.isfinite(X).all()
    assert model[1].get_params()==cfg['lr'] and model[1].n_iter_[0]==lock['iterations']<5000
    np.testing.assert_allclose(model[0].mean_,X[tr].mean(0),atol=1e-12)
    np.testing.assert_allclose(model[0].var_,X[tr].var(0),atol=1e-12)
    for part,data in outputs.items():
        ii=idx[part]
        g=data[data.key==key]
        assert np.array_equal(g.row_index,ii) and np.array_equal(g.label,y[ii])
        p=g.probability.to_numpy()
        np.testing.assert_allclose(model.predict_proba(X[ii])[:,1],p,rtol=0,atol=1e-12)
        t=lock['threshold']
        assert g.threshold.eq(t).all()
        if part=='validation':assert choose_threshold(y[ii],p)==t
        row=saved.query('key==@key and part==@part').iloc[0]
        check(row,score(y[ii],p,t))
        assert abs(row.prevalence-y[ii].mean())<1e-12
        assert model[0].n_samples_seen_==48000
    c,k=key.split('_')
    pred[k.title(),c]=p
    del X
te=idx['test']; yy=y[te]
for row in read(D/'paired.csv').to_dict('records'):
    m=row['method'].title()
    check(row,paired_auc_interval(yy,pred[m,'raw'],pred[m,'full'],seed,200))
base=read(B/'test_probabilities.csv.gz').query("seed==@seed and task=='geography' and fit_condition in ['raw','full']")
V=Path(f'runs/videberta_frozen_probe_seed{seed}')
X=Path(f'runs/xlmr_frozen_probe_seed{seed}')
xp=read(X/'test_probabilities.csv')
reference=read(X/'comparison.csv')
pp=read(P/'test_probabilities.csv')
vp=read(V/'test_probabilities.csv')
models=['LR','HGB','Pho-First','Pho-Mean','Vi-First','Vi-Mean','XLMR-First','XLMR-Mean','mDeBERTa-First','mDeBERTa-Mean']
conds=['raw','full']
result=[]
for m in models:
    for c in conds:
        if m in models[:8]:
            if m in models[:2]:
                g=base.query('model==@m and fit_condition==@c')
            else:
                df=pp if m.startswith('Pho') else vp if m.startswith('Vi') else xp
                g=df[df.key==c+'_'+m.split('-')[1].lower()]
            assert len(g)==len(te) and g.row_index.is_unique
            g=g.set_index('row_index').loc[te]
            assert np.array_equal(g.label,yy)
            p=g.probability.to_numpy()
            pred[m,c]=p
            row=reference.query('model==@m and condition==@c').iloc[0]
            t=row.threshold
            check(row,score(yy,p,t))
        else:
            method=m.split('-')[1]
            pred[m,c]=pred[method,c]
            t=locks[c+'_'+method.lower()]['threshold']
        result.append(dict(model=m,condition=c,seed=seed,**score(yy,pred[m,c],t)))
for row in result:row['positive_rate']=(row['tp']+row['fp'])/len(te)
prior=np.full(len(te),y[tr].mean())
pd.DataFrame([dict(train_prior=prior[0],brier=brier_score_loss(yy,prior),logloss=log_loss(yy,prior))]).to_csv(D/'constant.csv',index=False)
pd.DataFrame([dict(baseline=name,positive_rate=float((p>=.5).mean()),**score(yy,p,.5)) for name,p in [('train_prior',prior),('always_positive',np.ones(len(te)))]]).to_csv(D/'baselines.csv',index=False)
cmp=pd.DataFrame(result)
cmp.to_csv(D/'comparison.csv',index=False)
ci=pd.DataFrame([dict(model=m,**paired_auc_interval(yy,pred[m,'raw'],pred[m,'full'],seed,200)) for m in models])
ci.to_csv(D/'paired_all.csv',index=False)
F=D/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.17,'font.size':10,'axes.axisbelow':True,'legend.frameon':False})
colors=['#315184','#a03b65','#7a7893','#027864','#d2651c','#62942c','#673695','#126989','#9b4262','#c58302']
def new(title,n=1,k=1,w=10,h=4.6):
    fig,axes=plt.subplots(n,k,figsize=(w,h),layout='constrained')
    fig.suptitle(title,weight='bold',color='#172d49',fontsize=14)
    return axes
def done(name):
    f=F/(name+'.png')
    plt.savefig(f,dpi=300);plt.close()
    with Image.open(f) as im:assert abs(im.info['dpi'][0]-300)<.2;im.verify()
a=new(f'ROC-AUC test · Seed {seed}')
for j,c in enumerate(conds):
    for i,m in enumerate(models):
        v=roc_auc_score(yy,pred[m,c])
        a.scatter(v,i+.13-j*.26,color=colors[3+j],s=48,label=c.title() if not i else None)
        a.annotate(f'{v:.5f}',(v,i+.13-j*.26),xytext=(7,0),textcoords='offset points',va='center')
a.set(yticks=range(10),yticklabels=models,xlim=(min(.49,cmp.roc_auc.min()-.005),cmp.roc_auc.max()+.02),ylim=(-.5,10.5))
a.axvline(.5,color='gray',ls=':');a.legend(ncol=2,loc='upper right')
done('auc')
for roc in (True,False):
    axes=new(('ROC' if roc else 'Precision–Recall')+f' · Test seed {seed}',1,2,11)
    for a,c in zip(axes,conds):
        for m,col in zip(models,colors):
            if roc:x,z,_=roc_curve(yy,pred[m,c])
            else:z,x,_=precision_recall_curve(yy,pred[m,c])
            a.plot(x,z,label=m,color=col,lw=1.2)
        if roc:a.plot([0,1],[0,1],':',color='gray')
        else:a.axhline(yy.mean(),color='gray',ls=':')
        a.set(xlabel='FPR' if roc else 'Recall',ylabel='TPR' if roc else 'Precision',xlim=(0,1),ylim=(0,1.01),title=c.title())
        a.legend(loc='lower right' if roc else 'lower left',fontsize=8)
    done('roc' if roc else 'pr')
axes=new('Phân phối xác suất test · Tỷ lệ theo nhãn thật',2,2,11,7)
for a,(m,c) in zip(axes.flat,[(m,c) for m in models[-2:] for c in conds]):
    for l in [0,1]:
        x=pred[m,c][yy==l]
        a.hist(x,bins=np.linspace(0,1,61),histtype='step',lw=1.6,color=colors[3+l],weights=np.ones(len(x))/len(x),label=['Khác','TP.HCM'][l])
    a.set(title=m+' · '+c.title(),xlabel='P(TP.HCM)',ylabel='Tỷ lệ');a.legend()
done('probabilities')
axes=new('Ma trận nhầm lẫn test · Hàng là nhãn thật, cột là dự đoán',2,10,22,6)
for a,row in zip(axes.T.flat,result):
    mat=np.array([[row['tn'],row['fp']],[row['fn'],row['tp']]])
    a.grid(False);a.imshow(mat,cmap='Blues',vmin=0,vmax=8030)
    for (i,j),v in np.ndenumerate(mat):a.text(j,i,str(v),ha='center',va='center',color='white' if v>4400 else 'black')
    a.set(title=row['model']+' · '+row['condition'].title(),xticks=[0,1],yticks=[0,1])
done('confusion')
es=read(D/'embedding_stats.csv').set_index('key')
pe=read(P/'embedding_stats.csv').set_index('key')
a=new('Phân tán tương đối · Cùng 512 dòng validation')
for j,c in enumerate(conds):
    values=[frame.loc[c+'_'+k,'dispersion512'] for frame in [pe,read(V/'embedding_stats.csv').set_index('key'),read(X/'embedding_stats.csv').set_index('key'),es] for k in ['first','mean']]
    a.bar(np.arange(8)+j*.36,values,width=.35,color=colors[3+j],label=c.title())
a.set(xticks=np.arange(8)+.18,xticklabels=models[2:],ylabel='RMS đã trừ tâm / chuẩn trung bình')
a.legend()
done('dispersion')
cost=pd.DataFrame(manifest['chunks'].values()).groupby('condition')[['encode_s','forward_pool_s','peak_mib','reserved_mib']].agg(dict(encode_s='sum',forward_pool_s='sum',peak_mib='max',reserved_mib='max'))
for m in ['first','mean']:cost[m+'_lr_s']=[locks[c+'_'+m]['fit_seconds'] for c in cost.index]
cost.to_csv(D/'cost.csv')
axes=new('Chi phí đo riêng · Không tính lặp forward cho hai pooling',1,2,11)
for a,keys,title in zip(axes,[['encode_s','forward_pool_s'],['first_lr_s','mean_lr_s']],['Dùng chung 80.000 dòng','Fit scaler và LR trên 48.000 dòng']):
    cost[keys].rename(columns=dict(encode_s='Mã hóa',forward_pool_s='Forward + pooling',first_lr_s='First',mean_lr_s='Mean')).plot.bar(ax=a,color=colors[3:],rot=0)
    a.set(title=title,xlabel='',ylabel='Giây',ylim=(0,cost[keys].max().max()*1.4));a.legend(ncol=2)
done('cost')
for f in ['run.json','progress.json']:
    v=js(D/f)
    v.update(audit='passed',audited=datetime.datetime.now().astimezone().isoformat())
    v['status' if f=='run.json' else 'stage']='complete'
    (D/f).write_text(json.dumps(v,indent=2),encoding='utf8')
print('PASS: 80 chunks, 4 models, validation + test, 20 comparisons')
