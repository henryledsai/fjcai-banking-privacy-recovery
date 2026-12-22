from c51_audit import *
def calculate():
 c=rd(O/'data/operational_error_analysis.csv')
 v=rd(O/'data/validation_metrics_48.csv').set_index(['task','model','seed','config'])
 assert len(c)==6 and c.full_to_v2_changed_rows.isna().all()
 rows=[];be=[]
 for model,a in c.groupby('model'):
  for policy,stem in [('own','v2_own'),('V1_fixed','v2_fixed')]:
   for r in a.to_dict('records'):
    for k in ['fp','fn']:
     for conf,p in [('Full','full'),('V2','v2_own')]:assert r[p+'_'+k]==v.at[('churn',model,r['seed'],conf),k]
     assert r['v2_fixed_'+k]-r['full_'+k]==r['score_step_'+k]
    for ratio in [1,2,5,10,20]:
     base=r['full_fp']+ratio*r['full_fn'];cand=r[stem+'_fp']+ratio*r[stem+'_fn']
     rows.append(dict(model=model,policy=policy,seed=r['seed'],ratio=ratio,full_cost=base,v2_cost=cand,delta=cand-base))
   for s in [42,43,44,'mean']:
    b=a if s=='mean' else a[a.seed==s]
    x=(b[stem+'_fp']-b.full_fp).mean();y=(b[stem+'_fn']-b.full_fn).mean()
    val=-x/y if y else None
    be.append(dict(model=model,policy=policy,seed=s,delta_fp=x,delta_fn=y,positive_break_even=val if val and val>0 else None,v2_cheaper_for=('below' if y>0 else 'above') if val and val>0 else ('all positive ratios' if x<0 or y<0 else 'none')))
 a=pd.DataFrame(rows);save(D/'cost_scenarios.csv',a);save(D/'cost_break_even.csv',be)
 ag=a.groupby(['model','policy','ratio']).agg(full_mean=('full_cost','mean'),v2_mean=('v2_cost','mean'),mean_delta=('delta','mean'),sample_sd=('delta','std'),minimum=('delta','min'),maximum=('delta','max'),v2_cheaper_seeds=('delta',lambda z:(z<0).sum())).reset_index()
 save(D/'cost_summary.csv',ag)
 print(ag[['model','policy','ratio','mean_delta','minimum','maximum','v2_cheaper_seeds']].to_string(index=False));print(pd.DataFrame(be).to_string(index=False))
 risks={'last_active_date':('cao','Hoạt động cuối có thể cập nhật sau quyết định rời.','Chốt nhật ký tại mốc dự báo và xác minh thứ tự sự kiện.'),'last_transaction_month':('cao','Mã số có hơn 10.000 mức, chưa biết đơn vị hay thời điểm chốt.','Lấy định nghĩa, thời gian giao dịch gốc và múi giờ.'),'created_date':('thấp hơn, có điều kiện','Ngày tạo thường sớm nhưng thiếu mốc exit, có thể mã hóa thế hệ.','Xác minh ngày tạo đầu tiên và ngày có sẵn.'),'tenure_ye':('cao','Thâm niên có thể tính đến lúc đóng hoặc ngày trích xuất.','Tính lại từ ngày mở và ngày cắt đã xác nhận.'),'engagement_score':('cao','Tổng hợp hoạt động có thể dùng cả cửa sổ sau biến cố, lan sang customer_value_score.','Kiểm tra công thức, cửa sổ và thời điểm chạy.'),'active_member':('cao','Trạng thái tại lúc trích xuất có thể phản ánh kết quả churn.','Kiểm tra ngày hiệu lực và quan hệ với exit.'),'customer_segment':('chưa rõ','Phân đoạn có thể được cập nhật khi ngừng dịch vụ.','Kiểm tra lịch sử phân đoạn, nguồn và phiên bản.'),'loyalty_level':('chưa rõ','Xếp hạng có thể dùng thời hạn tồn tại trọn vòng đời.','Kiểm tra cửa sổ điểm, ngày đóng băng hạng.'),'digital_behavior':('cao','Tóm tắt hành vi có thể gồm thời kỳ vắng hoạt động sau biến cố.','Kiểm tra cửa sổ và độ trễ ghi nhận.'),'risk_segment':('chưa rõ','Chưa xác nhận biến nguồn, có thể cập nhật sau biến cố.','Kiểm tra đầu vào, thời điểm chấm và ngày hiệu lực.'),'cluster_group':('chưa rõ','Có thể phân nhóm trên toàn mẫu hoặc dùng biến sau mốc.','Kiểm tra tập fit, nhãn đầu vào và phiên bản mô hình phân cụm.')}
 ts=rd(Q/'data/temporal_checks.csv');stats=rd(Q/'data/feature_train_stats.csv');unknown=set(data('candidate_schema').query('provenance=="unknown provenance"').field)
 out=[]
 for f,(risk,issue,action) in risks.items():
  z=ts[ts.field==f].signed_order_auc_exit;u=stats[stats.field==f].cardinality
  out.append(dict(field=f,priority=risk,unknown_provenance=f in unknown,train_levels_min=u.min(),train_levels_max=u.max(),prior_order_auc_min=z.min(),prior_order_auc_max=z.max(),certainty='C3 train counts verified, ordering relative to exit unknown',mechanism=issue,required_evidence=action))
 save(D/'temporal_audit.csv',out)
 targets=[('Geographic','origin_province','TP.HCM vs rest','hidden','roc_auc',0),('Gender','gender','female vs male','hidden','roc_auc',30),('Age Group','age','age >= 50','hidden','roc_auc',30),('Encoded Marital Status','married','nominal 0..3','hidden','macro_f1',30),('Occupation','occupation','10 original labels','hidden','macro_f1',30),('Balance Group','balance','>= raw training median','perturbed exposure','distortion and migration',0),('Balance Group','balance','>= raw training median','controlled removal','roc_auc',30)]
 cols=js(O/'protocol/locked_protocol.json')['schemas']['V2']
 out=[]
 for t,f,rule,mode,metric,fit in targets:
  use=[k for k in cols if not(mode=='controlled removal' and k in ['balance','balance_income_ratio'])]
  assert (f in use)==(mode=='perturbed exposure')
  out.append(dict(target=t,source=f,definition=rule,mode=mode,primary=metric,fields=len(use),schema='|'.join(use),additional_fits=fit,churn_schema_compatible=len(use)==20))
 save(D/'residual_design.csv',out)
 costs=[]
 for phase,f,k in [('V1',Q/'audit/convergence.csv','seconds'),('V2',O/'audit/convergence.csv','fit_seconds')]:
  a=rd(f)
  if phase=='V1':a=a.query('task in ["geography","churn"] and config=="Full"')
  for model,z in a.groupby('model'):costs.append(dict(phase=phase,model=model,observations=len(z),basis=k,mean_s=z[k].mean(),min_s=z[k].min(),max_s=z[k].max(),projected_runs=30))
 save(D/'timing_basis.csv',costs);print(sum(r['mean_s']*30 for r in costs))
 save(D/'resource_scenarios.csv',[dict(plan=plan,lr_fits=lr,hgb_fits=hgb,probe_fits=probe,inner_predictions=inner,outer_evaluations=outer,paired_outer=paired,comparison_scope=scope) for plan,lr,hgb,probe,inner,outer,paired,scope in [
 ('primary 3x5 + inner holdout',60,60,0,120,120,60,'V2 vs V1 per task and model'),
 ('nested alternative 3 inner folds plus refit',240,240,0,360,120,60,'alternative not cumulative'),
 ('residual extension only',75,75,0,150,150,0,'5 V2-only targets, no V1 comparator'),
 ('direct balance exposure',0,0,0,0,15,0,'direct measurement without fit'),
 ('optional frozen extension only',0,0,480,480,480,240,'4 encoders x 2 pools x 2 releases x 2 tasks x 15')]])
 print('sizes',[(d.name,sum(f.stat().st_size for f in d.iterdir() if f.is_file())) for d in [O/'validation_probabilities',O/'models']])
if __name__=='__main__':calculate()
