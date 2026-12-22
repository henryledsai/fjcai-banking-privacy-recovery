from results_b33 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from io import BytesIO
import hashlib
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlepad':12,'axes.prop_cycle':plt.cycler(color=['#205580','#d75c29','#188672','#8e5298'])})
titles=['Mã hôn nhân · Macro F1','Nghề nghiệp · Macro F1','Nhóm số dư · ROC-AUC']
def panel(n=3,h=4):
    return plt.subplots(1,n,figsize=(4.7*n,h),layout='constrained')
def export(fig,name):
    out=BytesIO()
    fig.savefig(out,format='png',dpi=300,bbox_inches='tight')
    path=O/'figures'/(name+'.png');path.parent.mkdir(exist_ok=True)
    if path.exists():assert sha(path)==hashlib.sha256(out.getvalue()).hexdigest()
    else:
        temp=path.with_suffix('.tmp');temp.write_bytes(out.getvalue());temp.rename(path)
    plt.close(fig)
def forest(ax,z,title):
    z=z.sort_values(['model','seed'])
    ax.axvline(0,color='grey',ls='--',lw=1)
    for i,r in enumerate(z.itertuples()):
        color='#205580' if r.model=='LR' else '#d75c29'
        ax.plot([r.lower,r.upper],[i,i],color=color,lw=2)
        ax.scatter(r.delta,i,color=color,s=22)
    ax.set_yticks(range(len(z)),z.model+' · '+z.seed.astype(str))
    ax.set_title(title);ax.xaxis.set_major_locator(MaxNLocator(4));ax.grid(axis='x',alpha=.18)
def draw():
    cfg=verify();main=table('metrics_36.csv');pc=table('per_class_metrics.csv');pa=table('paired_main_18.csv')
    for kind in ['raw_full','delta','paired_ci','baseline','stability']:
        fig,axs=panel(h=4.5)
        for t,title,ax in zip(T,titles,axs):
            z=main.query('target==@t');metric=cfg['primary'][t];p=pa.query('target==@t')
            ax.set_title(title);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
            if kind=='paired_ci':forest(ax,p,title);ax.set_xlabel('Full − Raw · CI 95%')
            elif kind=='delta':
                ax.axhline(0,color='grey',lw=1)
                for m in ['LR','HGB']:
                    u=p[p.model==m];ax.plot(u.seed,u.delta,'o-',label=m)
                ax.set_xticks(SEEDS);ax.set_xlabel('Seed · Full − Raw');ax.legend()
            elif kind=='stability':
                for (m,c),r in z.groupby(['model','condition']):
                    ax.plot(r.seed,r[metric],marker='o',label=m+' '+c)
                ax.set_xticks(SEEDS);ax.set_xlabel('Seed');ax.legend(fontsize=8,ncol=2)
            else:
                r=z.groupby(['model','condition'])[metric]
                names=['HGB Full','HGB Raw','LR Full','LR Raw'];val=list(r.mean());err=list(r.std())
                if kind=='baseline':
                    base=table('baselines.csv').query('target==@t').groupby('baseline')[metric]
                    names+=['Đa số','Rút theo prior','Prior'];val+=list(base.mean());err+=list(base.std())
                ax.barh(names,val,xerr=err,color=['#d75c29','#205580']*2+['#188672']*3,capsize=3)
                ax.set_xlim(0,1);ax.set_xlabel('Trung bình ± SD mẫu')
        export(fig,kind)
    for t,k,title in zip(T,[4,10],titles):
        fig,axs=plt.subplots(2,2,figsize=(11,9),layout='constrained')
        for ax,(m,c) in zip(axs.flat,[(m,c) for m in ['LR','HGB'] for c in ['raw','full']]):
            cm=sum(table(f'confusion_matrices/{t}_primary_{m}_{c}_{s}.csv').values[:,:k] for s in SEEDS)
            q=cm/cm.sum(1,keepdims=True)
            im=ax.imshow(q,vmin=0,vmax=1,cmap='Blues')
            for i,j in np.ndindex(k,k):
                ax.text(j,i,f'{100*q[i,j]:.1f}',ha='center',va='center',fontsize=8,color='white' if q[i,j]>.55 else '#152c41')
            ax.set(xticks=range(k),yticks=range(k),xlabel='Mã dự đoán',ylabel='Mã thật',title=m+' · '+c)
        fig.suptitle(title.split(' ·')[0]+' · % từng hàng, cộng số đếm 3 seed có giao nhau')
        export(fig,t+'_cm')
    for v in ['f1','predicted_share']:
        fig,axs=panel(2)
        for ax,t,title in zip(axs,T,titles):
            a=pc.query('target==@t')
            for (m,c),r in a.groupby(['model','condition']):
                u=r.groupby('code')[v].mean()
                ax.plot(u.index,u,marker='o',label=m+' '+c)
            ax.set_xticks(u.index);ax.set_ylim(-.03,1.05);ax.set_title(title.split(' ·')[0]);ax.legend(fontsize=8)
            ax.set_xlabel('Mã lớp');ax.set_ylabel('F1 trung bình' if v=='f1' else 'Tỷ lệ dự đoán trung bình')
        export(fig,v)
    fig,axs=panel(h=4.4)
    for ax,c in zip(axs,['raw','full']):
        forest(ax,table('paired_monthly_ir_12.csv').query('condition==@c'),c.upper()+' · Có − bỏ monthly_ir')
    forest(axs[2],table('paired_ablation_raw_full_6.csv'),'Bỏ monthly_ir · Full − Raw')
    for ax in axs:ax.set_xlabel('Δ ROC-AUC · CI 95%')
    export(fig,'monthly_ir')
    for kind in ['roc','pr','distribution']:
        fig,axs=panel(2)
        for ax,m in zip(axs,['LR','HGB']):
            for c,color in zip(['raw','full'],['#205580','#d75c29']):
                for s,style in zip(SEEDS,['-','--',':']):
                    a=loadprob(f'balance_primary_{m}_{c}_{s}',cfg)
                    if kind=='distribution':
                        q,bins=np.histogram(a.p1,bins=30,range=(0,1))
                        x=(bins[1:]+bins[:-1])/2;y=q/len(a)
                        ax.set(xlabel='p1',ylabel='Tỷ lệ trong khoảng')
                    elif kind=='pr':
                        y,x,_=sm.precision_recall_curve(a.label,a.p1)
                        ax.set(xlabel='Recall',ylabel='Precision')
                    else:
                        x,y,_=sm.roc_curve(a.label,a.p1)
                        ax.set(xlabel='FPR',ylabel='TPR')
                    ax.plot(x,y,style,color=color,label=f'{c} · {s}',lw=1.3)
            ax.set_title('Nhóm số dư · '+m);ax.legend(fontsize=8,ncol=2)
        export(fig,'balance_'+kind)
if __name__=='__main__':
    with guard():draw()
