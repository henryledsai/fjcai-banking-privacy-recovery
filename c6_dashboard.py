from c6_claims import *
def infer(rows):
 assert rows and all(set(r)==set(rows[0]) for r in rows)
 kinds={str:'string',float:'number',int:'integer',bool:'boolean',type(None):'null'}
 fields={}
 for k in rows[0]:
  types={kinds[type(r[k])] for r in rows}
  if {'integer','number'}<=types:types.remove('integer')
  d={'type':sorted(types) if len(types)>1 else next(iter(types))}
  if k in ['method','task','model','target','metric','primary_metric','part','condition','policy','support','phase','unit','pipeline','reference','comparison','protocol_version'] and 'string' in types:d['enum']=list(dict.fromkeys(r[k] for r in rows))
  if k in ['score','accuracy','balanced_accuracy','roc_auc','retained','mean_relative','low_high','high_low','fraction']:d.update(minimum=0,maximum=1)
  fields[k]=d
 return dict(type='array',minItems=len(rows),maxItems=len(rows),items=dict(type='object',required=list(fields),additionalProperties=False,properties=fields))
def validate(x,s):
 if 'const' in s:assert x==s['const'];return
 types=s['type'];types=[types] if isinstance(types,str) else types
 kind={list:'array',dict:'object',str:'string',float:'number',int:'integer',bool:'boolean',type(None):'null'}[type(x)]
 assert kind in types or kind=='integer' and 'number' in types
 if 'enum' in s:assert x in s['enum']
 if 'minimum' in s and x!=None:assert s['minimum']<=x<=s['maximum']
 if kind=='object':
  assert set(x)==set(s['required'])==set(s['properties'])
  for k,v in x.items():validate(v,s['properties'][k])
 if kind=='array':
  assert s['minItems']<=len(x)<=s['maxItems']
  for r in x:validate(r,s['items'])
def build_dash():
 mods=['Kiểm tra dữ liệu và SHA-256','Chính sách PII theo trường','Token hóa nhất quán 128 bit','Băm định danh theo cột và loại khóa','Nhiễu nhân Gaussian','Tạo đặc trưng','Đánh giá mô hình','Tổng hợp và báo cáo']
 save(D/'modules.csv',[dict(position=i,module=m,candidate='Không tạo token' if i==3 else 'Loại ID và digest trước learner' if i==4 else 'Chỉ cho phép 17 nguồn' if i==2 else 'Giữ trách nhiệm') for i,m in enumerate(mods,1)])
 summary=table('summary_120');p=table('c53_primary')
 feeds={
 'project_overview':('C6 · Phạm vi nghiên cứu, không cộng các giai đoạn',dict(overview=[dict(title=title,version='C6.1.0',architecture='Modular Pipeline',modules=8,benchmark=360,pairs=180,ablation=12,matched=47,reference_cells=122,independent_confirmation=False)],inventory='phase_inventory')),
 'dataset_overview':('Nguồn tổng hợp và tập con đủ điều kiện',dict(dataset=[dict(**js(A/'dataset.json'),excluded_test_union=38990,eligible=41010,train=24606,inner=8202,outer=8202)])),
 'modular_pipeline_architecture':('Các trách nhiệm theo thứ tự, lý do loại nguồn',dict(modules='modules',release='c4_feature_release_matrix',controlled='c53_lineage')),
 'v1_benchmark':('B4 test theo seed, ablation tách riêng',dict(results='v1_360',pairs='paired_main_180',ablation='ablation_summary')),
 'six_attribute_evaluation':('B4 trung bình ba seed, chỉ so cùng đích',dict(scores='summary_120',paired='paired_summary_60',schemas='schemas')),
 'transformer_comparison':('Encoder đóng băng và probe, không gộp fine-tuning',dict(scores=summary[summary.method_type=='Frozen'],contrasts='b4_method_contrasts',forward='b4_cost')),
 'privacy_utility_analysis':('C1–C2 test tái dựng và C3 validation riêng',dict(test='c1_2_privacy_utility_6',components='c1_2_component_summary',diagnostic='c3_summary')),
 'v1_vs_v2':('C4 validation, C5.2 outer, hiệu V2 trừ V1',dict(validation='c4_privacy_utility_summary',outer='c52_fold_summary',ci='c52_bootstrap_intervals',transitions='c52_transitions_mean',pareto='pareto',comparability='comparability')),
 'residual_privacy_assessment':('C5.3 outer, balance 18 cột, còn lại 20',dict(primary='c53_primary',secondary='residual_secondary',classes='c53_class_summary',proxy='c53_proxy_summary')),
 'direct_balance_exposure':('C5.3 phát hành 20 cột, tỷ lệ thang 0–1, đơn vị số dư chưa xác minh',dict(folds='c53_direct_balance',distance=table('c53_distance').replace(np.inf,np.nan),statistics=table('c53_bootstrap_intervals').query("task=='direct' and metric!='spearman'"))),
 'operational_cost':('Churn hồi cứu, FP = 1, A ngưỡng riêng, B ngưỡng V1',dict(cost='c52_cost_summary')),
 'scientific_limitations':('Phải đọc trạng thái hỗ trợ trước khi hiển thị nhận định',dict(claims='claims',flagged_intervals='interval_flags')),
 'experiment_provenance':('Chỉ số dòng trong CSV kết quả, không phải chỉ mục khách hàng',dict(registry='evidence_registry',inventory='phase_inventory',splits='fold_fingerprints'))}
 index=[]
 for key,(caption,items) in feeds.items():
  obj=dict(version='C6.1.0',topic=key,scope=caption)
  props={k:{'const':v} for k,v in obj.items()}
  for k,val in items.items():
   x=table(val) if isinstance(val,str) else val
   rows=x if isinstance(x,list) else x.astype(object).where(x.notna(),None).to_dict('records')
   assert not set(rows[0])&{'id_customer','full_name','address','row_index','customer_id','email','phone','y_true','probabilities_raw','id_number'}
   obj[k]=rows;props[k]=infer(rows)
   index.append(dict(topic=key,section=k,count=len(rows),source=val if isinstance(val,str) else {'overview':'C6 audit','dataset':'audit/dataset.json','scores':'summary_120 Frozen','distance':'c53_distance, right null = open upper bound','statistics':'c53_bootstrap_intervals direct excluding flagged Spearman'}[k]))
  schema=dict(type='object',required=list(props),properties=props,additionalProperties=False,title=key)
  schema['$schema']='https://json-schema.org/draft/2020-12/schema'
  f=J/(key+'.json');s=J/(key+'.schema.json')
  dump(f,obj);dump(s,schema);validate(js(f),js(s));assert js(f)==obj
 save(D/'dashboard_catalog.csv',index)
 print(len(feeds),len(index))
if __name__=='__main__':build_dash()
