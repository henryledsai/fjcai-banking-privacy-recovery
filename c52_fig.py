from c52_metrics import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a8b8c8','axes.titleweight':'bold','axes.labelcolor':'#254460','axes.prop_cycle':plt.cycler(color=['#235388','#d55b25','#008577','#744695']),'svg.fonttype':'none'})
def panels(n=2):
 global F,axs
 F,ar=plt.subplots(n//2,2,figsize=(10,4.6 if n==2 else 7.5),squeeze=False)
 axs=ar.flatten()
 F.subplots_adjust(top=.76 if n==2 else .84,bottom=.21 if n==2 else .14,hspace=.56,wspace=.29,left=.095,right=.97)
 for a in axs:a.grid(axis='y',alpha=.23);a.set_axisbelow(True)
 return axs
def finish(k,title,note,source):
 F.suptitle(f'{k:02}    {title}',x=.045,y=.98,ha='left',fontsize=15,fontweight='bold',color='#153451')
 F.text(.046,.88 if len(axs)==2 else .92,note,color='#405c76')
 F.text(.046,.025,'C5.2   /   Outer evaluation   •   '+source+'   •   3 × 5 folds',fontsize=8,color='#526b83')
 for ext in ['png','svg']:F.savefig(fig/f'{k:02}.{ext}',dpi=300)
 plt.close(F)
def folds(a):
 a.set_xticks([1,3,5,6,8,10,11,13,15])
 for v in [5.5,10.5]:a.axvline(v,color='grey',ls=':',alpha=.6)
 a.set_xlabel('Fold liên tiếp theo lần lặp')
x=table('fold_summary');ci=table('bootstrap_intervals').iloc[:4];r=table('repetition_summary')
names=['Địa lý','Churn'];xx=np.arange(1,16)
for j,t in enumerate(primary):
 for delta in [0,1]:
  for a,m in zip(panels(),models):
   u=x[(x.task==t)&(x.model==m)]
   if not delta:
    for v in schemas:a.plot(xx,u[v],'o-',ms=4,label=v)
    a.legend(ncol=2,fontsize=8)
   else:
    a.bar(xx,u.delta,color=np.where(u.delta<0,'#235388','#d55b25'));a.axhline(0,c='k',lw=.7)
   a.set(title=m,ylabel='Δ AUC' if delta else 'ROC-AUC');folds(a)
  finish(1+j+2*delta,names[j]+(' · Chênh lệch ghép cặp' if delta else ' · V1 Full và V2 Candidate A'),('Δ = V2 − V1. ' if delta else '')+('AUC thấp hơn tương ứng với suy luận địa lý yếu hơn.' if not j else 'AUC cao hơn tương ứng với xếp hạng churn tốt hơn.'),'fold_summary.csv')
for a,m in zip(panels(),models):
 u=x[(x.model==m)&(x.task=='churn')]
 for i,g in u.groupby('repeat'):a.scatter(g.geography,g.churn,label=f'Lần {i}',s=36)
 a.axhline(0,c='grey',ls='--');a.scatter(u.geography.mean(),u.churn.mean(),marker='*',s=145,c='black',label='TB')
 a.set(title=m,xlabel='Δ AUC địa lý',ylabel='Δ AUC churn',xlim=(-.061,-.031),ylim=(-.002,.0032));a.legend(ncol=2,fontsize=8)
finish(5,'Đánh đổi giữa suy luận địa lý và churn','Mỗi điểm ghép hai nhiệm vụ cùng fold. Trái hơn và cao hơn là hướng mong muốn.','fold_summary.csv')
for k,d in [(6,x),(7,r)]:
 for a,t,label in zip(panels(),primary,names):
  for m in models:
   v=d[(d.model==m)&(d.task==t)].delta
   a.plot(np.arange(len(v))+1,v,'o-',label=m,ms=4)
  if k==6:folds(a)
  else:a.set(xticks=[1,2,3],xlabel='Lần lặp')
  a.set(title=label,ylabel='Δ ROC-AUC');a.legend(ncol=2)
 finish(k,'Độ ổn định giữa '+('các fold' if k==6 else 'ba lần lặp'),'Hiệu V2 − V1. Mỗi lần lặp gồm năm fold có cùng trọng số.','fold_summary.csv' if k==6 else 'repetition_summary.csv')
for a,t,label in zip(panels(),primary,names):
 u=ci[ci.task==t];a.errorbar(u.delta,[1,0],xerr=[u.delta-u.delta_lo,u.delta_hi-u.delta],fmt='o',capsize=5)
 a.set(title=label,yticks=[1,0],yticklabels=models,xlabel='Δ ROC-AUC',ylim=(-.6,1.6));a.tick_params(axis='x',labelsize=8)
 if t=='churn':a.axvline(0,c='grey',ls='--')
finish(8,'Khoảng tin cậy ghép cặp 95%','2.000 mẫu theo dòng, giữ mô hình cố định. Hai trục ngang có thang đo riêng.','bootstrap_intervals.csv')
v=table('mean_metrics');v=v[v.task=='churn']
for a,k in zip(panels(),['fp','fn']):
 for j,l in enumerate(schemas):
  b=v[v.pipeline==l];a.bar(np.arange(4)+.35*(j-.5),b[k]*5,.35,label=l)
 a.set(xticks=range(4),xticklabels=b.model+' · '+b.policy,title=k.upper(),ylabel='Số lỗi / 41.010 dòng');a.legend(ncol=2,loc='lower center')
finish(9,'Churn · Báo động giả và bỏ sót','Trung bình ba lần lặp. A dùng ngưỡng riêng, B dùng ngưỡng V1.','mean_metrics.csv')
v=table('transitions_per_1000');v=v[v.task=='churn']
for a,m in zip(panels(),models):
 b=v[v.model==m]
 for j,c in enumerate(['delta_fp','delta_fn']):a.bar(np.arange(3)+.36*(j-.5),b[c],.36,label=c[-2:].upper())
 a.set(xticks=range(3),xticklabels=['Tổng (A)','Đổi điểm (B)','Đổi ngưỡng'],title=m,ylabel='Δ số lỗi / 1.000 dòng');a.axhline(0,c='k',lw=.6);a.legend()
finish(10,'Churn · Độ nhạy với ngưỡng','Giữ ngưỡng V1 khi thay điểm, sau đó thay ngưỡng trên cùng điểm V2.','transitions_per_1000.csv')
for a,(m,q) in zip(panels(4),itertools.product(models,'AB')):
 b=v[(v.model==m)&(v.policy==q)].iloc[0]
 mat=np.array([[b['y0_'+str(i)+str(j)]+b['y1_'+str(i)+str(j)] for j in range(2)] for i in range(2)])
 a.imshow(mat,cmap='Blues',aspect='auto',vmin=0,vmax=700);a.grid(False)
 a.set(xticks=[0,1],yticks=[0,1],xlabel='V2',ylabel='V1',title=m+' · '+q)
 for i,j in np.ndindex(2,2):a.text(j,i,f'{mat[i,j]:.2f}',ha='center',va='center',color='white' if mat[i,j]>350 else '#123456')
finish(11,'Churn · Ma trận chuyển quyết định','Số quyết định trên 1.000 dòng. A dùng ngưỡng riêng, B dùng ngưỡng V1.','transitions_per_1000.csv')
v=table('cost_summary')
for a,m in zip(panels(),models):
 for q in 'AB':
  b=v[(v.model==m)&(v.policy==q)];a.plot(b.ratio,b.delta_1000,'o-',label=q)
  a.fill_between(b.ratio,b.lo,b.hi,alpha=.12)
 a.axhline(0,c='grey',ls='--');a.set(xticks=ratios,title=m,xlabel='Chi phí FN / chi phí FP',ylabel='Δ chi phí / 1.000 dòng',ylim=(-31,7));a.legend()
finish(12,'Churn · Chi phí giả định','Vùng tô là CI 95% tại từng tỷ lệ. A dùng ngưỡng riêng, B dùng ngưỡng V1. Đơn vị FP = 1.','cost_summary.csv')
for k in [13,14,15]:
 for a,(t,m) in zip(panels(4),itertools.product(primary,models)):
  for l in schemas:
   curves=[];ps=[];ys=[];g=np.linspace(0,1,501)
   for i,j in itertools.product(range(1,4),range(1,6)):
    z=np.load(priv/name([i,j,t,m,l])/'outer.npz');p=z['p'];y=z['y']
    if k==13:ps.extend(p);ys.extend(y)
    elif k==14:
     f,r1,_=sm.roc_curve(y,p);curves.append(np.interp(g,f,r1))
    else:
     b,r1,_=sm.precision_recall_curve(y,p);curves.append(np.interp(g,r1[::-1],b[::-1]))
   if k==13:
    from sklearn.calibration import calibration_curve
    o,e=calibration_curve(ys,ps,n_bins=10);a.plot(e,o,'o-',label=l,ms=3)
   else:a.plot(g,np.mean(curves,axis=0),label=l)
  if k<15:a.plot([0,1],[0,1],':',c='grey')
  else:a.axhline(np.mean(y),ls=':',c='grey')
  a.set(title=names[primary.index(t)]+' · '+m,xlabel=['Xác suất dự đoán','FPR','Recall'][k-13],ylabel=['Tỷ lệ quan sát','TPR','Precision'][k-13],xlim=(-.02,1.02),ylim=(-.02,1.02));a.legend(fontsize=8)
 finish(k,['Hiệu chuẩn xác suất','Đường ROC','Đường Precision–Recall'][k-13],['Gộp theo 10 khoảng xác suất để minh họa. Đường chấm là hiệu chuẩn lý tưởng.','Trung bình đường nội suy từng fold. Đường chấm là đường ngẫu nhiên.','Trung bình đường nội suy từng fold. Đường chấm xấp xỉ tỷ lệ dương.'][k-13],'outer.npz × 120')
