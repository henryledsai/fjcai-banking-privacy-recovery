"""Aggregate scored runs; no fitting, no threshold selection."""
import pandas as pd,numpy as np,json,io,hashlib,itertools
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from sklearn.metrics import roc_curve,precision_recall_curve,roc_auc_score
from evaluation import paired_auc_interval
R=Path('runs')
F=R/'transformer_comparison_final'/'interim_48'
F.mkdir(exist_ok=True)
D=R/'xlmr_research_final'
S=R/'mdeberta_frozen_probe_summary'
X=R/'xlmr_research_final'
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def save(name,b):
    f=F/name
    if f.exists():assert f.read_bytes()==b,name
    else:
        with f.open('xb') as fp:fp.write(b)
def csv(name,x):
    assert not x.isna().any().any(),name
    save(name+'.csv',x.to_csv(index=False).encode())
def image(name):
    buf=io.BytesIO()
    plt.savefig(buf,dpi=300,format='png')
    plt.close()
    buf.seek(0)
    with Image.open(buf) as im:
        assert abs(im.info['dpi'][0]-300)<.1
        im.verify()
    save(name+'.png',buf.getvalue())
def table(cols,rows):
    def line(a):return '| '+' | '.join(map(str,a))+' |'
    return '\n'.join([line(cols.split()),line(['---']*len(cols.split()))]+[line(a) for a in rows])
families=dict(Pho='phobert',Vi='videberta',XLMR='xlmr')
names=['LR','HGB']+[f'{k}-{p}' for k in families for p in ['First','Mean']]
seeds=[42,43,44]
conds=['raw','full']
main=read(D/'comparison.csv')
pairs=read(D/'paired_main.csv')
audit=[]
for frame,prior,keys,levels in [(main,read(X/'comparison.csv'),['model','seed','condition'],[names,seeds,conds]),(pairs,read(X/'paired_main.csv'),['model','seed'],[names,seeds])]:
    assert set(frame[keys].itertuples(index=False,name=None))==set(itertools.product(*levels))
    assert not frame.duplicated(keys).any() and not frame.isna().any().any()
    assert np.isfinite(frame.select_dtypes('number')).all().all()
    audit.append(dict(check='unique_complete_'+str(len(frame)),count=len(frame),max_error=0,status='passed'))
assert (main[['tn','fp','fn','tp']].sum(axis=1)==16000).all()
np.testing.assert_allclose(main.positive_rate,(main.tp+main.fp)/16000,rtol=0,atol=1e-12)
q=main.pivot(index=['model','seed'],columns='condition',values='roc_auc')
np.testing.assert_allclose((q.full-q.raw).sort_index(),pairs.set_index(['model','seed']).delta_auc.sort_index(),rtol=0,atol=1e-12)
summary=main.drop(columns='seed').groupby(['model','condition']).agg(['mean','std']).unstack()
summary.columns=['_'.join([c,k,f]) for k,f,c in summary.columns]
delta=pairs.groupby('model').delta_auc.agg(['mean','std']).add_prefix('delta_auc_')
summary=summary.join(delta).loc[names].reset_index()
base=read(R/'final_reconstruction/test_probabilities.csv.gz').query("task=='geography' and fit_condition in ['raw','full']")
split=read(R/'final_reconstruction/split_indices.csv')
pred={};labels={};cost=[];sens=[];score_error=[];ci_error=[]
for seed in seeds:
    te=split.query("seed==@seed and partition=='test'").row_index.to_numpy()
    sources={}
    for family,ident in families.items():
        d=R/f'{ident}_frozen_probe_seed{seed}'
        sources[family]=read(d/'test_probabilities.csv')
        cost.append(read(d/'cost.csv')[['condition','forward_pool_s','peak_mib','reserved_mib','first_lr_s','mean_lr_s']].assign(seed=seed,family=family))
        val=read(d/'validation_probabilities.csv')
        for k,g in val.groupby('key'):
            p=g.probability.to_numpy()
            y=g.label.to_numpy()
            for t in np.linspace(0,1,101):
                z=p>=t
                tp=z[y==1].sum()
                sens.append(dict(seed=seed,model=family+'-'+k.split('_')[1].title(),condition=k.split('_')[0],threshold=t,ba=(z[y==1].mean()+1-z[y==0].mean())/2,f1=2*tp/(y.sum()+z.sum())))
    for m in names:
        for c in conds:
            if m in names[:2]:g=base.query('model==@m and seed==@seed and fit_condition==@c')
            else:
                family,pool=m.split('-')
                frame=sources[family]
                g=frame[frame.key==c+'_'+pool.lower()]
            assert len(g)==len(te)==16000 and g.row_index.is_unique
            g=g.set_index('row_index').loc[te]
            y=g.label.to_numpy()
            assert np.array_equal(labels.setdefault(seed,y),y)
            p=pred[seed,m,c]=g.probability.to_numpy()
            score_error.append(abs(roc_auc_score(y,p)-main.query('model==@m and seed==@seed and condition==@c').roc_auc.item()))
        values=paired_auc_interval(y,pred[seed,m,'raw'],pred[seed,m,'full'],seed,200)
        rec=pairs.query('model==@m and seed==@seed').iloc[0]
        ci_error.append(max(abs(rec[k]-v) for k,v in values.items()))
assert max(score_error+ci_error)<1e-12
for k,e in [('matched_auc',score_error),('bootstrap',ci_error)]:
    audit.append(dict(check=k,count=len(e),max_error=max(e),status='passed'))
cost=pd.concat(cost,ignore_index=True)
cost['reuse_raw']=cost.forward_pool_s.eq(0)
sens=pd.DataFrame(sens)
csv('comparison_48',main)
csv('summary_8_methods',summary)
csv('paired_intervals_24',pairs)
csv('computational_cost',cost)
csv('audit_summary',pd.DataFrame(audit))
csv('threshold_validation',sens)
print(audit,flush=True)
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlecolor':'#173551','axes.axisbelow':True})
colors=['#186880','#b34729','#6c50a1','#c07c09','#158864','#a62e64','#2659b9','#4f752a','#623a1a','#202335']
def panel(n,k,w,h,title):
    fig,a=plt.subplots(n,k,figsize=(w,h),layout='constrained',squeeze=False)
    fig.suptitle(title,fontsize=14,weight='bold',color='#183450')
    return a
for file,title in [('roc_auc_comparison','ROC-AUC test  •  Trung bình ± SD mẫu'),('raw_vs_full','Raw và Full  •  Các điểm cùng seed nối theo hàng'),('delta_auc','ΔAUC Full − Raw  •  Trung bình ± SD mẫu')]:
    a=panel(1,1,10,6,title)[0,0]
    for i,r in enumerate(summary.itertuples()):
        if file=='delta_auc':
            a.errorbar(r.delta_auc_mean,i,xerr=r.delta_auc_std,fmt='o',color=colors[0],capsize=4)
        elif file=='raw_vs_full':
            for j,seed in enumerate(seeds):
                v=q.loc[(r.model,seed)]
                a.plot([v.raw,v.full],[i+(j-1)*.22]*2,color='#a9b8c1')
                for n,c in enumerate(conds):a.scatter(v[c],i+(j-1)*.22,color=colors[n],label=c.title() if i==j==0 else None,s=23)
        else:
            for j,c in enumerate(conds):
                a.errorbar(getattr(r,c+'_roc_auc_mean'),i+(j-.5)*.28,xerr=getattr(r,c+'_roc_auc_std'),fmt='o',color=colors[j],label=c.title() if not i else None,capsize=3)
    a.set(yticks=range(8),yticklabels=names,ylim=(8,-.7),xlabel='ΔAUC' if file=='delta_auc' else 'ROC-AUC')
    a.axvline(0 if file=='delta_auc' else .5,color='gray',ls=':')
    a.grid(axis='x',alpha=.22)
    if file!='delta_auc':a.legend(ncol=2,loc='lower right')
    image(file)
axes=panel(1,3,14,6,'ΔAUC theo seed  •  Bootstrap ghép cặp 95% chưa hiệu chỉnh')
for a,seed in zip(axes.flat,seeds):
    for i,m in enumerate(names):
        r=pairs.query('seed==@seed and model==@m').iloc[0]
        color=colors[1] if r.upper_95<0 or r.lower_95>0 else colors[0]
        a.plot([r.lower_95,r.upper_95],[i,i],color=color,lw=2)
        a.scatter(r.delta_auc,i,color=color,s=32)
    a.set(yticks=range(8),yticklabels=names if seed==42 else [],title=str(seed),xlabel='Full − Raw',xlim=(pairs.lower_95.min()-.002,pairs.upper_95.max()+.002))
    a.invert_yaxis()
    a.axvline(0,color='gray',ls=':')
image('bootstrap_intervals')
for roc in [True,False]:
    title='ROC' if roc else 'Precision–Recall'
    axes=panel(2,3,15,9,title+' test  •  Mỗi ô dùng cùng 16.000 dòng cho 8 phương pháp')
    for j,seed in enumerate(seeds):
        y=labels[seed]
        for a,c in zip(axes[:,j],conds):
            for i,m in enumerate(names):
                p=pred[seed,m,c]
                if roc:u,v,_=roc_curve(y,p)
                else:v,u,_=precision_recall_curve(y,p)
                a.plot(u,v,lw=1,color=colors[i],label=m)
            if roc:a.plot([0,1],[0,1],':',color='gray')
            else:a.axhline(y.mean(),color='gray',ls=':')
            a.set(xlim=(0,1),ylim=(0,1.01),xlabel='FPR' if roc else 'Recall',ylabel='TPR' if roc else 'Precision',title=f'{seed}  •  {c.title()}')
            a.legend(fontsize=7,ncol=2,loc='lower right' if roc else 'lower left')
    image('roc_curves' if roc else 'precision_recall')
axes=panel(4,2,13,13,'Điểm test theo lớp  •  Raw (nét liền) và Full (nét đứt), ba seed vẽ riêng')
for a,m in zip(axes.flat,names):
    for seed in seeds:
        for j,c in enumerate(conds):
            for l in [0,1]:
                v=pred[seed,m,c][labels[seed]==l]
                a.hist(v,bins=np.linspace(0,1,51),weights=np.ones(len(v))/len(v),histtype='step',color=colors[l],ls=['-','--'][j],lw=1,alpha=.8,label=['Khác','TP.HCM'][l] if seed==42 and not j else None)
    a.set(title=m,xlabel='P(TP.HCM)',ylabel='Tỷ lệ theo lớp')
    a.legend(fontsize=7)
image('probabilities')
axes=panel(1,2,12,5,'Độ ổn định  •  Mỗi điểm là ROC-AUC của một seed')
for a,c in zip(axes.flat,conds):
    for i,seed in enumerate(seeds):
        g=main.query('seed==@seed and condition==@c').set_index('model').loc[names]
        a.scatter(g.roc_auc,np.arange(8)+.16*(i-1),label=seed,color=colors[i])
    a.set(yticks=range(8),yticklabels=names,ylim=(8,-.6),title=c.title(),xlabel='ROC-AUC')
    a.axvline(.5,color='gray',ls=':')
    a.legend(ncol=3,loc='lower right')
image('seed_stability')
poolrows=[]
axes=panel(1,2,12,4.6,'Ảnh hưởng của pooling  •  ΔAUC Mean − First cùng seed')
for a,c in zip(axes.flat,conds):
    g=main.query('condition==@c').pivot(index='seed',columns='model',values='roc_auc')
    for i,k in enumerate(families):
        z=g[k+'-Mean']-g[k+'-First']
        poolrows.append(dict(family=k,condition=c,mean=z.mean(),sd=z.std(),positive=int((z>0).sum())))
        for j,seed in enumerate(seeds):a.scatter(z.loc[seed],i+.13*(j-1),color=colors[j],label=seed if not i else None)
    a.set(yticks=range(3),yticklabels=list(families),title=c.title(),ylim=(2.8,-.5),xlabel='ΔAUC')
    a.axvline(0,color='gray',ls=':')
    a.legend(ncol=3,loc='lower right')
pool=pd.DataFrame(poolrows)
csv('pooling',pool)
image('pooling')
axes=panel(2,2,13,8,'Độ nhạy trên validation  •  Trung bình chỉ số theo ba seed, không chọn lại ngưỡng')
for i,k in enumerate(['ba','f1']):
    for j,c in enumerate(conds):
        a=axes[i,j]
        for n,m in enumerate(names[2:]):
            curve=sens.query('model==@m and condition==@c').groupby('threshold')[k].mean()
            a.plot(curve.index,curve,color=colors[n],label=m)
        a.set(title=c.title()+'  •  '+k.upper(),xlabel='Ngưỡng',ylabel=k.upper())
        a.legend(fontsize=7,ncol=2)
image('threshold_sensitivity')
totals=cost.groupby('family').agg(forward=('forward_pool_s','sum'),peak=('peak_mib','max'),first=('first_lr_s','sum'),mean=('mean_lr_s','sum')).loc[list(families)]
axes=panel(1,3,13,4,'Chi phí ghi nhận  •  Mỗi encoder trích xuất Raw một lần và Full ba lần')
for a,z,t in zip(axes.flat,[totals.forward/60,totals.peak,totals['first']+totals['mean']],['Forward và pooling (phút)','Đỉnh cấp phát (MiB)','Fit 12 probe (giây)']):
    bars=a.barh(z.index,z,color=colors[0],height=.6)
    a.bar_label(bars,fmt='%.1f',padding=4)
    a.set(title=t,xlim=(0,z.max()*1.25))
image('cost')

