from c6_sources import *
title='A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation'
phases="""Reconstruction|60|108|48 alias|test|reconstruction_108|Reconstruction V2
B1|0|0|pilot cục bộ dừng, 24 tham chiếu không nhập|audit|MULTI_ATTRIBUTE_B1_AUDIT.md|B1
B1.1|24|24|pilot không lưu pipeline|validation|MULTI_ATTRIBUTE_B1_1_REPORT.md|B1.1
B2|24|24|fit lại, không nhập điểm pilot|test|MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT.md|B2
B3|96|96|probe đóng băng, hai pooling|test|MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md|B3
B3.1|0|0|kiểm khả thi|audit|EXTENDED_ATTRIBUTE_FEASIBILITY_REPORT.md|B3.1
B3.2|48|48|36 chính và 12 ablation pilot|validation|EXTENDED_ATTRIBUTE_B3_2_PILOT_REPORT.md|B3.2
B3.3|0|48|dùng 48 pipeline B3.2, 12 ablation riêng|test|EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md|B3.3
B3.4|134|134|10 lượt lỗi riêng ngoài 134|test|EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md|B3.4
B3.4.1|10|10|thay 10 lỗi, 9 cặp liên quan|test|EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md|Recovery V2
Geographic Frozen|48|48|4 encoder × 2 pooling × 2 điều kiện × 3 seed|test|TRANSFORMER_COMPARISON_PROTOCOL.md|Frozen original / V2
B4|0|360|tổng hợp, 180 cặp, 12 ablation ngoài|test|v1_360|B4
C1–C2|0|108|đọc lại reconstruction, 6 điểm ghép|test đã lưu|c1_2_privacy_utility_6|C1–C2
C3|120|126|6 dùng lại B3.3|validation|c3_summary|C3
C4|12|48|36 từ C3|validation|c4_privacy_utility_summary|C4
C5.1|0|0|kiểm toán thiết kế|audit|C5_1_DATA_INDEPENDENCE_AUDIT.md|C5.1
C5.2|120|120|60 cặp, hai chính sách|outer|c52_fold_summary|C5.2
C5.3|150|180|30 địa lý từ C5.2, phơi lộ riêng không fit|outer|c53_primary|C5.3
C6|0|0|tổng hợp đóng băng|audit|evidence_registry|C6.1.0"""
claims="""S|Tái dựng khớp 47/122 ô|paper_122|R|printed precision|Không có dự đoán gốc|Tái dựng một phần|Mã gốc đã được phục hồi
S|Full V1 thay đổi rất ít AUC địa lý của LR và HGB|c1_2_privacy_utility_summary|R|Δ AUC|Ba seed giao nhau|Mức thay đổi quan sát nhỏ|Chứng minh tương đương
S|B4 đủ 360 khóa và 180 cặp|paired_main_180|B4|số cặp|10 probe phục hồi|Đủ ma trận công bố nội bộ|360 lần huấn luyện encoder
E|Thứ hạng pooling phụ thuộc nhiệm vụ và encoder|b4_method_contrasts|B4|Mean − First|So nhiều phương pháp|Chênh lệch mô tả|Pooling tốt nhất toàn cục
S|Token tên giữ liên hệ với nhãn giới trên khóa khớp|c3_token_linkability_summary|C3|coverage và conditional accuracy|Cần dữ liệu gắn nhãn|Rủi ro khi phát token|Tái định danh người thật
E|G2 đóng góp phần lớn mức giảm địa lý của A|c4_privacy_utility_summary|C4|AUC|Cùng validation chọn A|Động cơ thiết kế|Hiệu quả nhân quả của từng cột
S|Địa lý giảm ở 30/30 cặp ngoài|c52_fold_summary|C5.2|Δ AUC|Hai mô hình, mẫu nội bộ|Giảm nhất quán trong thiết kế|Chặn được mọi đối thủ
P|A giữ thứ hạng churn gần V1|c52_bootstrap_intervals|C5.2|Δ AUC|CI chứa 0, không margin|Hiệu trung bình nhỏ|Nghiệp vụ tương đương
S|Ngưỡng thay đổi số FP và FN|c52_transitions_mean|C5.2|Δ FP và FN|Ngưỡng từ inner|Đếm thay đổi cùng dòng|AUC bằng nhau nên quyết định giống nhau
E|Chi phí phụ thuộc tỷ lệ FN/FP|c52_cost_summary|C5.2|Δ cost/1000|Chi phí giả định|Độ nhạy kịch bản|Lợi nhuận ngân hàng
S|A giữ nhóm số dư khoảng 99,746%|c53_direct_balance|C5.3|retained|Median theo train|Phơi lộ trực tiếp cao|Xác định số dư chính xác
S|Khi ẩn nguồn, nhóm số dư vẫn suy ra được|c53_primary|C5.3|ROC-AUC|18 cột, nhị phân|Phân nhóm có tín hiệu mạnh|Khôi phục số dư liên tục
P|Giới gần mốc ngẫu nhiên|c53_primary|C5.3|ROC-AUC|Chỉ LR và HGB|Chưa có bằng chứng xếp hạng ổn định|Dữ liệu an toàn
S|Tuổi và nghề còn tín hiệu|c53_primary|C5.3|AUC và Macro F1 riêng|Các mốc khác nhau|So với baseline từng đích|Xếp hạng chéo metric
S|Dự đoán hôn nhân tập trung mã 1|c53_class_summary|C5.3|share và recall|Mã danh nghĩa|Xem từng lớp|Suy diễn ý nghĩa xã hội
E|monthly_ir có liên hệ với nhóm số dư|c53_proxy_summary|C5.3|độ đúng theo decile|Thiếu mã sinh|Liên hệ thống kê|Nguồn sinh tất định
U|A làm tăng rủi ro số dư so với B4|comparability|B4 và C5.3|ROC-AUC|Khác schema và mẫu|Chỉ mô tả hai mức|Kết luận tăng do V2
U|Nhiễu 1% bảo đảm DP|c53_lineage|V1 và A|sigma|Không có phân tích độ nhạy|Nêu tham số nhiễu|Bảo đảm riêng tư tuyệt đối
X|Có thể dùng cho khách hàng thật|comparability|C5.2 và C5.3|ngoại kiểm|Dữ liệu tổng hợp|Cần nguồn và đánh giá ngoài|Sẵn sàng triển khai
X|Churn dự báo hành vi tương lai|c52_mean_metrics|C5.2|ROC-AUC|Chưa có mốc exit|Phân loại hồi cứu|Dự báo tương lai đã xác minh
U|Đóng góp mới trên toàn thế giới|phase_inventory|C6|phạm vi|Chưa tổng quan hệ thống|Mở rộng so với bản thảo|Tính mới toàn cầu"""
def build():
 inventory=pd.DataFrame([s.split('|') for s in phases.splitlines()],columns='phase successful_new_fits configs reuse scope evidence protocol'.split())
 for k in ['successful_new_fits','configs']:inventory[k]=inventory[k].astype(int)
 save(D/'phase_inventory.csv',inventory)
 levels=dict(S='Supported within scope',P='Partially supported',E='Exploratory',U='Unsupported',X='Requires external validation')
 rows=[]
 for i,s in enumerate(claims.splitlines(),1):
  l,c,f,p,m,h,y,n=s.split('|');assert (D/(f+'.csv')).exists()
  rows.append(dict(claim_id=f'K{i:02}',claim=c,source=p,evidence='data/'+f+'.csv',protocol={'R':'Reconstruction V2','B4':'B4 by source version'}.get(p,p),metric=m,support=levels[l],limitation=h,allowed=y,avoid=n))
 save(D/'claims.csv',rows)
 t=table('c53_bootstrap_intervals')
 flagged=t[(t['mean']<t.lo-1e-12)|(t['mean']>t.hi+1e-12)]
 assert len(flagged)==7 and set(flagged.metric)=={'ece','spearman'}
 save(D/'interval_flags.csv',flagged)
 for f,g in table('paired_main_180').groupby('source_ci'):
  s=rd(f);k=['delta','lower','upper'] if 'delta' in s else ['delta_auc','lower_95','upper_95']
  near(s.iloc[g.source_line.to_numpy()-2][k].values,g[['delta','lower','upper']].values)
 b=table('v1_360')
 assert len(rd(R/'extended_attribute_b3_4/failed_probes.csv'))==10
 assert len(js(R/'extended_attribute_b3_3_official/reuse.json')['source']['records'])==48
 q=table('evidence_registry')
 q.loc[q.phase=='B4','unit']=np.select([b.recovered,b.protocol_version=='B3.3',b.protocol_version=='Reconstruction V2',b.method_type=='Frozen'],['recovered probe','B3.2 fitted, B3.3 scored','reused reconstruction','frozen probe'],'B2 tabular')
 q.loc[q.phase=='B33-ablation','unit']='B3.2 fitted, B3.3 ablation'
 q.loc[q.phase=='C53','condition']=np.where(q[q.phase=='C53'].task=='balance','controlled_18','A_20')
 q['result_key']=q.id
 for i,r in q.iterrows():
  if r.unit=='alias':
   x=q[(q.phase=='R')&(q.method==r.method)&(q.task==r.task)&(q.seed==r.seed)&(q.condition==r.fit_condition)]
  elif r.unit=='reused reconstruction':
   x=q[(q.phase=='R')&(q.method==('LR' if r.method.startswith('Logistic') else 'HGB'))&(q.task=='geography')&(q.seed==r.seed)&(q.condition==r.condition.lower())]
  elif r.unit=='reuse' and r.phase=='C4':
   x=q[(q.phase=='C3')&(q.method==r.method)&(q.task==r.task)&(q.seed==r.seed)&(q.condition==r.condition)]
  elif r.unit=='reuse' and r.phase=='C53':
   x=q[(q.phase=='C52')&(q.method==r.method)&(q.task==r.task)&(q.repeat==r['repeat'])&(q.fold==r.fold)&(q.condition=='V2')]
  else:continue
  near(x.value.item(),r.value);q.loc[i,'result_key']=x.id.item()
 save(D/'evidence_registry.csv',q)
if __name__=='__main__':build()
