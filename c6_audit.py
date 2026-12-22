from c6_sources import *
import xml.etree.ElementTree as ET
paper=P('../../../FINAL_NCKH_FJCAI2027.docx')
def cells():
 assert sha(paper)=='b632aac86e3cea69751fab739295a679ea7ee12e999e3e0d4971f1ece8958029'
 xml=ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml'))
 def txt(n):return ''.join(e.text or '' for e in n.findall('.//{*}t'))
 paragraphs=[txt(t) for t in xml.findall('.//{*}p')]
 assert 'Controlled Attribute-Inference Evaluation' in paragraphs[0] and any('Future work' in t for t in paragraphs)
 tables=[[[txt(c).strip() for c in tr.findall('{*}tc')] for tr in t.findall('{*}tr')] for t in xml.findall('.//{*}tbl')]
 assert len(tables)==8
 dump(A/'manuscript.json',dict(name=paper.name,sha256=sha(paper),paragraphs=len(paragraphs),text_hash=hashlib.sha256(json.dumps(paragraphs).encode()).hexdigest(),tables=len(tables)))
 m=rd(Z/'metrics.csv');c=rd(Z/'paper_comparison.csv');z=rd(Z/'paired_auc_intervals.csv')
 x=rd(B/'audit/paper_cells_122.csv');refs=rd(R/'reconstruction_check_080615/paper_audit/docx_comparison.csv')
 assert len(c)==len(x)==len(refs)==122
 assert len(m)==108 and not m.duplicated(['model','task','condition','seed']).any() and len(m.drop_duplicates(['task','seed','model','fit_condition']))==js(Z/'run.json')['fits']==60
 for k,g in m.groupby(['task','model','seed','fit_condition']):
  assert g.condition.eq(k[-1]).sum()==1 and g.iloc[:,5:].nunique().eq(1).all()
 c['source_docx']='';c['recheck']=False
 for i,r in c.iterrows():
  rows=tables[['IV','V','VI','VII','VIII'].index(r.table)+3][1:]
  if r.table in ('VI','VII'):
   a,=[u for u in rows if u[0]==r.model and int(u[1])==r.seed and (r.table=='VI' or u[2]==r.condition)]
   if r.table=='VI':
    value=a[2+['delta_auc','lower_95','upper_95'].index(r.metric)]
    estimate=z[(z.model==r.model)&(z.seed==r.seed)][r.metric].item()
   else:
    value=[a[3],*a[4].split(' / ')][['threshold','tn','fp','fn','tp'].index(r.metric)]
    estimate=m[(m.model==r.model)&(m.seed==r.seed)&(m.task=='geography')&(m.condition==r.condition)][r.metric].item()
  else:
   a,=[u for u in rows if u[0]==r.model+' '+r.condition]
   cols={'IV':'precision_mean recall_mean f1_mean roc_auc_mean','V':'ap_mean pr_auc_mean balanced_accuracy_mean roc_auc_std','VIII':'roc_auc_mean ap_mean f1_mean'}
   value=a[1+cols[r.table].split().index(r.metric)]
   base,op=r.metric.rsplit('_',1);g=m[(m.task==r.task)&(m.model==r.model)&(m.condition==r.condition)]
   assert len(g)==3;estimate=getattr(g[base],op)()
  near(float(value),r.published);near(estimate,r.reconstructed)
  match=float(format(estimate,'.'+str(r.decimals)+'f'))==float(value)
  assert match==r.matches_printed_precision
  c.loc[i,['source_docx','recheck']]=[value,match]
 near(x.published,c.published);near(x.reconstructed,c.reconstructed)
 near(sorted(refs.docx.astype(float)),sorted(c.published))
 assert c.recheck.sum()==47
 save(D/'paper_122.csv',c)
 return m
def execute():
 m=cells();print('paper',flush=True)
 frame=pd.read_csv(src)
 assert frame.shape==(80000,26) and frame.id.is_unique and frame.isna().sum().sum()==0 and not frame.duplicated().any()
 dataset=dict(rows=80000,fields=26,missing=0,duplicates=0,unique_ids=80000,geo_positive=int(frame.origin_province.value_counts().max()),churn_positive=int(frame.exit.sum()),names=int(frame.full_name.nunique()),addresses=int(frame.address.nunique()),sha256=sha(src),split_sha256=sha(sp),synthetic=True)
 assert list(dataset.values())[5:9]==[40148,14400,5100,16]
 del frame
 split=rd(sp)
 for s,g in split.groupby('seed'):assert sorted(g.row_index)==list(range(80000)) and g.partition.value_counts().to_dict()==dict(train=48000,validation=16000,test=16000)
 ex=split[split.partition=='test'].row_index.unique()
 pool=np.setdiff1d(np.arange(80000),ex)
 assert len(pool)==41010
 stamps=[]
 for i in range(1,4):
  outer=[]
  for j in range(1,6):
   f=U/'private'/f'split_{i}_{j}.npz';keys=['train','inner','outer']
   with np.load(f) as z:
    assert [len(z[k]) for k in keys]==[24606,8202,8202]
    np.testing.assert_array_equal(np.sort(np.concatenate([z[k] for k in keys])),pool)
    outer.extend(z['outer'])
   assert sha(f)==js(U/'protocol/locked_protocol.json')['splits'][(i-1)*5+j-1]['sha256']
   stamps.append(dict(repeat=i,fold=j,sha256=sha(f)))
  np.testing.assert_array_equal(sorted(outer),pool)
 save(D/'fold_fingerprints.csv',stamps);dump(A/'dataset.json',dataset)
 b=rd(B/'master/experiments_360.csv');p=rd(B/'master/paired_main_180.csv');a=rd(B/'ablation/monthly_ir_12.csv')
 assert len(a)==12 and not a.duplicated(['condition','model','seed']).any()
 near(a.roc_auc,rd(R/'extended_attribute_b3_3_official/ablation_12.csv').roc_auc)
 key=['target','method','seed']
 assert set(b[key+['condition']].itertuples(index=False,name=None))==set(itertools.product(b.target.unique(),b.method.unique(),[42,43,44],['Raw','Full']))
 assert len(b)==360 and len(p)==180 and b.family.nunique()==6 and b.recovered.sum()==10 and p.recovery_pair.sum()==9
 for path,g in b.groupby('source_file'):
  original=rd(path)
  for row in g.itertuples():
   u=original.iloc[row.source_line-2]
   assert row.seed==u.seed and row.condition.lower()==u.condition.lower()
   near(row.score,u[row.primary_metric])
 pt=b.pivot(index=key,columns='condition',values='score')
 for row in p.itertuples():
  v=pt.loc[row.target,row.method,row.seed]
  near([row.Raw,row.Full,row.delta],[v.Raw,v.Full,v.Full-v.Raw])
 assert int((p.upper<0).sum())==69 and (p.lower<=0).all()
 summ=rd(B/'master/summary_120.csv')
 for r in summ.itertuples():
  g=b[(b.target==r.target)&(b.method==r.method)&(b.condition==r.condition)]
  near([r.mean,r.std,r.min,r.max],[g.score.mean(),g.score.std(),g.score.min(),g.score.max()])
 assert len(summ)==120
 for f in ['summary_120','paired_summary_60','target_comparison','schemas','paired_main_180']:save(D/(f+'.csv'),rd(B/'master'/(f+'.csv')))
 save(D/'v1_360.csv',b.drop(columns=['artifact']));save(D/'ablation_12.csv',a)
 save(D/'reconstruction_108.csv',m)
 reg=[]
 def add(phase,df,file,protocol,unit,metric,score,context):
  for i,r in df.iterrows():
   def val(z):return z(r) if callable(z) else z
   reg.append(dict(id=phase+'-'+str(i+2),phase=phase,unit=val(unit),population=context,task=r.get('target',r.get('task')),method=r.get('method',r.get('model')),seed=r.get('seed'),repeat=r.get('repeat'),fold=r.get('fold'),condition=r.get('condition',r.get('config',r.get('pipeline','A'))),metric=val(metric),value=val(score),file=file.as_posix(),line=i+2,protocol=val(protocol),origin=r.get('source_file',r.get('source','')),origin_line=r.get('source_line'),fit_condition=r.get('fit_condition','')))
 add('R',m,Z/'metrics.csv','Reconstruction V2',lambda r:'alias' if r.condition!=r.fit_condition else 'fit','roc_auc',lambda r:r.roc_auc,'test')
 add('B4',b,B/'master/experiments_360.csv',lambda r:r.protocol_version,lambda r:'recovered probe' if r.recovered else 'reused reconstruction' if r.target=='Geographic' and r.method_type=='Tabular' else r.method_type,'primary',lambda r:r.score,'test')
 for r in reg[108:]:r['metric']=b.iloc[r['line']-2].primary_metric
 add('B33-ablation',a,B/'ablation/monthly_ir_12.csv','B3.3','separate ablation','roc_auc',lambda r:r.roc_auc,'test')
 q=get(Q,'validation_metrics');o=get(O,'validation_metrics_48')
 assert len(q)==126 and q.source.str.startswith('new').sum()==120 and len(o)==48 and o.source.eq('C3').sum()==36
 for stage,df,file in [('C3',q,Q/'data/validation_metrics.csv'),('C4',o,O/'data/validation_metrics_48.csv')]:
  assert not df.duplicated(['seed','model','task','config']).any()
  add(stage,df,file,stage,lambda r:'reuse' if r.source in ('C3','reuse_B33') else 'fit','roc_auc',lambda r:r.roc_auc,'validation')
 j=o[o.source=='C3'].merge(q,on=['seed','model','task','config'],validate='1:1');assert len(j)==36;near(j.roc_auc_x,j.roc_auc_y)
 u=get(U,'metrics_120');v=get(V,'fold_metrics');v=v[(v.part=='outer')&v.method.isin(['LR','HGB'])]
 assert len(u)==120 and len(v)==180 and len(v[v.task=='geography'])==30
 for folder,f,field in [(U,'convergence','model_sha'),(V,'fit_audit','fit_sha')]:
  h=get(folder,f);assert len(h)==h.id.nunique()==h[field].nunique()==(120 if folder==U else 150)
  assert (h.start>js(folder/'protocol/locked_protocol.json').get('utc',js(folder/'protocol/locked_protocol.json').get('timestamp'))).all()
  assert (h.locked<=h.begin).all()
 add('C52',u,U/'data/metrics_120.csv','C5.2','fit','roc_auc',lambda r:r.outer_A_roc_auc,'outer')
 add('C53',v,V/'data/fold_metrics.csv',lambda r:'C5.2' if r.task=='geography' else 'C5.3',lambda r:'reuse' if r.task=='geography' else 'fit',lambda r:'macro_f1' if r.task in ['married','occupation'] else 'roc_auc',lambda r:r.primary,'outer')
 save(D/'evidence_registry.csv',reg)
 print('registry',len(reg))
if __name__=='__main__':execute()
