from c3_results import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','text.color':'#16324a','axes.labelcolor':'#16324a','svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=['#126a94','#c34b1f','#158068'])})
caps=[]
def finish(fig,k,title,note):
 fig.suptitle(title,fontsize=15,fontweight='bold');fig.supxlabel(note,fontsize=9)
 for ext in ['png','svg']:fig.savefig(F/ext/(k+'.'+ext),dpi=300,bbox_inches='tight',pad_inches=.2)
 caps.append(dict(file=k,title=title,caption=note));plt.close(fig)
gs=list(groups);configs=['Full']+gs
su=data('summary');pts=data('pareto');pairs=data('paired_effects')
jobs=[('geography','LR'),('geography','HGB'),('churn','LR'),('churn','HGB'),('age','HGB'),('balance','HGB')]
jobs_lab=['Geographic LR','Geographic HGB','Churn LR','Churn HGB','Age ≥ 50 HGB','Balance group HGB']
def values(k):return np.array([su[(su.task==t)&(su.model==l)].set_index('config').loc[gs,k].values for t,l in jobs])
def heat(v,ys,xs,label,fmt,k,title,note):
 fig,ax=plt.subplots(figsize=(11,1.8+.48*len(ys)),layout='constrained')
 lim=abs(v).max();im=ax.imshow(v,vmin=-lim,vmax=lim,cmap='RdBu_r',aspect='auto')
 for (i,j),x in np.ndenumerate(v):ax.text(j,i,format(x,fmt),ha='center',va='center',color='white' if abs(x)>.58*lim else '#14304a')
 ax.set(yticks=range(len(ys)),yticklabels=ys,xticks=range(len(xs)),xticklabels=xs,xlabel='Removed group')
 fig.colorbar(im,ax=ax,label=label,shrink=.85);finish(fig,k,title,note)
fig,ax=plt.subplots(figsize=(11,6),layout='constrained');ax.axis('off');ax.set(xlim=(0,11),ylim=(-.3,8.7))
def box(x,y,txt,color,w):
 ax.add_patch(FancyBboxPatch((x-w/2,y-.3),w,.6,boxstyle='round,pad=.06',facecolor=color,edgecolor='none'))
 ax.text(x,y,txt,ha='center',va='center')
sources=['balance','monthly_ir','engagement_score','tenure_ye','credit_sco','risk_score']
for i,f in enumerate(sources):
 yy=7.15-i*1.25;box(1.7,yy,f,'#d5ece5' if f in pr.NOISE else '#e7edf2',3)
for i,(f,parents) in enumerate(deps.items()):
 yy=[6.55,3.65,1.1][i]
 box(8.55,yy,f,'#fbe4ce',4.1)
 for parent in parents:ax.annotate('',xy=(6.36,yy),xytext=(3.3,7.15-sources.index(parent)*1.25),arrowprops=dict(arrowstyle='->',color='#43677e',lw=1.5))
ax.text(1.7,8.1,'Released inputs',weight='bold',ha='center');ax.text(8.55,8.1,'Derived fields',weight='bold',ha='center')
finish(fig,'01_lineage','Known feature dependencies  /  Full','Green = perturbed input   •   Grey = unchanged input   •   Orange = recomputed field   •   Arrows show code dependencies')
heat(values('delta_roc_auc_mean'),jobs_lab,gs,'Mean Δ ROC-AUC','+.6f','02_effect','Validation ROC-AUC  /  Ablation minus Full','3 seeds per cell  •  lower inference and higher churn scores favor the intended use  •  schemas vary by task')
fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained',sharex=True,sharey=True)
for ax,l in zip(axes,models):
 ax.axhline(0,color='#aab7c2',lw=1);ax.axvline(0,color='#aab7c2',lw=1)
 for g in gs:
  v=pairs[(pairs.model==l)&(pairs.config==g)]
  ax.scatter(v.delta_privacy,v.delta_utility,label=g,s=44,alpha=.85)
 ax.set(xlim=(-.06,.01),ylim=(-.008,.002),title=l,xlabel='Δ geographic ROC-AUC')
axes[0].set_ylabel('Δ churn ROC-AUC');axes[0].legend(ncol=3,loc='lower left')
finish(fig,'03_scatter','Paired validation effects  /  Each point is one seed','18 ablations per model  •  Full at the origin  •  left = less inference, up = better utility  •  16,000 validation rows per seed')
fig,axes=plt.subplots(1,2,figsize=(11,5),layout='constrained')
for ax,t in zip(axes,['age','balance']):
 a=su[su.task==t].set_index('config').loc[configs]
 ax.barh(configs,a.roc_auc_mean,color=['#17618a']+['#178077']*6)
 for i,v in enumerate(a.roc_auc_mean):ax.text(v-.01,i,f'{v:.6f}',color='white',ha='right',va='center')
 ax.set(xlim=(0,1),xlabel='Validation ROC-AUC',title='Age ≥ 50' if t=='age' else 'Balance ≥ training median');ax.invert_yaxis()
 ax.axvline(.5,ls=':',color='black')
finish(fig,'04_residual','Residual inference  /  HGB','Means over 3 seeds  •  dotted line = chance  •  G1–G6 denote the removed group within each schema')
fig,axs=plt.subplots(3,2,figsize=(11,9),layout='constrained')
for i,ax in enumerate(axs.flat):
 a=values('delta_roc_auc_mean')[i];std=values('delta_roc_auc_std')[i]
 ax.axvline(0,color='#9cabb5',lw=1)
 ax.errorbar(a,gs,xerr=std,fmt='o',capsize=3)
 ax.set(title=jobs_lab[i],xlabel='Δ ROC-AUC',xlim=([-.06,.01] if i<2 else [-.009,.003] if i<4 else [-.092,.009]));ax.invert_yaxis()
finish(fig,'05_stability','Seed stability  /  Ablation minus Full','Mean ± 1 sample SD of 3 paired differences  •  scales differ by row  •  bars are not confidence intervals')
heat(np.vstack([values('delta_fp_mean'),values('delta_fn_mean')]),[f'{n} / {k}' for k in ['FP','FN'] for n in jobs_lab],gs,'Mean change in count','+.1f','06_errors','Validation decision changes  /  FP and FN counts','Ablation minus Full  •  mean over 3 seeds  •  thresholds chosen on the same validation sets')
a=data('token_linkability_summary');fig,axs=plt.subplots(1,2,figsize=(11,5),layout='constrained')
for ax,f in zip(axs,['full_name','address']):
 v=a[a.field==f];x=np.arange(3)
 for j,enc in enumerate(['token','LR','HGB']):
  z=v[v.encoding==enc]
  ax.bar(x+(j-1)*.25,z.conditional_accuracy,width=.23,label=['Token','LR groups','HGB groups'][j])
 ax.set(xticks=x,xticklabels=[f'{s}\n{n:,} seen' for s,n in zip(seeds,v[v.encoding=='token'].covered)],ylim=(0,1.08),title='Name → gender' if f=='full_name' else 'Address → geography',xlabel='Seed and token coverage out of 16,000')
axs[0].set_ylabel('Accuracy among matched validation rows');axs[1].legend(loc='upper center')
finish(fig,'07_linkability','Lookup before and after category grouping','Train majority per key  •  coverage labels refer to tokens before grouping  •  unknown LR categories may join the rare bucket')
fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for j,l in enumerate(models):
 v=pts[pts.model==l].set_index('config').loc[configs]
 for i,ax in enumerate(axs[:,j]):
  ax.axhline(0,color='#bdc7cd',lw=.8);ax.axvline(0,color='#bdc7cd',lw=.8)
  w=v if not i else v.loc[['Full','G1','G5','G6']]
  for flag,lab in [(True,'Non-dominated'),(False,'Dominated')]:
   h=w[w.pareto==flag];ax.scatter(h.delta_privacy,h.delta_utility,label=lab,s=60,marker='o' if flag else 'X')
  for k,r in w.iterrows():
   if i==0 and k in ['Full','G1','G5','G6']:continue
   shift={'Full':(-30,-14),'G5':(6,7),'G6':(8,0),'G1':(6,-10)}.get(k,(6,6))
   ax.annotate(k,(r.delta_privacy,r.delta_utility),xytext=shift,textcoords='offset points')
  ax.set(title=l+('  /  Near origin' if i else '  /  All configurations'),xlabel='Δ geographic ROC-AUC',xlim=(-.002,.0027) if i else (-.056,.008),ylim=(-.0007,.00085) if i else (-.007,.0015))
  if j==0:ax.set_ylabel('Δ churn ROC-AUC')
  if i==0:ax.legend(loc='lower left')
finish(fig,'08_pareto','Descriptive Pareto sets  /  Lower inference and higher utility','Means over 3 seeds  •  bottom panels enlarge four points  •  dominance calculated over all seven within each model')
save(F/'captions.csv',caps)
