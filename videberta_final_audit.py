from pathlib import Path
import json, hashlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
D=Path('runs/videberta_final_diagnostics_42')
B=D.parent/'videberta_stability_42'
def read(f):return json.loads(f.read_bytes())
def csv(f):return pd.read_csv(f,float_precision='round_trip')
meta=read(D/'manifest.json')
assert __debug__ and read(D/'progress.json')['stage']=='complete'
assert hashlib.sha256(Path('videberta_final_diagnostics.py').read_bytes()).hexdigest()==meta['source']
assert hashlib.sha256(Path('VIDEBERTA_STABILITY_PROTOCOL.md').read_bytes()).hexdigest()==meta['protocol']
assert len(csv(D/'summary.csv'))==4
y=np.array(meta['labels'])
arms={};reports=[];miles=[]
for c in ['raw','full']:
    for code in ['B','G','H']:
        f=(B if code=='B' else D)/f'{code}_{c}_1'
        g=csv(f/'steps.csv');e=csv(f/'eval.csv');q=read(f/'result.json')
        assert np.array_equal(g.step,np.arange(1,121)) and np.array_equal(e.step,np.arange(0,121,5))
        assert g.order.equals(csv(B/'B_raw_1/steps.csv').order)
        assert np.isfinite(e).all().all() and np.isfinite(g[g.step%5==0].select_dtypes('number')).all().all()
        assert (g.body_step.dropna()>0).all() and (g.head_step.dropna()>0).all()
        np.testing.assert_allclose(g.grad,np.hypot(g.backbone_grad,g.head_grad),rtol=2e-5)
        np.testing.assert_allclose(g.after,g.grad*g.coefficient,rtol=3e-5)
        assert (g.after<=1.0001).all() and g.clipped.eq(g.grad>1).all()
        if code!='B':
            params=read(f/'groups.json')
            body,head=[params[x] for x in ['backbone','head']]
            assert body['count']==183754752 and head['count']==592130
            assert not set(body['names'])&set(head['names'])
            assert body['lr']==(1e-5 if code=='G' else 5e-6) and head['lr']==1e-4
            assert g.backbone_lr.eq(body['lr']).all() and g.head_lr.eq(head['lr']).all()
        p=e[['p'+str(i) for i in range(16)]].to_numpy()
        assert np.array_equal(e.accuracy_half,((p>=.5)==y).mean(1))
        np.testing.assert_allclose(-np.where(y,np.log(p),np.log1p(-p)).mean(1),e.loss,atol=1e-6)
        drop=((e.accuracy_half.cummax()==1)&(e.accuracy_half<=.5)&(e.cls_dispersion<=.1*e.cls_dispersion.iloc[0])).any()
        ok=e.accuracy_half.tail().eq(1).all() and e.loss.iloc[-1]<=.7*e.loss.iloc[0] and e.loss.tail().mean()<e.loss.head().mean() and not drop
        assert ok==(q['status']=='pass')
        reports.append(dict(**q,train_loss=g.train_loss.mean(),backbone_grad=g.backbone_grad.mean(),head_grad=g.head_grad.mean(),body_step=g.body_step.mean(),head_step=g.head_step.mean(),relative_total=g.relative_init.iloc[-1],relative_body=g.body_relative.iloc[-1] if code!='B' else None,relative_head=g.head_relative.iloc[-1] if code!='B' else None,margin_sd=e.margin_sd.iloc[-1]))
        arms[code,c]=(g,e)
        miles.append(e[['step','loss','accuracy_half','margin_sd','sd','distinct','cls_dispersion']].assign(config=code,condition=c))
pd.DataFrame(reports).to_csv(D/'comparison_BGH.csv',index=False)
pd.concat(miles).to_csv(D/'milestones.csv',index=False)
F=D/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True})
for fields,title,file in [(['loss','accuracy_half'],'Ghi nhớ trên 16 dòng train · Eval','stability'),(['backbone_grad','head_grad'],'Chuẩn L2 trước clipping · Trung vị trượt 5 bước','gradients'),(['cls_dispersion','sd'],'Biểu diễn và xác suất · Eval','dispersion')]:
    fig,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained',sharey='row')
    fig.suptitle(title,weight='bold')
    names=dict(loss='Cross entropy',accuracy_half='Accuracy',backbone_grad='Backbone',head_grad='Pooler + classifier',cls_dispersion='Phân tán CLS',sd='SD xác suất')
    for axes,k in zip(axs,fields):
        for a,c in zip(axes,['raw','full']):
            for code,color in zip('BGH',['#465372','#ae4715','#007574']):
                g,e=arms[code,c];df=g if k in g else e
                a.plot(df.step,df[k].rolling(5,min_periods=1).median() if k in g else df[k],color=color,label=code)
            a.set(title=c.title()+' · '+names[k],xlabel='Bước cập nhật')
            if file!='stability':a.set_yscale('log')
            if k=='accuracy_half':a.set_ylim(-.02,1.05)
    axs[0,1].legend(loc='center left',bbox_to_anchor=(1,.5))
    path=F/(file+'.png')
    fig.savefig(path,dpi=300);plt.close(fig)
    with Image.open(path) as im:assert abs(im.info['dpi'][0]-300)<.2;im.verify()
(D/'audit.json').write_text(json.dumps(dict(verified=True,new_updates=480,new_runs=4,passed=sum(q['status']=='pass' for q in reports if q['config']!='B')),indent=2))
print('G/H audit passed')
