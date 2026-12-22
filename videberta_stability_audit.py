"""Only train diagnostics, no inference or training."""
import json,hashlib
from pathlib import Path
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
S=Path('runs/videberta_stability_42')
O=S.parent/'videberta_sanity_42'/'diagnostic_replay'
def read(f):return json.loads(f.read_bytes())
def csv(f):return pd.read_csv(f,float_precision='round_trip')
def save(df,name):df.to_csv(S/(name+'.csv'),index=False)
assert __debug__ and read(S/'progress.json')['stage']=='complete'
meta=read(S/'manifest.json')
for f,k in [('videberta_stability.py','source'),('VIDEBERTA_STABILITY_PROTOCOL.md','protocol'),('videberta_pilot.py','pilot')]:assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==meta[k]
y=np.array(meta['labels'])
r=csv(S/'summary.csv')
assert len(r.query('attempt==1'))==12
order=None;milestones=[];records=[];checks=[];series={}
for q in r.itertuples():
    if q.status=='OOM':continue
    d=S/f'{q.config}_{q.condition}_{q.attempt}'
    a=csv(d/'steps.csv');e=csv(d/'eval.csv');types=read(d/'dtype.json')
    assert types['params']==types['gradient']==types['loss']=='torch.float32'
    assert types['autocast']==(q.config!='E')
    assert types['optimizer']['exp_avg']==types['optimizer']['exp_avg_sq']==['torch.float32']
    assert np.array_equal(a.step,np.arange(1,121)) and np.array_equal(e.step,np.arange(0,121,5))
    assert a.lr.eq(q.lr).all() and (a.after<=q.clip+1e-4).all()
    np.testing.assert_allclose(a.after,a.grad*a.coefficient,rtol=3e-5)
    assert a.clipped.eq(a.grad>q.clip).all()
    assert all(sorted(map(int,s.split()))==sorted(meta['ix']) for s in a.order)
    if order is None:order=a.order
    assert order.equals(a.order)
    sample=a[(a.step%5==0)|(a.step==1)]
    assert np.isfinite(sample.select_dtypes('number')).all().all()
    assert np.isfinite(e).all().all()
    assert (sample.head_step>0).all()
    assert ((sample.body_step==0) if q.config=='F' else (sample.body_step>0)).all()
    p=e[['p'+str(i) for i in range(16)]].to_numpy()
    assert np.array_equal(((p>=.5)==y).mean(1),e.accuracy_half)
    np.testing.assert_allclose(p.std(1),e.sd,atol=1e-12)
    np.testing.assert_allclose(-np.where(y,np.log(p),np.log1p(-p)).mean(1),e.loss,atol=1e-6)
    checks.append(dict(arm=d.name,changed=sample.changed.sum(),bf16_equal=sample.same_bf16.sum(),fraction=sample.same_bf16.sum()/sample.changed.sum(),avg_after=a.after.mean(),median_coeff=a.coefficient.median(),relative_final=a.relative_init.iloc[-1],sd_min=e.sd.min(),min_cls=e.cls_dispersion.min(),min_last5=e.accuracy_half.tail().min(),avg_loss_initial=e.loss.head().mean(),avg_loss_final=e.loss.tail().mean(),age_s=a.elapsed.iloc[-1]))
    if q.config=='A':
        old=csv(O/(q.condition+'_trace.csv'))
        oldsteps=csv(O/(q.condition+'_steps.csv'))
        overlap=e[e.step%10==0]
        records.append(dict(condition=q.condition,loss_max_abs=np.max(abs(old.loss.values-overlap.loss.values)),acc_max_abs=np.max(abs(old.accuracy_half.values-overlap.accuracy_half.values)),training_max_abs=np.max(abs(a.train_loss-oldsteps.loss)),grad_max_abs=np.max(abs(a.grad-oldsteps.norm))))
    z=e.drop(columns=['p'+str(i) for i in range(16)]).merge(a.drop(columns='order'),on='step',how='left')
    milestones.append(z[z.step.isin([0,10,30,60,90,120])].assign(arm=d.name))
    if q.attempt==1:series[q.config,q.condition]=(a,e)
save(pd.concat(milestones),'milestones');save(pd.DataFrame(checks),'checks');save(pd.DataFrame(records),'baseline_replay')
F=S/'figures';F.mkdir(exist_ok=True)
colors=dict(zip('ABCDEF',['#49566b','#008779','#2560ba','#be5524','#893885','#978020']))
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16,'axes.axisbelow':True,'font.size':10})
def finish(name):
    path=F/(name+'.png')
    plt.savefig(path,dpi=300);plt.close()
    with Image.open(path) as im:assert abs(im.info['dpi'][0]-300)<.2;im.verify()
for k,title,key in [('train_loss','Loss huấn luyện · Trung bình trượt 5 bước','loss'),('accuracy_half','Accuracy trên 16 mẫu train · Eval, ngưỡng 0,5','accuracy'),('grad','Chuẩn L2 trước clipping · Trung vị trượt 5 bước','gradient'),('clipped','Tỷ lệ clipping tích lũy','clipping'),('cls_dispersion','Độ phân tán tương đối của CLS · Eval','representation'),('sd','Độ lệch chuẩn xác suất · Eval','probability')]:
    fig,axes=plt.subplots(1,2,figsize=(12,4.6),layout='constrained',sharey=True)
    fig.suptitle(title+' · Seed 42',weight='bold',color='#1a344f')
    for ax,c in zip(axes,['raw','full']):
        for arm,col in colors.items():
            if (arm,c) not in series:continue
            a,e=series[arm,c]
            df=a if k in a else e
            v=df[k]
            if k=='train_loss':v=v.rolling(5,min_periods=1).mean()
            if k=='grad':v=v.rolling(5,min_periods=1).median()
            if k=='clipped':v=v.expanding().mean()
            ax.plot(df.step,v,color=col,label=arm,lw=1.5,alpha=.9,ls='--' if arm in 'EF' else '-')
        if k in ('grad','sd','cls_dispersion'):ax.set_yscale('log')
        if k in ('accuracy_half','clipped'):ax.set_ylim(-.03,1.05)
        ax.set(title=c.title(),xlabel='Bước AdamW',xticks=np.arange(0,121,20))
    axes[1].legend(loc='center left',bbox_to_anchor=(1,0.5))
    finish(key)
fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
for ax,k,title in zip(axes,['train_s','peak_mib'],['Thời gian train (giây)','Đỉnh cấp phát PyTorch (MiB)']):
    r.query("attempt==1").pivot(index='config',columns='condition',values=k)[['raw','full']].plot.bar(ax=ax,rot=0,color=['#076782','#c75a24'])
    ax.set(title=title,xlabel='Cấu hình',ylim=(0,r[k].max()*1.27))
    ax.legend(ncol=2)
finish('cost')
print('audit passed',len(checks),records)
