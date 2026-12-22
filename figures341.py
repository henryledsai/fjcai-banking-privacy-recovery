from recovery341 import *
import b34_publish as chart
import matplotlib.pyplot as plt
from PIL import Image
def draw():
    assert read(C/'audit.json')['status']=='passed'
    chart.N=C
    (C/'figures').mkdir(exist_ok=True)
    m=load(C/'metrics_144.csv');q=load(C/'paired_main_72.csv');pc=load(C/'per_class_metrics.csv')
    for t in Y:chart.plot(t,m,q,pc)
    cv=load(D/'recovery_convergence.csv').sort_values('n_iter')
    fig,ax=plt.subplots(figsize=(10,5.6),layout='constrained')
    bars=ax.barh(range(len(cv)),cv.n_iter,color=['#156074' if t=='married' else '#a84b26' for t in cv.target])
    ax.set_yticks(range(len(cv)),[' · '.join(map(str,k)) for k in cv[K].itertuples(index=False,name=None)])
    ax.bar_label(bars,padding=4);ax.axvline(1000,color='#5a3642',ls='--',label='Giới hạn cũ 1.000')
    ax.set_xlim(0,cv.n_iter.max()*1.15);ax.set_title('Số vòng LBFGS đến khi hội tụ · giới hạn V2 là 5.000')
    ax.legend(loc='lower right');chart.export(fig,'recovery_iterations')
    for t in Y:
        z=m[m.target==t];old=load(OLD/'metrics_36.csv').query('target==@t')
        z=z.assign(method=z.family+' '+z.pooling)
        z=pd.concat([z,old.assign(method=old.model)])
        metric=cfg['primary'][t];fig,ax=plt.subplots(figsize=(10,6),layout='constrained')
        for c,offset,color in [('raw',-.14,'#16587c'),('full',.14,'#bb501b')]:
            g=z[z.condition==c].groupby('method')[metric]
            assert g.size().eq(3).all()
            ax.errorbar(g.mean(),np.arange(10)+offset,xerr=g.std(),ls='none',marker='o',color=color,capsize=3,label=c)
            ax.set_yticks(np.arange(10),g.mean().index)
        ax.set_xlabel(metric+' · trung bình ± SD mẫu, 3 seed');ax.set_title(chart.names[t]+' · so sánh với LR và HGB');ax.legend(loc='upper left',bbox_to_anchor=(1,1))
        ax.grid(axis='x',alpha=.2);chart.export(fig,t+'_vs_table')
    for path in (C/'figures').glob('*.png'):
        with Image.open(path) as im:assert round(im.info['dpi'][0])==300;im.verify()
    print('verified PNG',len(list((C/'figures').glob('*.png'))))
if __name__=='__main__':draw()
