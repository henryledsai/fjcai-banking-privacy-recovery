from c4_common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import ListedColormap
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','text.color':'#16324a','axes.labelcolor':'#16324a','svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=['#126a94','#bd501c','#158068','#8157a4'])})
caps=[]
def finish(fig,k,title,note):
 fig.suptitle(title,fontsize=15,fontweight='bold')
 fig.supxlabel('VALIDATION ONLY   •   '+note,fontsize=9)
 for ext in ['png','svg']:fig.savefig(F4/ext/(k+'.'+ext),dpi=300,bbox_inches='tight',pad_inches=.18)
 caps.append(dict(file=k,title=title,caption='Validation only. '+note));plt.close(fig)
v=get('validation_metrics_48');pu=get('privacy_utility');g=pu[pu.config=='V2'];su=get('summary')
idx=list(itertools.product(models,seeds));labels=[f'{l} · {s}' for l,s in idx]
def sub(t,c):return v[(v.config==c)&(v.task==t)].set_index(['model','seed']).loc[idx]
for n,t in enumerate(primary,1):
 fig,ax=plt.subplots(figsize=(10,5.2),layout='constrained')
 for j,c in enumerate(['Full','V2']):
  y=np.arange(6)+.29*j-.145;a=sub(t,c).roc_auc
  ax.scatter(a,y,label=['Full V1','Candidate A'][j],s=46)
  for x,z in zip(a,y):ax.text(x+.015,z,f'{x:.6f}',va='center',fontsize=9)
 ax.axvline(.5,ls=':',color='gray',label='Chance')
 ax.set(xlim=(0,1),yticks=range(6),yticklabels=labels,xlabel='ROC-AUC',ylabel='Model and seed');ax.invert_yaxis();ax.legend(loc='lower left')
 finish(fig,'0'+str(n)+'_'+t,t.title()+'  /  Full V1 and Candidate A','3 seeds per model  •  16,000 rows per point  •  labels give absolute scores')
fig,ax=plt.subplots(figsize=(10,5.3),layout='constrained')
for l in models:
 df=g[g.model==l];ax.scatter(df.delta_privacy,df.delta_utility,label=l,s=58)
 for r in df.itertuples():ax.annotate(str(r.seed),(r.delta_privacy,r.delta_utility),xytext=(7,4),textcoords='offset points')
ax.scatter(0,0,label='Full V1',marker='X',s=65);ax.axhline(0,color='grey',ls=':',lw=1)
ax.set(xlim=(-.06,.006),ylim=(-.0015,.0015),xlabel='Geographic Δ ROC-AUC   /   lower means less inference',ylabel='Churn Δ ROC-AUC   /   higher means better ranking');ax.legend()
finish(fig,'03_tradeoff','Candidate A minus Full V1  /  Paired changes','3 seeds per model  •  different axis scales  •  no equivalence margin')
def heat(vals,ys,xs,key,title,unit,cap,fmt='+.6f',bounds=None):
 fig,ax=plt.subplots(figsize=(max(9,len(xs)*1.42+2.7),max(4.1,2+.5*len(ys))),layout='constrained')
 lim=abs(vals).max();lo,hi=bounds or (-lim,lim)
 im=ax.imshow(vals,cmap='YlGnBu' if bounds else 'RdBu_r',vmin=lo,vmax=hi,aspect='auto')
 for (i,j),x in np.ndenumerate(vals):
  rgb=im.cmap(im.norm(x))[:3];ax.text(j,i,format(x,fmt),ha='center',va='center',fontsize=9,color='white' if np.dot(rgb,[.299,.587,.114])<.53 else '#132d41')
 ax.set(xticks=range(len(xs)),xticklabels=xs,yticks=range(len(ys)),yticklabels=ys);fig.colorbar(im,ax=ax,label=unit,shrink=.85)
 finish(fig,key,title,cap)
jobs=list(itertools.product(primary,models));names=[t.title()+' '+l for t,l in jobs]
def means(field):return np.array([[su[(su.task==t)&(su.model==l)&(su.config==c)][field].item() for c in conds] for t,l in jobs])
heat(means('roc_auc_mean'),names,['Full V1','Drop G1','Drop G2','Candidate A'],'04_matrix','Four release conditions','ROC-AUC','Means of 3 seeds  •  G1 = name and address  •  G2 = four demographic fields','.6f',(0,1))
it=get('interaction_effects')
heat(np.array([it[it.task==t].set_index(['model','seed']).loc[idx].roc_auc.values for t in primary]),['Geography','Churn'],labels,'05_interaction','G1 × G2  /  Descriptive interaction','ROC-AUC contrast','Candidate A − Drop G1 − Drop G2 + Full V1  •  3 seeds per model')
m=get('feature_release_matrix');m=m[m.Full!='absent']
fig,ax=plt.subplots(figsize=(9,8.8),layout='constrained')
a=m[conds].values;ax.imshow((a!='absent').astype(int),aspect='auto',cmap=ListedColormap(['#edf0f3','#b0ded6']))
for (i,j),x in np.ndenumerate(a):ax.text(j,i,x,ha='center',va='center',fontsize=9)
ax.set(yticks=range(len(m)),yticklabels=m.field,xticks=range(4),xticklabels=['Full V1 · 26','Drop G1 · 24','Drop G2 · 22','Candidate A · 20']);ax.tick_params(labelsize=9)
finish(fig,'06_release','Release policy  /  Learner inputs','Green = present  •  grey = excluded  •  3 seeds, both tasks  •  identifiers and labels excluded throughout')
for num,fields,ttl,unit in [('07',['recall','f1'],'Recall and F1','Score change'),('08',['fp','fn'],'False positives and false negatives','Count change'),('09',['ap'],'Average precision','AP change'),('10',['brier','log_loss'],'Brier score and log loss','Loss change')]:
 ts=['churn'] if num=='08' else primary
 vals=np.array([sub(t,'V2')['delta_'+f].values for t in ts for f in fields])
 heat(vals,[t.title()+' / '+f.replace('_',' ').upper() for t in ts for f in fields],labels,num+'_changes',ttl+'  /  Candidate A minus Full V1',unit,'3 seeds per model  •  16,000 rows per seed  •  '+('lower loss is better' if num=='10' else 'own validation cutoffs for decisions'),'+.0f' if num=='08' else '+.6f')
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for ax,t in zip(axes,primary):
 b=su[(su.task==t)&(su.config=='V2')]
 ax.errorbar(b.delta_roc_auc_mean,b.model,xerr=b.delta_roc_auc_std,fmt='o',capsize=5)
 ax.axvline(0,color='gray',ls=':');ax.set(xlabel='Δ ROC-AUC',title=t.title(),xlim=(-.06,.006) if t=='geography' else (-.0015,.0015));ax.margins(y=.55)
finish(fig,'11_stability','Seed stability  /  Candidate A minus Full V1','Mean ± 1 sample SD over 3 seeds  •  different scales  •  bars are not confidence intervals')
fig,ax=plt.subplots(figsize=(11,5.4),layout='constrained');ax.axis('off')
for j,(term,note) in enumerate([('Direct link','Name and address keys absent. Lookup not applicable.'),('Geographic signal','Mean AUC after minimization    LR  %.6f    HGB  %.6f'%tuple(means('roc_auc_mean')[:2,3])),('Retained inputs','Financial, risk and activity fields remain. Six source formulas are unknown.'),('Churn decisions','Mean false negatives per seed    LR  %+.1f    HGB  %+.1f'%tuple(means('delta_fn_mean')[2:,3])),('Limits','Reused validation, overlapping samples, retrospective labels and unknown costs.')]):
 y=.88-j*.18;ax.add_patch(FancyBboxPatch((.01,y-.061),.98,.125,fc=['#dbf1ed','#edf2f6'][j%2],ec='none',boxstyle='round,pad=.009'))
 ax.text(.03,y,term,weight='bold',va='center');ax.text(.26,y,note,va='center')
finish(fig,'12_residual','Residual risks  /  Scope of the evidence','3 seeds per model  •  no independent confirmation or formal privacy guarantee')
save(F4/'captions.csv',caps)
