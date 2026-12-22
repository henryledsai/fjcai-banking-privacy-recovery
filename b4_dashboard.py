from b4_more import *
tables=dict(experiment_summary=su,method_comparison=rank,target_comparison=top,paired_summary=ps,ablation_summary=rd(A/'ablation_summary.csv'))
meta=dict(schema_version='1.0.0',phase='B4',seeds=seeds,targets=targets,methods=methods,delta='Full - Raw',spread='sample SD, ddof=1',ablation='Balance Group ROC-AUC, with minus without monthly_ir',nulls='Not applicable or unavailable. CSV uses NA.')
def obj(pr):return dict(type='object',properties=pr,required=list(pr),additionalProperties=False)
def check(v,s):
 if 'const' in s:assert v==s['const'];return
 t=s['type']
 typ={int:'integer',float:'number',bool:'boolean',str:'string',dict:'object',list:'array',type(None):'null'}[type(v)]
 assert typ in (t if isinstance(t,list) else [t])
 if typ=='object':
  assert set(v)==set(s['required']) and not s['additionalProperties']
  for k,val in v.items():check(val,s['properties'][k])
 if typ=='array':
  assert s['minItems']<=len(v)<=s['maxItems']
  for val in v:check(val,s['items'])
 if typ=='number':assert np.isfinite(v)
def export():
 schema={'$schema':'https://json-schema.org/draft/2020-12/schema','$defs':{'metadata':obj({k:{'const':v} for k,v in meta.items()})}}
 dump(D/'metadata.json',meta)
 save(D/'metadata.csv',[dict(key=k,value=json.dumps(v,ensure_ascii=False)) for k,v in meta.items()])
 docs=['# Dashboard · 1.0.0','','Mỗi tệp JSON dùng #/$defs/ cùng tên trong schema.json. Metadata ghi phạm vi, danh mục theo thứ tự và quy ước. Mỗi dòng là thống kê ba seed, thiếu hoặc không áp dụng ghi null (CSV ghi NA). Khóa theo thứ tự bảng bên dưới lần lượt là target × method × condition, target × method, target, target × method và model × condition.','','ROC-AUC cho bốn đích nhị phân, Macro F1 cho hai đích đa lớp. Điểm trên [0,1]. Delta là Full trừ Raw. Xếp hạng giảm dần theo điểm trung bình, 1 cao nhất. Các khoảng tin cậy được đếm theo seed. Không cộng điểm khác thước đo.']
 desc=dict(target='Thuộc tính',method='Phương pháp',condition='Dạng dữ liệu',family='Họ mô hình',pooling='Cách gộp token',method_type='Bảng hoặc encoder đóng băng',metric='Chỉ số chính',primary_metric='Chỉ số chính',bootstrap_repetitions='Số mẫu bootstrap mỗi cặp',mean='Trung bình',std='SD mẫu',min='Nhỏ nhất',max='Lớn nhất',n_seeds='Số seed',rank='Hạng trong đích và điều kiện',majority='Dự đoán lớp phổ biến hoặc AUC hằng',random_train_prior='Macro F1 ngẫu nhiên theo tỷ lệ train',reference='Mốc ngẫu nhiên',gap='Trung bình trừ mốc',below_reference='Dưới mốc',negative_ci='CI âm',positive_ci='CI dương',includes_zero='CI chứa 0',reduction_rank='Hạng giảm trong các delta âm, 1 giảm nhiều nhất',model='LR hoặc HGB',without_mean='AUC bỏ trường',with_mean='AUC có trường',without_sd='SD khi bỏ trường',with_minus_without='Chênh AUC có trừ bỏ',difference_sd='SD chênh AUC')
 for k,a in tables.items():
  arr=a.astype(object).where(a.notna(),None).to_dict('records')
  dump(D/(k+'.json'),arr);save(D/(k+'.csv'),a)
  props={};docs+=['','## '+k,'','Trường | Kiểu | Ý nghĩa','---|---|---']
  for c in a:
   t={'i':'integer','f':'number','b':'boolean'}.get(a[c].dtype.kind,'string')
   props[c]=dict(type=[t,'null'] if a[c].isna().any() else t)
   d=desc.get(c)
   if not d:
    if c.endswith('_delta'):d={'mean':'Trung bình','sd':'SD mẫu','min':'Min','max':'Max'}[c.split('_')[0]]+' của delta ghép cặp'
    elif c.startswith(('full_','raw_')):d=c.split('_')[0]+' · '+desc[c.split('_')[1]]
    else:d=('Giá trị' if c.endswith('_value') else 'Phương pháp')+' · '+dict(best_raw='Raw cao nhất',best_full='Full cao nhất',largest_reduction='delta âm nhỏ nhất',smallest_reduction='delta âm gần 0 nhất',most_stable_full='SD Full nhỏ nhất',least_stable_full='SD Full lớn nhất')[c.removesuffix('_value')]
   docs.append(f'{c} | {t} | {d}')
  schema['$defs'][k]=dict(type='array',minItems=len(a),maxItems=len(a),items=obj(props))
 schema['oneOf']=[{'$ref':'#/$defs/'+k} for k in schema['$defs']]
 dump(D/'schema.json',schema)
 (D/'data_dictionary.md').write_text('\n'.join(docs),encoding='utf8')
 for k,s in js(D/'schema.json')['$defs'].items():
  val=js(D/(k+'.json'));check(val,s)
  if k!='metadata':
   pd.testing.assert_frame_equal(pd.DataFrame(val),rd(D/(k+'.csv')),check_dtype=False,check_exact=True)
   del val[0][next(iter(val[0]))]
   try:check(val,s)
   except AssertionError:continue
   raise ValueError(k)
if __name__=='__main__':export()
