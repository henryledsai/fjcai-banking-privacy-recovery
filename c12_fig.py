from c12_data import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','text.color':'#18344b','axes.labelcolor':'#18344b','svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=['#166892','#d45626','#187864'])})
pts=rd(D/'privacy_utility_6.csv').sort_values(['model','seed'],ascending=[False,True])
cols=[f'{r.model} · {r.seed}' for r in pts.itertuples()]
order=list(zip(pts.model,pts.seed))
def by(a):return a.set_index(['model','seed']).loc[order]
def matrix(t,k):return by(m[m.task==t].pivot(index=['model','seed'],columns='condition',values=k).reset_index())[cond]
def common(w=10,h=5):return plt.subplots(figsize=(w,h),layout='constrained')
captions=[]
def finish(fig,key,title,note):
 fig.suptitle(title,fontsize=15,fontweight='bold')
 fig.supxlabel(note,fontsize=9)
 for ext in ['png','svg']:
  file=F/ext/(key+'.'+ext);fig.savefig(file,dpi=300,bbox_inches='tight',pad_inches=.2)
  if ext=='png':
   with Image.open(file) as im:im.load();assert min(im.info['dpi'])>=299
  else:ET.parse(file)
 plt.close(fig);captions.append(dict(figure=key,title=title,caption=note))
def heat(a,rows,columns,title,key,label,fmt='+.7f',note='3 seeds per model  •  each cell is one paired difference on 16,000 test rows',limit=None):
 fig,ax=common(max(9,2.8+len(columns)*1.42),max(4.3,1.9+len(rows)*.47))
 lim=limit or np.max(abs(a));im=ax.imshow(a,aspect='auto',vmin=-lim,vmax=lim,cmap='RdBu_r')
 for (i,j),v in np.ndenumerate(a):
  ax.text(j,i,format(v,fmt) if v else '0',ha='center',va='center',fontsize=9,color='white' if abs(v)>.58*lim else '#122e49')
 ax.set(yticks=range(len(rows)),yticklabels=rows,xticks=range(len(columns)),xticklabels=columns)
 fig.colorbar(im,ax=ax,label=label,shrink=.85)
 finish(fig,key,title,note)
fig,ax=common(10,6)
for axis in [ax.axvline,ax.axhline]:axis(0,ls='--',lw=1,color='#81868e')
for l in models:
 v=pts[pts.model==l];ax.scatter(v.delta_auc_privacy,v.delta_auc_utility,s=63,label=l)
 for r in v.itertuples():ax.annotate(str(r.seed),(r.delta_auc_privacy,r.delta_auc_utility),xytext=(7,6),textcoords='offset points')
ax.set(xlim=(-.003,.003),ylim=(-.0008,.0008),xlabel='Geographic Δ ROC-AUC   /   lower means less discrimination',ylabel='Churn Δ ROC-AUC   /   higher means better ranking')
ax.legend();ax.ticklabel_format(style='plain',useOffset=False)
finish(fig,'01_tradeoff','Privacy and retrospective utility  /  Full minus Raw','3 seeds per model  •  16,000 matched test rows per seed  •  different axis scales  •  no equivalence margin')
for i,t in enumerate(tasks):
 g=matrix(t,'roc_auc');fig,ax=common(10,5)
 for j,c in enumerate(['raw','full']):
  pos=np.arange(6)+j*.32-.16;ax.scatter(g[c],pos,label=c.title(),s=40)
  for y,v in zip(pos,g[c]):ax.text(v+.017,y,f'{v:.7f}',va='center',fontsize=9)
 ax.set(yticks=range(6),yticklabels=cols,xlim=(0,1),xlabel='ROC-AUC',ylabel='Model and seed');ax.invert_yaxis();ax.axvline(.5,ls='--',lw=1,color='gray',label='Chance');ax.legend(loc='lower left')
 finish(fig,f'0{i+2}_'+t,t.title()+'  /  Absolute discrimination','3 seeds per model  •  16,000 test rows per point  •  labels show absolute scores')
 vals=g.sub(g.raw,axis=0).T.values
 heat(vals,[c.title() for c in cond],cols,t.title()+'  /  Nine conditions relative to Raw',f'0{i+5}_conditions_'+t,'Δ ROC-AUC',fmt='+.8f',note='3 seeds  •  Raw is the zero reference  •  alias rows reuse the same fit  •  see absolute scores in conditions_108.csv')
heat(pts[['delta_auc_privacy','delta_auc_utility']].values.T,['Geography','Churn'],cols,'Ranking changes  /  Full minus Raw','04_delta','Δ ROC-AUC')
a=rd(D/'component_summary.csv')
names4=['Geography LR','Geography HGB','Churn LR','Churn HGB']
def four(a,k):return np.array([a[(a.task==t)&(a.model==l)].sort_values('contrast')[k].values for t in tasks for l in models])
heat(four(a,'delta_roc_auc_mean').T,names,names4,'Protection contrasts  /  Left minus right','07_components','Mean Δ ROC-AUC','+.9f','3 seeds per mean  •  shared fits for Hash vs Raw and Full vs No-hash')
b=rd(D/'component_contrasts.csv')
def stack(a,k):return np.vstack([by(a[a.task==t])[k].values for t in tasks])
for num,ids,desc in [('08',[2,3],'Token-only and noise-only'),('09',[1],'Direct identifier deletion')]:
 heat(np.vstack([stack(b[b.contrast==j],'delta_roc_auc') for j in ids]),[t.title()+' / '+('Deletion' if j==1 else 'Token' if j==2 else 'Noise') for j in ids for t in tasks],cols,desc+'  /  Difference from Raw',num+'_effect','Δ ROC-AUC','+.9f')
for num,file,fields,desc,title,unit,fmt in [('10','threshold_analysis',['delta_threshold','delta_recall','delta_predicted_positive_rate'],['Cutoff','Recall','Positive rate'],'Locked cutoffs and decisions','Full − Raw','+.6f'),('11','error_analysis',['delta_fp','delta_fn'],['FP','FN'],'Classification errors','Change in count','+d')]:
 a=rd(D/(file+'.csv'))
 heat(np.vstack([stack(a,k) for k in fields]),[t.title()+' / '+f for f in desc for t in tasks],cols,title+'  /  Full minus Raw',num+'_'+file,unit,fmt)
a=pd.concat([rd(D/(k+'_comparison.csv')) for k in ['geographic','churn']])
heat(stack(a,'delta_ap'),['Geography','Churn'],cols,'Average precision  /  Full minus Raw','12_average_precision','Δ AP')
fig,ax=common(10,5);ax.axis('off')
for x0,txt in zip([.16,.51,.84],['Canonical fit','Shared alias','Learner input']):ax.text(x0,.94,txt,ha='center',weight='bold')
for i,(c,al,exp) in enumerate(zip(canon,['Hash-only','None','No-noise','No-token','No-hash'],['26 fields','24 fields','26 · tokens','26 · noise','26 · tokens + noise'])):
 y=.8-i*.17
 for x0,txt,color in zip([.16,.51,.84],[c.title(),al,exp],['#dceef8','#fcebd9','#def3ea']):
  ax.text(x0,y,txt,ha='center',va='center',bbox=dict(boxstyle='round,pad=.45',fc=color,ec='none'))
 if al!='None':ax.annotate('',xy=(.30,y),xytext=(.43,y),arrowprops=dict(arrowstyle='->',color='gray'))
finish(fig,'13_equivalence','Nine release conditions  /  Five learner representations','Arrows indicate reuse of the canonical fit  •  5 representations × 2 tasks × 2 models × 3 seeds = 60 fits')
heat(stack(rd(D/'interaction.csv'),'roc_auc'),['Geography','Churn'],cols,'Tokenization × noise  /  Descriptive interaction','14_interaction','ROC-AUC contrast','+.9f','3 seeds per model  •  Full − Token-only − Noise-only + Raw  •  no causal interpretation')
save(F/'captions.csv',sorted(captions,key=lambda r:r['figure']))

