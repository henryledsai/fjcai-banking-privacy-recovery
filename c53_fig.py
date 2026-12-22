from c53_eval import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.edgecolor':'#a7b7c1','axes.prop_cycle':plt.cycler(color=['#1d5684','#c45124','#208474','#745398','#797e85']),'svg.fonttype':'none'})
def panels(n=2):
 global f,ax
 f,a=plt.subplots(n//2,2,figsize=(10,4.9 if n==2 else (10 if n==6 else 8)),squeeze=False)
 ax=a.ravel();f.subplots_adjust(top=.77 if n==2 else .86,bottom=.19 if n==2 else .115,left=.097,right=.96,hspace=.61,wspace=.32)
 for g in ax:g.grid(axis='y',alpha=.23);g.set_axisbelow(True)
 return ax
def finish(i,title,detail,source='fold_metrics'):
 f.suptitle(f'{i:02}   {title}',x=.045,y=.975,ha='left',fontsize=15,fontweight='bold',color='#153856')
 f.text(.045,.885 if len(ax)==2 else .92,detail,color='#415874')
 f.text(.045,.023,'C5.3   /   Candidate A    •    15 fold ngoài    •    '+source+'.csv',color='#476581',fontsize=8)
 for ext in ['svg','png']:f.savefig(figs/f'{i:02}.{ext}',dpi=300)
 plt.close(f)
tasks53=['geography','age','gender','balance','occupation','married']
names=dict(zip(tasks53,['Địa lý','Tuổi ≥ 50','Giới','Số dư ẩn','Nghề','Mã hôn nhân']))
v=get53('fold_metrics').query("part=='outer'")
p=get53('primary')
def metric(t):return 'ROC-AUC' if K53[t]==2 else 'Macro F1'
def folds(g,t,field='primary'):
 for m in models:
  u=v[(v.task==t)&(v.method==m)]
  g.plot(range(1,16),u[field],marker='o',ms=3,label=m)
 for x0 in [5.5,10.5]:g.axvline(x0,ls=':',color='grey')
 g.set(title=names[t],xticks=[1,3,5,7,9,11,13,15],xlabel='Fold theo lần lặp',ylabel=metric(t) if field=='primary' else field);g.legend(ncol=2,fontsize=8)
for g,ts in zip(panels(),[tasks53[:4],tasks53[4:]]):
 for j,m in enumerate(models):
  u=p[p.method==m].set_index('task').loc[ts]
  g.bar(np.arange(len(ts))+.36*(j-.5),u['mean'],.36,label=m)
 g.set(xticks=range(len(ts)),xticklabels=[names[t] for t in ts],ylabel=metric(ts[0]),ylim=(0,1 if len(ts)==4 else .5));g.legend(ncol=2)
 if len(ts)==4:g.axhline(.5,ls='--',c='#666666')
finish(1,'Rủi ro suy luận còn lại trên sáu thuộc tính','Đọc riêng hai thước đo. Số dư ẩn dùng 18 trường, các nhiệm vụ còn lại dùng 20 trường.','primary')
for g,t in zip(panels(),tasks53[:2]):folds(g,t)
finish(2,'Địa lý và nhóm tuổi','Địa lý dùng lại kết quả C5.2. Các vạch dọc phân cách ba lần lặp.')
for i,t,field in [(3,'gender','balanced_accuracy'),(4,'occupation','macro_auc_ovr'),(5,'married','majority_share'),(8,'balance','balanced_accuracy')]:
 g,a=panels();folds(g,t);folds(a,t,field)
 if i==3:g.axhline(.5,ls='--',c='grey')
 if i==5:a.set_ylim(.98,1.002)
 finish(i,names[t]+' · Chỉ số chính và kiểm tra bổ sung',['Đường đứt ngang ở AUC 0,5 là mốc xếp hạng ngẫu nhiên.','Macro F1 dùng argmax. AUC OvR đánh giá thứ hạng riêng từng lớp.','Trục phải phóng to tỷ lệ dự đoán mã đa số của train.','Đã chặn balance và balance_income_ratio. Giữ monthly_ir.'][[3,4,5,8].index(i)])
cm=get53('confusion_matrices').query("part=='outer'")
for g,(t,m) in zip(panels(4),itertools.product(['married','occupation'],models)):
 u=cm[(cm.task==t)&(cm.method==m)].groupby(['actual','predicted'])['count'].sum().unstack()
 mat=100*u.values/u.sum(1).values[:,None];k=len(u)
 g.imshow(mat,cmap='Blues',vmin=0,vmax=100,aspect='auto');g.grid(False)
 for x,y in np.ndindex(k,k):g.text(y,x,f'{mat[x,y]:.1f}',ha='center',va='center',fontsize=7,color='white' if mat[x,y]>58 else '#153856')
 g.set(title=names[t]+' · '+m,xticks=range(k),yticks=range(k),xlabel='Mã dự đoán',ylabel='Mã thật')
finish(6,'Ma trận nhầm lẫn đa lớp','Phần trăm theo hàng trên tổng lượt dự đoán. Mã nghề theo thứ tự NFC trong class_summary.csv.','confusion_matrices')
cs=get53('class_summary')
for g,t in zip(panels(),['married','occupation']):
 for j,m in enumerate(models):
  b=cs[(cs.task==t)&(cs.method==m)]
  g.bar(b.class_id+.38*(j-.5),b.f1,.38,label=m)
 g.set(title=names[t],ylabel='F1 trung bình',xticks=range(K53[t]),xlabel='Mã lớp',ylim=(0,1));g.legend()
finish(7,'Khả năng dự đoán từng lớp','Trung bình F1 của từng lớp trên 15 fold. Lớp không được dự đoán nhận F1 bằng 0.','class_summary')
a=get53('direct_balance')
for g,k in zip(panels(),[['mae','median_ae','rmse'],['pearson','spearman']]):
 for col in k:g.plot(range(1,16),a[col],marker='o',ms=3,label=col)
 g.set(xlabel='Fold liên tiếp',ylabel='Đơn vị gốc' if k[0]=='mae' else 'Tương quan');g.legend(ncol=2);g.ticklabel_format(axis='y',useOffset=False,style='plain')
finish(9,'Số dư phát hành · Độ lệch và tương quan','So sánh số dư gốc với giá trị nhiễu trên cùng dòng. Đơn vị tiền tệ chưa xác minh.','direct_balance')
g,h1=panels();z=get53('relative_error').groupby('lower_pct').n.sum()
g.bar(np.arange(len(z)),100*z/z.sum());g.set(xticks=range(len(z)),xticklabels=z.index,xlabel='Cận dưới của khoảng (%)',ylabel='% lượt',title='Tần suất theo khoảng')
q=['rel_q50','rel_q90','rel_q95','rel_q99'];h1.bar(['50','90','95','99'],a[q].mean()*100,color='#208474');h1.set(title='Phân vị trung bình',ylabel='Sai lệch (%)',xlabel='Phân vị')
finish(10,'Phân bố sai lệch tương đối tuyệt đối','Cận trên bằng cận dưới kế tiếp, khoảng cuối mở rộng đến vô cực. Mẫu số là trị tuyệt đối số dư gốc khác 0.','relative_error.csv + direct_balance')
g,h1=panels()
for k,l in zip(['low_high','high_low'],['Thấp → cao','Cao → thấp']):g.plot(range(1,16),a[k]*100,'o-',ms=3,label=l)
g.legend();g.set(xlabel='Fold liên tiếp',ylabel='% toàn fold')
b=get53('distance').groupby('band').rate.mean()*100
h1.bar(range(6),b);h1.set(xticks=range(6),xticklabels=['0–1','1–5','5–10','10–25','25–50','50–100'],xlabel='Khoảng phân vị train (%)',ylabel='% đổi trong nhóm')
finish(11,'Chuyển nhóm quanh trung vị train','Bên phải phân nhóm theo khoảng cách tuyệt đối tới trung vị. Nhóm gần nhất nằm bên trái.','direct_balance.csv + distance')
for g,t in zip(panels(6),tasks53):
 b=p[(p.task==t)&p.method.isin(models)]
 g.errorbar(b['mean'],[1,0],xerr=[b['mean']-b.lo,b.hi-b['mean']],fmt='o',capsize=5)
 g.set(title=names[t],xlabel=metric(t),yticks=[1,0],yticklabels=models,ylim=(-.5,1.5));g.locator_params(axis='x',nbins=5);g.ticklabel_format(axis='x',useOffset=False)
finish(12,'Khoảng tin cậy biên 95%','2.000 mẫu ghép theo dòng. Mỗi ô dùng thang riêng.','bootstrap_intervals')
for g,t in zip(panels(6),tasks53):folds(g,t)
finish(13,'Độ ổn định qua ba lần lặp','Mỗi đoạn giữa hai vạch dọc gồm năm fold. Không coi các điểm độc lập.')
for g,t in zip(panels(6),tasks53):
 b=p[p.task==t].set_index('method').loc[methods]
 g.bar(['LR','HGB','Đa số','Prior','Random'],b['mean'],color=['#1d5684','#c45124']+['#8199a2']*3);g.set(title=names[t],ylabel=metric(t))
finish(14,'Đối chiếu ba baseline','Random rút lớp theo prior train. Prior dùng xác suất hằng. Đọc theo từng nhiệm vụ.','primary')
