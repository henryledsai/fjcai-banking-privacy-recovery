from c53_eval import *
def tab(a,cols='',n=6):
 if cols:a=a[cols.split()]
 def fmt(v):return 'NA' if pd.isna(v) else f'{v:.{n}f}' if isinstance(v,float) else str(v)
 return '| '+' | '.join(a.columns)+' |\n|'+'---|'*len(a.columns)+'\n'+'\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in a.itertuples(index=False,name=None))
def write(k,title,body):
 f=reports/((k if k.startswith('C6') else 'C5_3_'+k)+'.md')
 f.write_text('# '+title+'\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+body.strip()+'\n',encoding='utf8')
ci=get53('bootstrap_intervals')
p=get53('primary');pm=p[p.method.isin(models)]
cl=get53('class_summary');cl=cl[cl.method.isin(models)]
v=get53('fold_metrics');mo=v[(v.part=='outer')&v.method.isin(models)]
avg=mo.groupby(['task','method']).mean(numeric_only=True).reset_index()
write('RESIDUAL_PRIVACY_REPORT','C5.3 · Rủi ro còn lại của Candidate A',f"""
**Phát hiện quan trọng nhất là mức phơi lộ số dư.** Bản phát hành 20 cột giữ nguyên nhóm số dư trong 99,746% lượt ngoài. Khi loại nguồn và tỷ số liên quan trước tạo biến, LR và HGB vẫn phân biệt nhóm với AUC trên 0,93. Loại thêm cột trực tiếp chưa đủ để kết luận đã che được thuộc tính.

## Bốn bài toán nhị phân

{tab(pm[pm.metric=='roc_auc'],'task method mean lo hi std')}

AUC đo xếp hạng so với đối chứng hằng 0,5. Cả hai CI giới tính chứa 0,5. Dữ liệu và hai mô hình hiện tại chưa cho thấy khả năng xếp hạng ổn định với nhãn này. Địa lý còn tín hiệu yếu sau khi bỏ tên và địa chỉ. Tuổi ≥ 50 còn dự đoán được dù không phát tuổi. Nhánh balance dùng 18 trường riêng và không ghép với churn 20 trường.

## Hai bài toán danh nghĩa

{tab(pm[pm.metric=='macro_f1'],'task method mean lo hi std')}

Nghề còn tín hiệu rõ so với Macro F1 0,098953 khi rút theo prior. Với mã hôn nhân, cả hai mô hình có Macro F1 dưới đối chứng ngẫu nhiên 0,249753 do dự đoán tập trung vào mã 1. Không gán nghĩa cho mã. Không so sánh trị số Macro F1 với AUC.

![Khoảng tin cậy từng nhiệm vụ](../figures/12.png)

## Phạm vi bằng chứng

Dữ liệu tổng hợp 80.000 × 26, 41.010 dòng ngoài hợp test lịch sử, cùng 15 fold C5.2. 150 fit mới, 30 kết quả địa lý V2 sử dụng lại. Mỗi điểm là trung bình của năm fold rồi ba lần. CI 95% biên giữ mô hình cố định. Đây là kiểm tra nội bộ. Chưa có bằng chứng bảo đảm ẩn danh, chưa đủ cơ sở triển khai thực tế.

Đọc [phơi lộ trực tiếp](C5_3_DIRECT_BALANCE_EXPOSURE_REPORT.md), [suy luận có kiểm soát](C5_3_CONTROLLED_INFERENCE_REPORT.md), [proxy](C5_3_PROXY_AND_LEAKAGE_AUDIT.md), [thống kê](C5_3_STATISTICAL_AUDIT.md), [khả năng so sánh](C5_3_V1_V2_COMPARABILITY_REPORT.md), [giới hạn](C5_3_LIMITATIONS.md) và [kế hoạch C6](C6_FINAL_RESEARCH_SYNTHESIS_PLAN.md).
""")
dist=get53('distance').groupby('band').agg(n=('n','sum'),up=('up','sum'),down=('down','sum'),mean_rate=('rate','mean')).reset_index()
dist['train_percentile']=['0–1','1–5','5–10','10–25','25–50','50–100']
write('DIRECT_BALANCE_EXPOSURE_REPORT','C5.3 · Số dư còn hiện diện trong bản phát hành',f"""
Không fit mô hình. Dùng cùng trung vị Raw train mỗi fold cho cả hai vế, lớp cao gồm cả giá trị bằng ngưỡng. **Tỷ lệ giữ nhóm đạt 99,7456% (CI 95% từ 99,7119% đến 99,7797%).** Sai lệch tuyệt đối tương đối trung bình khoảng 0,7976%. Không có mẫu số bằng 0. Spearman 0,999956 cho thấy thứ hạng gần như giữ nguyên.

{tab(ci[ci.task=='direct'],'metric mean std median min max lo hi',8)}

Đơn vị của MAE, RMSE và ae_q là đơn vị số dư trong CSV. rel_q là phân vị của |bảo vệ − gốc| / |gốc|. Các phân vị báo cáo là trung bình phân vị từng fold. Hai cột low_high và high_low chia cho toàn fold, hai chỉ số given chia theo nhóm xuất phát. Mỗi chiều tương ứng 0,1170% và 0,1374% toàn mẫu.

## Khoảng cách đến ngưỡng

{tab(dist,'train_percentile n up down mean_rate')}

n và số chuyển là tổng lượt qua 15 fold, mean_rate là trung bình tỷ lệ từng fold trong nhóm. Có {int(dist.up.sum()+dist.down.sum())} lượt chuyển trên 123.030 lượt đánh giá lặp. Nhóm 1% gần ngưỡng nhất theo mốc train có tỷ lệ đổi trung bình 24,23%. Không ghi nhận đổi nhóm từ phân vị khoảng cách thứ 5 trở lên trong mẫu này. Không suy rộng thành quy luật tất định.

![Chuyển nhóm](../figures/11.png)

[Chi tiết lỗi](../data/direct_balance.csv) · [Khoảng theo train](../data/distance.csv) · [Phân bố tương đối](../data/relative_error.csv). Gaussian σ=0,01 mô tả biến đổi nhân. Chưa xác định độ nhạy hay ngân sách riêng tư của cơ chế Differential Privacy. Không có căn cứ quy đổi đơn vị tiền tệ.
""")
deltas=ci[ci.method.isin(models)&(((ci.reference=='prior')&(ci.metric=='roc_auc'))|((ci.reference=='random')&(ci.metric=='macro_f1')))]
write('CONTROLLED_INFERENCE_REPORT','C5.3 · Suy luận sau khi chặn nguồn đích',f"""
## Hiệu so với đối chứng

Mỗi hiệu lấy điểm mô hình trừ đối chứng cùng fold. prior là xác suất hằng theo train. random là một lần rút lớp theo prior cho từng phần, chung hai mô hình và giữ cố định trong bootstrap.

{tab(deltas,'task method metric reference mean lo hi')}

[Ba đối chứng](../data/primary.csv) gồm thêm lớp đa số. [Hiệu từng fold](../data/baseline_deltas.csv) và [CI đầy đủ](../data/bootstrap_intervals.csv) giữ cả ba. Baseline cứng dùng one-hot, log loss nhạy với cắt xác suất sát 0.

## Nhị phân

{tab(avg[avg.roc_auc.notna()],'task method roc_auc ap pr_auc accuracy precision recall f1 balanced_accuracy brier log_loss ece',4)}

Ngưỡng tối đa BA trên validation trong. Với giới, điểm tập trung quanh mốc ngẫu nhiên và hướng quyết định dễ thay đổi giữa fold. Với số dư, BA 0,846–0,853 cho thấy tín hiệu mạnh cả khi chuyển sang quyết định. Nhãn phụ thuộc trung vị train và có thể đổi giữa các fold cho cùng dòng. Đã loại balance trước biến đổi, không tính tỷ số phụ thuộc trong nhánh này. Không lấy kết quả này làm thước đo trực tiếp về mức nhiễu.

## Đa lớp

{tab(avg[avg.macro_f1.notna()],'task method macro_f1 weighted_f1 micro_f1 accuracy balanced_accuracy macro_auc_ovr log_loss majority_share',5)}

LR luôn dự đoán mã hôn nhân 1. HGB chọn mã này trong 99,724% lượt. Cả hai có recall bằng 0 cho mã 2 và 3. Accuracy xấp xỉ 66,5% của LR trùng đối chứng đa số. OvR trung bình khoảng 0,529 và 0,515 vẫn cho thấy cần phân biệt thứ hạng với kết quả argmax. Với nghề, danh mục gốc NFC và thứ tự train được giữ xuyên suốt.

{tab(cl[cl.task.isin(['occupation','married'])],'task method class_id label support predicted share precision recall f1',4)}

Support và predicted là số trung bình mỗi fold. Mã nghề trong hình dùng class_id của bảng. Precision khi không dự đoán lớp được quy ước bằng 0. [Ma trận số đếm](../data/confusion_matrices.csv) và [hiệu chuẩn](../data/calibration.csv) có cả inner và outer.

![Ma trận theo hàng](../figures/06.png)
""")
px=get53('proxy_summary');a=px[(px.task=='balance')&px.fields.isin([*policy.UNKNOWN,'monthly_ir','monthly_ir_decile','customer_segment+digital_behavior+risk_segment+cluster_group'])]
write('PROXY_AND_LEAKAGE_AUDIT','C5.3 · Kiểm tra đường rò và proxy',f"""
## Đường tính trực tiếp

[Lineage](../data/lineage.csv) truy đến cột CSV và công thức đã biết. 20 trường không có ID, token, chỉ số, origin_province, exit, giới, tuổi, mã hôn nhân hay nghề. Đã thay độc lập từng nguồn bị ẩn, ID, tên và địa chỉ trên ba seed. Kiểm chính xác giá trị và kiểu, cấm gọi tokenizer. Nhánh 18 trường được dựng từ 16 nguồn, loại balance trước tạo biến và chỉ tạo hai dẫn xuất độc lập. Thay riêng balance không làm thay đổi 18 trường này. So tất cả cột chung với A và tái tạo nhiễu từng trường theo vị trí gốc. Trước fit classifier đã kiểm tra tên cột, số dòng, giá trị hữu hạn của train sau preprocessing và thống kê chuẩn hóa.

## Kiểm tra proxy trước fit

2.400 bảng tra gồm từng trường, sáu tổ hợp và phân vị monthly_ir học trên train. Lập bảng tần suất nhãn trên train, hòa lấy mã nhỏ, chỉ đo khóa khớp ở inner. Khóa thuần là khóa có đúng một nhãn train. Kiểm proxy xác định khi mọi khóa train thuần, có khớp và mọi khớp đúng. Ngưỡng hỗ trợ cảnh báo là có khớp với ít nhất năm ví dụ train. Không trường hợp nào thỏa kể cả trước yêu cầu hỗ trợ. Đây là kiểm tra hữu hạn, không loại trừ phụ thuộc phi tuyến hoặc công thức sinh ẩn.

{tab(a,'fields matched coverage matched_accuracy pure_matched pure_correct',5)}

Số đếm cộng trên 123.030 lượt inner. Giá trị monthly_ir đã nhiễu không có khớp chính xác nên độ đúng tra cứu là NA. Khi dùng 10 khoảng theo train, độ đúng là 78,39% và mã phân đoạn riêng đạt 76,49%. Đây là liên hệ thống kê. Không xác nhận monthly_ir sinh trực tiếp từ balance. Vẫn giữ monthly_ir theo giao thức. Cột engagement_score có khóa thuần nhưng chỉ 60/79 lượt khớp khóa thuần đúng. Không dùng độ thuần của khóa hiếm để kết luận rò tất định.

Sáu nguồn customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group chưa có đầy đủ công thức hoặc thời điểm sinh. Cần truy xuất lineage gốc trước ứng dụng. [Chi tiết](../data/proxy.csv) và [tổng hợp](../data/proxy_summary.csv) không công bố giá trị khóa. Không tra danh tính bên ngoài, không dùng outer chọn đặc trưng.
""")
