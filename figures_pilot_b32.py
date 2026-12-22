from pilot_b32 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
a=load('metrics_36.csv')
pc=load('per_class_metrics.csv')
g=load('monthly_ir_paired.csv')
base=load('baseline_comparison.csv')
colors=['#096997','#BB5325','#0A816E','#7A449C']
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.titleweight':'bold','text.color':'#163551','axes.titlecolor':'#163551','axes.axisbelow':True})
def chart(title,note,w,h,n):
    global fig,axes
    fig,axes=plt.subplots(1,n,figsize=(w,h),squeeze=False)
    axes=axes[0]
    fig.subplots_adjust(left=.1,right=.97,top=1-1.14/h,bottom=.8/h,wspace=.4)
    fig.text(.045,1-.32/h,title,fontsize=16,weight='bold')
    fig.text(.045,1-.66/h,note,fontsize=10)
def finish(name):
    fig.savefig(R/'figures'/(name+'.png'),dpi=300,bbox_inches='tight',pad_inches=.22)
    plt.close(fig)
chart('Kết quả pilot trên validation','Trung bình ± SD mẫu qua 3 seed. Hai đồ thị đầu dùng Macro F1. Đồ thị cuối dùng ROC-AUC.',14,5,3)
for ax,t,title,metric in zip(axes,T,['Mã hôn nhân','Nghề nghiệp','Nhóm số dư'],['macro_f1','macro_f1','roc_auc']):
    sub=a[a.target==t]
    for i,c in enumerate(['raw','full']):
        u=sub[sub.condition==c].groupby('model')[metric]
        x=u.mean().reindex(['LR','HGB'])
        ax.errorbar(x,[1.11-.22*i,.11-.22*i],xerr=u.std().reindex(x.index),fmt='o',capsize=4,lw=2,color=colors[i])
    ax.set_yticks([1,0],['LR','HGB']);ax.set_ylim(-.44,1.45)
    for i,r in enumerate(['train_prior','random_train_prior']):
        ax.axvline(base[(base.target==t)&(base.baseline==r)][metric].mean(),ls=['--',':'][i],lw=1.7,color=colors[2+i])
    ax.set_title(title);ax.set_xlabel('ROC-AUC' if t=='balance' else 'Macro F1')
    ax.grid(axis='x',alpha=.2)
    ax.set_xlim(*[(.185,.26),(.0,.42),(.48,.93)][T.index(t)])
fig.legend([Line2D([],[],color=c,ls=l,marker=m) for c,l,m in zip(colors,['-','-','--',':'],['o','o','',''])],
           ['Raw','Full','Tỷ lệ train','Rút ngẫu nhiên theo tỷ lệ train'],loc='lower center',ncol=4,frameon=False)
finish('primary')
for t,name in [('married','Mã hôn nhân'),('occupation','Nghề nghiệp')]:
    chart(name+' · F1 từng lớp','Mỗi điểm là trung bình 3 seed trên validation. Các lớp không được dự đoán có F1 bằng 0.',12,6,1)
    fig.subplots_adjust(left=.33 if t=='occupation' else .14)
    ax=axes[0]
    for j,(model,c) in enumerate([('LR','raw'),('LR','full'),('HGB','raw'),('HGB','full')]):
        sub=pc[(pc.target==t)&(pc.model==model)&(pc.condition==c)]
        z=sub.groupby(['code','label']).f1.mean()
        ax.scatter(z,np.arange(len(z))+.17*(j-1.5),s=30,color=colors[j],label=model+' '+c.title())
    ax.set_yticks(range(len(z)),z.index.get_level_values('label'))
    ax.set_xlim(-.015,.85);ax.set_xlabel('F1');ax.grid(axis='x',alpha=.2)
    fig.legend(loc='lower center',ncol=4,frameon=False)
    finish(t+'_per_class')
chart('Nhóm số dư · đóng góp dự đoán của monthly_ir','Hiệu ghép cặp ROC-AUC có trường trừ ROC-AUC bỏ trường trên cùng dòng validation. Mỗi điểm là một seed.',11,5,1)
fig.subplots_adjust(left=.16)
ax=axes[0]
for j,seed in enumerate(SEEDS):
    z=g[g.seed==seed].sort_values(['model','condition'])
    ax.scatter(z.roc_auc_delta,np.arange(4)+.19*(j-1),color=colors[j],label=str(seed),s=42)
ax.set_yticks(range(4),[r.model+' '+r.condition.title() for r in z.itertuples()])
ax.set_xlim(0,.033);ax.grid(axis='x',alpha=.25);ax.set_xlabel('ΔAUC monthly_ir')
fig.legend(loc='lower center',ncol=3,frameon=False)
finish('monthly_ir')
chart('Mã hôn nhân · phân phối thật và dự đoán','Tỷ trọng trung bình qua 3 seed. Hai mô hình dùng argmax với đủ 4 lớp.',11,5.3,1)
fig.subplots_adjust(left=.18)
ax=axes[0]
q=pc[pc.target=='married']
vals=[q[(q.model=='LR')&(q.condition=='raw')].groupby('code').support.mean().values]
for m,c in [('LR','raw'),('LR','full'),('HGB','raw'),('HGB','full')]:
    vals.append(q[(q.model==m)&(q.condition==c)].groupby('code').predicted.mean().values)
vals=np.array(vals)/160
left=np.zeros(5)
for i in range(4):
    ax.barh(np.arange(5),vals[:,i],left=left,label='Class '+str(i),color=colors[i])
    left+=vals[:,i]
ax.set_yticks(range(5),['Nhãn thật','LR Raw','LR Full','HGB Raw','HGB Full'])
ax.invert_yaxis();ax.set_xlabel('Tỷ lệ (%)');ax.set_xlim(0,100)
fig.legend(loc='lower center',ncol=4,frameon=False)
finish('married_distribution')

