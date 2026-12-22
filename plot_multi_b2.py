"""B2 figures from saved tables only."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve,precision_recall_curve
from multi_b2 import R,load
dest=R/'figures'
dest.mkdir(exist_ok=False)
m=load('metrics_24.csv')
t=load('test_probabilities.csv.gz')
ci=load('paired_intervals_12.csv')
dist=load('label_distribution.csv')
navy='#17344D'
colors=['#2167AD','#D26932','#008374','#803A87']
targets=['gender_female','age_ge50']
titles=['Giới tính · nữ','Nhóm tuổi · từ 50']
pairs=[('LR','raw'),('LR','full'),('HGB','raw'),('HGB','full')]
names=[a+' '+b.title() for a,b in pairs]
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#BDC9D0','axes.titleweight':'bold','text.color':navy,'axes.labelcolor':navy,
 'xtick.color':navy,'ytick.color':navy,'axes.titlecolor':navy,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True})
def start(title,note,rows=1,cols=2,size=(11,5)):
    global fig,axes
    fig,axes=plt.subplots(rows,cols,figsize=size,squeeze=False)
    fig.subplots_adjust(top=1-1.1/size[1],bottom=.76/size[1],left=.085,right=.97,wspace=.29,hspace=.48)
    fig.text(.05,1-.34/size[1],title,weight='bold',fontsize=16)
    fig.text(.05,1-.62/size[1],note,fontsize=10)
    if rows==1:
        for a,title in zip(axes[0],titles): a.set_title(title,loc='left',fontsize=11)
def finish(file,legend=()):
    if legend:
        fig.legend([Line2D([0],[0],color=c,lw=3) for c in colors],legend,loc='lower center',ncol=len(legend),frameon=False)
    fig.savefig(dest/(file+'.png'),dpi=300,bbox_inches='tight',pad_inches=.18)
    plt.close(fig)
def sub(d,i,j):
    return d[(d.target==targets[i])&(d.model==pairs[j][0])&(d.condition==pairs[j][1])]
start('ROC-AUC trên tập test','Trung bình ba seed và ± 1 SD mẫu. Hai đồ thị dùng thang đo khác nhau.')
for i,a in enumerate(axes[0]):
    for j in range(4):
        y=sub(m,i,j).roc_auc
        a.errorbar(y.mean(),3-j,xerr=y.std(),color=colors[j],fmt='o',capsize=4,lw=2)
        a.text(y.mean(),3-j+.19,f'{y.mean():.5f}',ha='center')
    a.set_yticks(range(4),names[::-1])
    a.set_ylim(-.5,3.6)
    a.set_xlim(*[(.488,.507),(.688,.702)][i])
    if not i: a.axvline(.5,ls=':',color=navy)
finish('roc_auc_comparison')
start('Raw và Full theo từng phân hoạch','ROC-AUC test của cùng mô hình trên cùng dòng. Đường nét đứt biểu thị hai giá trị bằng nhau.')
for i,a in enumerate(axes[0]):
    limits=[(.489,.506),(.689,.702)][i]
    a.plot(limits,limits,ls='--',color=navy,alpha=.6)
    for j,model in enumerate(['LR','HGB']):
        z=ci[(ci.target==targets[i])&(ci.model==model)].sort_values('seed')
        a.scatter(z.raw,z.full,color=colors[j],s=50)
        for x in z.itertuples():
            a.annotate(str(x.seed),(x.raw,x.full),xytext=(6,[-10,0,9][x.seed-42]),textcoords='offset points',fontsize=8)
    a.set(xlim=limits,ylim=limits,xlabel='Raw',ylabel='Full')
finish('raw_vs_full',['LR','HGB'])
start('Thay đổi ROC-AUC khi áp dụng Full','Full trừ Raw theo seed. Giá trị âm biểu thị khả năng phân biệt giảm.')
for i,a in enumerate(axes[0]):
    for j,model in enumerate(['LR','HGB']):
        z=ci[(ci.target==targets[i])&(ci.model==model)].sort_values('seed')
        a.bar(np.arange(3)+.34*(j-.5),z.delta_auc,.33,color=colors[j])
    a.axhline(0,color=navy,lw=.9)
    a.set_xticks(range(3),['Seed 42','Seed 43','Seed 44'])
finish('delta_auc',['LR','HGB'])
start('Khoảng bootstrap 95% của ΔAUC','200 lần lấy mẫu ghép cặp theo lớp cho mỗi hàng. Chưa hiệu chỉnh đa so sánh.',size=(12,5.5))
for i,a in enumerate(axes[0]):
    z=ci[ci.target==targets[i]].sort_values(['model','seed'],ascending=[True,False])
    for j,x in enumerate(z.itertuples()):
        color=colors[int(x.model=='HGB')]
        a.hlines(j,x.lower_95,x.upper_95,color=color,lw=2)
        a.scatter(x.delta_auc,j,color=color,s=34)
    a.axvline(0,color=navy,ls='--',lw=1)
    a.set_yticks(range(6),[f'{x.model} · {x.seed}' for x in z.itertuples()])
    a.set_xlabel('ROC-AUC Full − Raw')
    a.tick_params(axis='x',labelsize=8)
finish('bootstrap_intervals')
for roc in [True,False]:
    start('Đường ROC trên test' if roc else 'Đường precision–recall trên test',
          'Seed 42 để minh họa. Điểm đối chiếu là đường chéo.' if roc else 'Seed 42 để minh họa. Đường ngang là tỷ lệ dương thực tế.')
    for i,a in enumerate(axes[0]):
        for j in range(4):
            z=sub(t[t.seed==42],i,j)
            if roc: x,y,_=roc_curve(z.label,z.probability)
            else: y,x,_=precision_recall_curve(z.label,z.probability)
            a.plot(x,y,color=colors[j],lw=1.35,alpha=.85,ls='--' if j%2 else '-')
        if roc: a.plot([0,1],[0,1],ls=':',color=navy)
        else: a.axhline(z.label.mean(),color=navy,ls=':')
        a.set(xlim=(0,1),ylim=(0,1.02),xlabel='Tỷ lệ dương giả' if roc else 'Recall',ylabel='Tỷ lệ dương thật' if roc else 'Precision')
    finish('roc_curves' if roc else 'precision_recall_curves',names)
start('Ma trận nhầm lẫn trên tập test','Hàng là nhãn thật, cột là dự đoán. Mỗi ô đồ thị gồm 16.000 dòng. Ngưỡng cố định từ validation.',6,4,(12,15))
for i,target in enumerate(targets):
    for k,seed in enumerate([42,43,44]):
        for j in range(4):
            a=axes[3*i+k,j]
            z=sub(m[m.seed==seed],i,j).iloc[0]
            mat=np.array([[z.tn,z.fp],[z.fn,z.tp]],int)
            a.grid(False)
            a.imshow(mat,cmap='Blues',vmin=0,vmax=9000,aspect='auto')
            for (u,v),n in np.ndenumerate(mat):
                a.text(v,u,str(n),ha='center',va='center',color='white' if n>4900 else navy,weight='bold')
            a.set_xticks([0,1]); a.set_yticks([0,1])
            if j==0:a.set_ylabel(('Giới tính' if i==0 else 'Tuổi')+' · '+str(seed))
            if i+k==0:a.set_title(names[j])
finish('confusion_matrices')
start('Phân phối xác suất test','Seed 42. Tỷ trọng theo lớp thật trong các khoảng rộng 0,02. Nét đứt là ngưỡng validation.',2,4,(13,7))
for i in range(2):
    for j in range(4):
        a=axes[i,j]
        z=sub(t[t.seed==42],i,j)
        for y in [0,1]:
            p=z[z.label==y].probability
            a.hist(p,bins=np.linspace(0,1,51),weights=np.ones(len(p))/len(p),histtype='step',color=colors[y],lw=1.8)
        a.axvline(z.threshold.iloc[0],ls='--',color=navy)
        a.set_xlim(0,1)
        if not j:a.set_ylabel(titles[i])
        if not i:a.set_title(names[j])
finish('probability_distributions',['Lớp 0','Lớp 1'])
start('Phân phối nhãn dương','Tỷ lệ phần trăm theo phân hoạch kế thừa từ địa lý và churn. Trục tung được thu hẹp để thấy dao động.')
for i,a in enumerate(axes[0]):
    for j,part in enumerate(['train','validation','test']):
        z=dist[(dist.target==targets[i])&(dist.partition==part)]
        a.plot(z.seed,z.rate*100,'o-',color=colors[j])
    a.set_xticks([42,43,44]); a.set_ylabel('Tỷ lệ dương (%)')
finish('label_distribution',['Train','Validation','Test'])
start('Độ ổn định ROC-AUC test qua ba seed','Mỗi seed thay đổi cả phân hoạch, token và nhiễu. Các tập test có thể trùng dòng.')
for i,a in enumerate(axes[0]):
    for j in range(4):
        z=sub(m,i,j).sort_values('seed')
        a.plot(z.seed,z.roc_auc,marker='o' if j%2 else 's',ls='--' if j%2 else '-',color=colors[j])
    a.set_xticks([42,43,44])
    if i==0:a.axhline(.5,color=navy,ls=':')
finish('seed_stability',names)
