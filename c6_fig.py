from c6_sources import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
plt.rcParams.update({'font.size':9,'axes.titleweight':'bold','axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#a4b2bd','axes.prop_cycle':plt.cycler(color=['#165682','#c45825','#008672','#65498d']),'svg.fonttype':'none'})
def panels(n=2):
 global fig,ax
 fig,ar=plt.subplots(n//2,2,figsize=(11,5 if n==2 else 11),squeeze=False)
 ax=ar.ravel();fig.subplots_adjust(top=.77 if n==2 else .87,bottom=.2 if n==2 else .09,left=.14,right=.96,hspace=.6,wspace=.48)
 for g in ax:g.grid(axis='y',alpha=.2);g.set_axisbelow(True)
 return ax
def finish(k,title,note,src):
 fig.suptitle(f'{k:02}    {title}',x=.04,y=.97,ha='left',fontsize=15,fontweight='bold',color='#183952')
 fig.text(.04,.875 if len(ax)==2 else .923,note,color='#395568')
 fig.text(.04,.025,'C6.1.0    /    '+src,fontsize=8,color='#40596b')
 for ext in ['png','svg']:fig.savefig(F/f'{k:02}.{ext}',dpi=300)
 plt.close(fig)
b=table('summary_120')
tasks=['Geographic','Gender','Age Group','Balance Group','Encoded Marital Status','Occupation']
labels=['Địa lý','Giới','Tuổi ≥ 50','Nhóm số dư','Mã hôn nhân','Nghề nghiệp']
for g,t,l in zip(panels(6),tasks,labels):
 d=b[b.target==t].pivot(index='method',columns='condition',values='mean').sort_values('Full')
 y=np.arange(len(d));g.hlines(y,d.Raw,d.Full,color='#859bae')
 for col,marker in [('Raw','o'),('Full','x')]:g.scatter(d[col],y,label=col,marker=marker,s=21)
 g.set(yticks=y,yticklabels=[s.replace('HistGradientBoosting','HGB').replace('Logistic Regression','LR') for s in d.index],title=l,xlabel='Macro F1' if t in tasks[4:] else 'ROC-AUC')
 g.tick_params(axis='y',labelsize=7);g.xaxis.set_major_locator(MaxNLocator(5))
fig.legend(*ax[0].get_legend_handles_labels(),loc='upper right',ncol=2,bbox_to_anchor=(.97,.97))
finish(1,'V1 · Mười phương pháp trên từng thuộc tính','Trung bình ba seed. Mỗi ô dùng trục riêng. Dấu tròn và dấu chéo có thể trùng nhau.','B4 · summary_120.csv')
for g,t,l in zip(panels(6),tasks,labels):
 z=table('b4_method_contrasts');z=z[(z.target==t)&z.comparison.str.endswith('Mean - First')].copy()
 for j,c in enumerate(['Raw','Full']):
  u=z[z.condition==c];g.bar(np.arange(4)+.35*(j-.5),u.difference,.35,label=c)
 g.set(title=l,xticks=range(4),xticklabels=['PhoBERT','ViDeBERTa','XLM-R','mDeBERTa'],ylabel='Δ Macro F1' if t in tasks[4:] else 'Δ AUC');g.axhline(0,c='#333',lw=.7)
fig.legend(*ax[0].get_legend_handles_labels(),loc='upper right',ncol=2,bbox_to_anchor=(.97,.97))
finish(2,'Frozen encoder · Chênh lệch giữa hai cách pooling','Mean trừ First trên cùng encoder. Số dương cho thấy Mean suy luận tốt hơn.','B4 · b4_method_contrasts.csv')
for g,t,l in zip(panels(),['geography','churn'],['Suy luận địa lý','Churn hồi cứu']):
 c=table('c52_bootstrap_intervals');z=c[(c.task==t)&(c.metric=='auc')]
 g.errorbar(z.delta,[1,0],xerr=[z.delta-z.delta_lo,z.delta_hi-z.delta],fmt='o',capsize=5)
 g.set(yticks=[1,0],yticklabels=z.model,title=l,xlabel='Δ ROC-AUC',ylim=(-.5,1.5));g.xaxis.set_major_locator(MaxNLocator(5))
 if t=='churn':g.axvline(0,color='grey',ls=':')
finish(3,'Độ bền nội bộ · V2 Candidate A trừ V1 Full','CI 95% ghép theo dòng trên 15 fold. Hai thang ngang khác nhau.','C5.2 · c52_bootstrap_intervals.csv')
for g,m in zip(panels(),['LR','HGB']):
 z=table('c52_fold_summary');z=z[(z.task=='geography')&(z.model==m)]
 for i,u in z.groupby('repeat'):g.scatter(u.geography,u.churn,label=f'Lần {i}')
 g.axhline(0,ls=':',c='#555');g.set(title=m,xlabel='Δ AUC địa lý',ylabel='Δ AUC churn',xlim=(-.06,-.031),ylim=(-.002,.0034));g.legend(ncol=3,fontsize=8)
finish(4,'Đánh đổi theo từng fold ngoài','Cùng fold và mô hình. Bên trái và phía trên là hướng mong muốn. Không gộp validation C4.','C5.2 · c52_fold_summary.csv')
for g,m in zip(panels(),['LR','HGB']):
 z=table('c52_cost_summary')
 for q in 'AB':
  u=z[(z.model==m)&(z.policy==q)]
  g.plot(u.ratio,u.delta_1000,'o-',label=q);g.fill_between(u.ratio,u.lo,u.hi,alpha=.12)
 g.set(title=m,xlabel='Chi phí FN / chi phí FP',ylabel='Δ chi phí / 1.000 dòng',xticks=[1,2,5,10,20],ylim=(-31,7));g.legend();g.axhline(0,ls=':',c='grey')
finish(5,'Chi phí churn giả định','A dùng ngưỡng riêng, B giữ ngưỡng V1. Chi phí một FP bằng 1. Vùng tô là CI biên 95% tại từng tỷ lệ.','C5.2 · c52_cost_summary.csv')
for g,t,l in zip(panels(6),['geography','gender','age','balance','married','occupation'],labels):
 u=table('c53_primary');u=u[(u.task==t)&u.method.isin(['LR','HGB','random' if t in ['married','occupation'] else 'prior'])].sort_values('method')
 g.hlines([0,1,2],u.lo,u.hi,color='#165682');g.scatter(u['mean'],[0,1,2])
 g.set(title=l,yticks=[0,1,2],yticklabels=u.method,ylim=(-.5,2.5),xlabel='Macro F1' if t in ['married','occupation'] else 'ROC-AUC');g.xaxis.set_major_locator(MaxNLocator(5))
finish(6,'Candidate A · Suy luận và đối chứng','CI 95% theo dòng. Nhóm số dư ẩn dùng 18 cột. Các đích khác dùng 20 cột. Địa lý dùng lại kết quả C5.2.','C5.3 · c53_primary.csv')
g,h=panels();z=table('c53_direct_balance')
for k,l in [('low_high','Thấp → cao'),('high_low','Cao → thấp')]:g.plot(range(1,16),100*z[k],'o-',label=l)
g.set(xlabel='Fold theo lần lặp',ylabel='% toàn fold',title='Hai hướng chuyển nhóm');g.legend()
u=table('c53_distance').groupby('band').rate.mean()*100
h.bar(range(6),u);h.set(title='Đổi nhóm theo khoảng cách đến trung vị',xticks=range(6),xticklabels=['0–1','1–5','5–10','10–25','25–50','50–100'],xlabel='Khoảng phân vị train (%)',ylabel='% trong nhóm')
finish(7,'Số dư trực tiếp · Độ nhạy quanh trung vị','Dùng balance có nhiễu trên bản phát hành 20 trường. Không huấn luyện mô hình ở nhánh này.','C5.3 · c53_direct_balance.csv + c53_distance.csv')
g,h=panels();z=table('paper_122').groupby('table').recheck.agg(['sum','size'])
g.bar(z.index,z['sum'],label='Khớp');g.bar(z.index,z['size']-z['sum'],bottom=z['sum'],label='Khác');g.set(xlabel='Bảng trong bản thảo',ylabel='Số giá trị',title='Đối chiếu 122 giá trị');g.legend()
u=table('paper_122').query("table=='VI'").pivot(index=['model','seed'],columns='metric',values=['published','reconstructed'])
for j,(k,l) in enumerate([('published','Bài báo'),('reconstructed','Tái dựng')]):
 d=u[k];h.errorbar(d.delta_auc,np.arange(6)+.2*(j-.5),xerr=[d.delta_auc-d.lower_95,d.upper_95-d.delta_auc],fmt='o',label=l,capsize=2)
h.axvline(0,c='gray',ls=':');h.set(yticks=range(6),yticklabels=[f'{m} · {s}' for m,s in u.index],xlabel='Δ AUC Full − Raw',title='Bảng VI · CI 95% địa lý');h.legend(loc='lower right',fontsize=7)
finish(8,'Bài báo và bản tái dựng','Đối chiếu theo độ chính xác in trong từng bảng. Mỗi khoảng điều kiện trên một mô hình và seed.','Bảng IV–VIII · paper_122.csv')
