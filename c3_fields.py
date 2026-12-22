from c3_run import *
def run_fields():
 base=rd(R/'multi_attribute_b1_1/feature_lineage.csv').set_index('field')
 stats=rd(D/'feature_train_stats.csv')
 direct=['id','address','full_name']
 targets=dict(balance='Balance Group',age='Age Group',gender='Gender',married='Encoded Marital Status',occupation='Occupation',origin_province='Geographic',exit='Churn')
 risk=dict(id='Khóa duy nhất',address='Liên kết địa chỉ theo nhóm',full_name='Tra giới trên khóa lặp',balance='Nguồn ngưỡng số dư',age='Nguồn nhãn tuổi',gender='Nhãn giới',married='Proxy tuổi theo B1.1',occupation='Nghề và quan hệ tài chính',origin_province='Nhãn địa lý',exit='Nhãn churn',credit_sco='Điểm và tỷ số phụ thuộc',monthly_ir='Proxy số dư theo B3.3',risk_score='Nguồn điểm chưa rõ',nums_card='Liên hệ sử dụng sản phẩm',nums_service='Liên hệ sử dụng sản phẩm',tenure_ye='Thâm niên và thời điểm tạo',active_member='Có thể đo sau biến cố',created_date='Thâm niên',last_active_date='Có thể đo sau biến cố',last_transaction_month='Mốc và đơn vị chưa biết',balance_income_ratio='Chứa số dư sau nhiễu',customer_value_score='Giữ tổ hợp điểm và thâm niên',risk_credit_ratio='Giữ liên hệ rủi ro và tín dụng')
 rows=[]
 for c in stats.field.unique():
  v=stats[stats.field==c];gs=[k for k,g in groups.items() if c in g or set(deps.get(c,[]))&set(g)]
  roles=[]
  if c=='exit':roles+=['A']
  if gs and c not in direct:roles+=['B']
  if c in deps or c in ['tenure_ye','created_date','full_name','address','digital_behavior']:roles+=['C']
  if c in direct:roles+=['D']
  if c in targets:roles+=['E']
  if c in deps:roles+=['F']
  if c not in ['exit','id','origin_province']:roles+=['G']
  part=c in sc['churn']
  necessity='Nhãn nội bộ, cấm làm đầu vào' if c=='exit' else 'Không phát cho learner' if not part else 'Không có yêu cầu nối dòng' if c in direct else 'Có thể tính theo nguồn, cần xét dư thừa' if c in deps else 'Chưa chứng minh bắt buộc'
  operation='exclude' if not part else 'token' if c in direct else 'noise' if c in pr.NOISE else 'epoch days' if c in pr.DATES else 'recompute after protection' if c in deps else 'unchanged'
  if c=='id':operation='Full hash then exclude'
  rows.append(dict(field=c,dtype=v.raw_dtype.iloc[0],business_evidence=base.loc[c,'reason'],roles='|'.join(roles),groups='|'.join(gs) or 'none',direct_identifier=c in direct,sensitive_target=c in targets,protection=operation,raw_learner=part,full_learner=part,age_schema=c in sc['age'],balance_schema=c in sc['balance'],derived_from='|'.join(deps.get(c,[])) or 'none',parent_of='|'.join(k for k,b in deps.items() if c in b) or 'none',target_dependency=targets.get(c,'Balance Group source descendant' if c=='balance_income_ratio' else 'not documented'),proxy_risk=risk.get(c,'Nguồn tạo điểm hoặc phân đoạn chưa xác minh'),utility_justification='Định nghĩa churn' if c=='exit' else 'Không là đặc trưng' if not part else 'Kiểm tra nhóm '+','.join(gs) if gs else 'Chỉ giữ theo baseline, chưa tách được',release_necessity=necessity,evidence_source='B1.1 feature_lineage.csv, protocol.py, C3 train stats',uncertainty='Công thức đã biết, nguồn CSV chưa rõ' if c in deps else 'Không có mã sinh và từ điển đầy đủ',**{f'{k}_{s}':int(v[v.seed==s][k].item()) for k in ['missing','cardinality'] for s in seeds}))
 save(D/'feature_inventory.csv',rows)
 assoc=[];purity=[]
 for s in seeds:
  d,tr,va=inputs(s);a=full(d,tr,va,s,'geography').loc[tr];ys=labels(d,tr,s)
  for child,parents in deps.items():
   for f in parents:
    assoc.append(dict(seed=s,derived=child,parent=f,spearman_with_full=a[child].corr(a[f],method='spearman'),spearman_with_raw=a[child].corr(d.loc[tr,f],method='spearman')))
  for t in tasks:
   for c in sc[t]:
    y=ys[t].loc[tr];g=y.groupby(a[c]).agg(['size','nunique'])
    purity.append(dict(seed=s,task=t,field=c,keys=len(g),repeated_rows=g[g['size']>1]['size'].sum(),impure_keys=(g['nunique']>1).sum(),train_label_copy=a[c].equals(y) or np.array_equal(a[c],y)))
 save(D/'derived_associations.csv',assoc);save(A/'train_proxy_checks.csv',purity)
 print(pd.DataFrame(assoc).groupby(['derived','parent']).spearman_with_raw.agg(['min','max']))
 print(pd.DataFrame(purity).query('impure_keys==0 and repeated_rows>0').field.unique())
if __name__=='__main__':run_fields()
