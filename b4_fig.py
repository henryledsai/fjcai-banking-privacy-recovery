from b4_more import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','text.color':'#18344b','axes.labelcolor':'#18344b','axes.titlepad':13,'svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=['#216498','#cb502e','#128575','#8e55a2'])})
root=O/'figures';idx=[]
def finish(fig,key,title,note):
 fig.suptitle(title,fontsize=15,fontweight='bold')
 fig.supxlabel(note,fontsize=9)
 for ext in ['png','svg']:
  p=root/ext/(key+'.'+ext)
  fig.savefig(p,dpi=300,bbox_inches='tight',pad_inches=.2)
  if ext=='png':
   with Image.open(p) as im:
    assert min(im.info['dpi'])>299 and min(im.size)>900
    im.verify()
  else:assert ET.parse(p).getroot().tag.endswith('svg')
 plt.close(fig)
 idx.append(dict(figure=key,caption=title+'. '+note+'.',png_sha256=sha(root/'png'/(key+'.png')),svg_sha256=sha(root/'svg'/(key+'.svg'))))
def axes(w=10,h=5):return plt.subplots(figsize=(w,h),layout='constrained')
def heat(a,key,title,unit,lo,hi,fmt='.4f',cmap='YlGnBu',note='Cell means over 3 seeds',yl='Method',xl='Target'):
 fig,ax=axes(max(8,len(a.columns)*1.1+3),max(4.6,len(a)*.44+1.7))
 im=ax.imshow(a.values,aspect='auto',cmap=cmap,vmin=lo,vmax=hi)
 for (i,j),v in np.ndenumerate(a.values):
  rgb=im.cmap(im.norm(v))
  ax.text(j,i,format(v,fmt),ha='center',va='center',color='white' if np.dot(rgb[:3],[.299,.587,.114])<.53 else '#112636',fontsize=9)
 ax.set(xticks=range(a.shape[1]),xticklabels=[str(v).replace("Encoded Marital Status","Encoded\nMarital Status") for v in a.columns],yticks=range(len(a)),yticklabels=a.index,xlabel=xl,ylabel=yl)
 fig.colorbar(im,ax=ax,label=unit,shrink=.83)
 finish(fig,key,title,note)
def mat(field,ts,ms=methods):
 z=rank.pivot(index='method',columns='target',values=field).loc[ms,ts]
 z.index=[short[methods.index(m)] for m in ms]
 return z
for kind,ts,unit,lo,hi in [('binary',targets[:3]+targets[-1:],'ROC-AUC',.49,.90),('multiclass',targets[3:5],'Macro F1',.09,.39)]:
 for c in ['raw','full']:heat(mat(c+'_mean',ts),kind+'_'+c,unit+' by method  /  '+c.title(),unit,lo,hi)
 a=mat('mean_delta',ts);lim=abs(a.values).max()
 heat(a,kind+'_delta',unit+' change  /  Full minus Raw','Δ '+unit,-lim,lim,'+.5f','RdBu_r')
 heat(mat('full_std',ts),kind+'_stability','Seed stability  /  Full','Sample SD of '+unit,0,mat('full_std',ts).values.max(),'.5f',note='3 seeds per cell  •  lower values indicate less variation')
 b=mat('full_mean',ts,methods[3::2]).values-mat('full_mean',ts,methods[2::2]).values
 lim=abs(b).max()
 heat(pd.DataFrame(b,index=families[2:],columns=ts),kind+'_pooling','Pooling on Full  /  Mean minus First','Δ '+unit,-lim,lim,'+.4f','RdBu_r',yl='Frozen encoder')
 fig,ax=axes()
 for i,t in enumerate(ts):
  g=rank[rank.target==t].set_index('method').loc[methods]
  for j,typ in enumerate(['Tabular','Frozen']):
   v=g[g.method_type==typ].full_mean
   ax.scatter(np.full(len(v),i)+(-.11 if j==0 else .11),v,color=['#216498','#cb502e'][j],label=typ if i==0 else None,s=45,alpha=.7)
 ax.set(xticks=range(len(ts)),xticklabels=ts,ylabel=unit,xlabel='Target',xlim=(-.6,len(ts)-.4))
 ax.legend(loc='upper left',bbox_to_anchor=(1,1))
 finish(fig,kind+'_groups','Residual inference  /  Full','One point per method, averaged over 3 seeds  •  similar scores overlap')
heat(mat('full_rank',targets),'rank','Within-target ranking  /  Full','Rank',1,10,'d','YlGnBu_r','3 seeds  •  1 = highest mean within target  •  descriptive ranks only')
for i,t in enumerate(targets):
 unit='ROC-AUC' if metric(t)=='roc_auc' else 'Macro F1'
 fig,ax=axes(10,5.5)
 g=rank[rank.target==t].set_index('method').loc[methods]
 for j,c in enumerate(['raw','full']):
  ax.errorbar(g[c+'_mean'],np.arange(10)+j*.26-.13,xerr=g[c+'_std'],fmt='o',capsize=3,label=c.title())
 ax.set(yticks=range(10),yticklabels=short,ylabel='Method',xlabel=unit)
 ax.invert_yaxis();ax.grid(axis='x',alpha=.22);ax.legend(loc='upper left',bbox_to_anchor=(1,1))
 finish(fig,'raw_full_'+labels[i],t+'  /  Raw and Full','Mean ± 1 sample SD over 3 seeds  •  bars describe seed variation')
 fig,ax=axes(10,8)
 for j,s in enumerate(seeds):
  g=q[(q.target==t)&(q.seed==s)].set_index('method').loc[methods]
  y=np.arange(10)+(j-1)*.24
  ax.hlines(y,g.lower,g.upper,color=['#216498','#cb502e','#128575'][j]);ax.scatter(g.delta,y,label=str(s),s=22)
 ax.axvline(0,color='gray',ls='--',lw=1)
 ax.set(yticks=range(10),yticklabels=short,ylabel='Method',xlabel='Full − Raw  /  '+unit)
 ax.invert_yaxis();ax.legend(title='Seed',loc='upper left',bbox_to_anchor=(1,1))
 finish(fig,'forest_'+labels[i],t+'  /  Paired differences',f'3 seeds  •  bars show individual 95% paired percentile intervals  •  {g.bootstrap_repetitions.iloc[0]:,} resamples per pair')
pc=rd(S/'per_class.csv')
for t,col,codes,unit in [(targets[3],'recall',[0,2,3],'Minority recall'),(targets[4],'f1',list(range(10)),'Class F1')]:
 a=pc[(pc.target==t)&(pc.condition=='Full')].pivot(index='method',columns='code',values=col).loc[methods,codes];a.index=short
 heat(a,labels[targets.index(t)]+'_classes',t+'  /  Full',unit,0,a.values.max(),'.5f' if col=='recall' else '.3f',xl='Class code')
a=rd(A/'ablation_summary.csv')
fig,ax=axes(9,4.6)
for c in conditions:
 g=a[a.condition==c.lower()]
 for r in g.itertuples():ax.plot([0,1],[r.with_mean,r.without_mean],'o-',label=r.model+' '+c)
ax.set(xticks=[0,1],xticklabels=['With monthly_ir','Without monthly_ir'],xlabel='Feature set',ylabel='ROC-AUC')
ax.legend(loc='upper left',bbox_to_anchor=(1,1))
finish(fig,'ablation','Balance Group  /  Feature ablation','Each endpoint averages 3 seeds  •  nearly equal Raw and Full lines overlap')
fig,ax=axes()
g=rank[rank.target==targets[-1]].set_index('method').loc[methods]
ax.barh(short,g.full_mean,label='Full');ax.axvline(.5,ls='--',color='#cb502e',label='Chance')
ax.set(xlim=(0,1),xlabel='ROC-AUC',ylabel='Method');ax.legend(loc='upper left',bbox_to_anchor=(1,1))
finish(fig,'balance_residual','Balance Group  /  Residual discrimination','3 seeds per mean  •  target defined by the training median')
fig,ax=axes(9,4.5)
a=rd(S/'cost.csv').set_index('family').loc[fcodes[2:]]
ax.barh(families[2:],a.forward_s/3600,label='Forward only')
ax.set(xlabel='Recorded hours',ylabel='Encoder');ax.legend(loc='upper left',bbox_to_anchor=(1,1))
finish(fig,'cost','B3.4  /  Encoder computation','12 representations per encoder across 3 targets and 3 seeds  •  shared Raw counted once per target')
fig,ax=axes()
z=pd.crosstab(x.target,x.source_phase).loc[targets]
z.plot.barh(stacked=True,ax=ax,colormap='tab20c');ax.legend(title='Source',bbox_to_anchor=(1,1))
ax.set(xlabel='Official combinations',ylabel='Target')
finish(fig,'coverage','Experimental coverage  /  Protocol provenance','10 methods × 2 conditions × 3 seeds per target  •  B3.4.1 replaces failed fits')
save(root/'captions.csv',idx)
print(len(idx))

