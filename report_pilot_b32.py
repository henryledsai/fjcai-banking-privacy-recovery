from pilot_b32 import *
assert read(R/'audit.json')['status']=='passed'
DROOT='runs/extended_attribute_b3_2/'
a=load('metrics_36.csv')
q=load('monthly_ir_paired.csv')
s=load('summary.csv')
b=load('baseline_comparison.csv')
pc=load('per_class_metrics.csv')
delta=load('raw_full_paired.csv')
def n(x):return f'{x:.6f}'.replace('.',',')
def table(header,rows):
    return '\n'.join(['| '+' | '.join(header)+' |','|'+'---|'*len(header)]+['| '+' | '.join(map(str,row))+' |' for row in rows])
def score(t):
    metric='roc_auc' if t=='balance' else 'macro_f1'
    rows=[]
    for m in ['LR','HGB']:
        g=a[(a.target==t)&(a.model==m)]
        v=delta[(delta.target==t)&(delta.model==m)&(delta.branch=='primary')]
        groups=[g.loc[g.condition==c,metric] for c in ['raw','full']]+[v.full_minus_raw]
        rows.append([m]+[n(u.mean())+' ± '+n(u.std()) for u in groups])
    return table(['Mô hình','Raw','Full','Full − Raw'],rows)
def aux(t):
    fields=['accuracy','balanced_accuracy','macro_precision','macro_recall','weighted_f1','auc_ovr_macro','log_loss'] if t!='balance' else ['accuracy','balanced_accuracy','precision','recall','f1','ap','pr_auc','brier','log_loss']
    g=a[a.target==t].groupby(['model','condition'])[fields].mean()
    return table(['Mô hình','Điều kiện']+fields,[[m,c.title()]+list(map(n,row)) for (m,c),row in g.iterrows()])
def write(name,paras):
    with Path(name).open('x',encoding='utf-8-sig') as fp:fp.write('\n\n'.join(paras)+'\n')
base=[]
for (t,r),g in b.groupby(['target','baseline']):
    primary='roc_auc' if t=='balance' else 'macro_f1'
    base.append([t,r,n(g[primary].mean()),n(g.accuracy.mean()),n(g.balanced_accuracy.mean()),n(g.log_loss.mean()) if r=='train_prior' else '—'])
write('EXTENDED_ATTRIBUTE_B3_2_PILOT_REPORT.md',[
'# B3.2 · Pilot đánh giá suy luận ba thuộc tính bổ sung',
'*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*',
'**Kết quả validation, chưa chấm test.** Hoàn tất 36 tổ hợp chính và 12 đối chứng khám phá. Nghề nghiệp và nhóm số dư có tín hiệu dự đoán rõ khi so với đối chứng. Với mã hôn nhân, dự đoán argmax gần như chỉ chọn lớp phổ biến nhất. Giữ cả ba mục tiêu để tránh chọn theo điểm. Chưa bổ sung kết quả chính thức.',
'## 1. Mục tiêu, nguồn và thiết kế',
'[Giao thức B3.2](EXTENDED_ATTRIBUTE_B3_2_PROTOCOL.md) được [khóa](runs/extended_attribute_b3_2/locked_protocol.json) trước fit. Kiến trúc Modular Pipeline tám mô-đun giữ nguyên. Bên nhận quan sát hai thuộc tính ứng viên còn lại và các trường hợp lệ theo từng đích. Ba đầu vào khác nhau nên không xếp hạng mức nhạy cảm giữa các đích bằng điểm số tuyệt đối.',
'Dữ liệu ngân hàng tổng hợp 80.000 × 26. Kế thừa phân hoạch thiết kế cho địa lý và churn. Với seed 42/43/44, chỉ xử lý 48.000 train và 16.000 validation theo đúng chỉ số, không lấy nhãn test. [Phân phối](runs/extended_attribute_b3_2/class_distribution.csv) đủ các lớp. Thống kê theo seed ở đây luôn dùng trung bình và SD mẫu, không gộp dòng lặp. Chỉ số phụ trong các bảng là trung bình ba seed. Hiệu tính trên điểm chưa làm tròn.',
'[Đầu vào](runs/extended_attribute_b3_2/feature_sets.csv) kế thừa B3.1. Bỏ tên, token tên, tuổi, giới tính, khóa, nhãn cũ và trường ngoài danh sách. Ẩn riêng đích trước tạo đặc trưng. Raw giữ địa chỉ, Full token hóa địa chỉ từ train và thêm nhiễu nhân σ=0,01 theo đúng vị trí số ngẫu nhiên. Không dùng dữ liệu test để cấp token. Với các nguồn số bắt buộc đã loại, dùng giá trị đệm độc lập và loại hoàn toàn cột đệm, tỷ số khỏi ma trận. Không thấy bằng chứng mới về phụ thuộc công thức trực tiếp của monthly_ir vào balance trong mã dự án.',
'![Chỉ số chính](runs/extended_attribute_b3_2/figures/primary.png)',
'## 2. Encoded Marital Status · Macro F1',
score('married'),aux('married'),
'Class 1 chiếm khoảng 66,6% train và 66,84% validation. LR chọn Class 1 trên mọi dòng ở cả hai điều kiện. HGB chọn trung bình 15.982,8/16.000 dòng vào Class 1 qua sáu lượt và không dự đoán Class 2 hoặc Class 3 ở bất kỳ lượt nào. Class 0 cũng có recall trung bình chỉ khoảng 0,14% với HGB. Các lớp bị bỏ qua vẫn có mặt trong Macro F1. Accuracy khoảng 66,8% đi cùng BA xấp xỉ 0,25 và Macro F1 khoảng 0,20, thấp hơn đối chứng rút lớp theo prior (~0,249). Weighted F1 cao hơn vì lớp đông có trọng số lớn.',
'OvR macro trên 0,5 một chút cho thấy thứ hạng xác suất và argmax có thể kể hai câu chuyện khác nhau. Không đủ căn cứ tuyên bố phân loại tốt bốn lớp. Không gán nghĩa nghiệp vụ hoặc thứ tự xã hội cho bất kỳ mã nào. Không thay class_weight hay ngưỡng theo kết quả.',
'![Phân phối dự đoán](runs/extended_attribute_b3_2/figures/married_distribution.png)',
'[F1 theo từng mã](runs/extended_attribute_b3_2/figures/married_per_class.png)',
'## 3. Occupation · Macro F1',
score('occupation'),aux('occupation'),
'Đủ 10 lớp theo thứ tự Unicode đã khóa. Mỗi lớp validation có ít nhất 1.530 dòng. Macro F1 trung bình 0,377–0,381 vượt đối chứng ngẫu nhiên khoảng 0,101. OvR macro cao vì đánh giá thứ hạng một lớp so với phần còn lại, trong khi dự đoán đúng một nghề đòi hỏi thắng cả chín lớp cạnh tranh. Không diễn giải AUC OvR như tỷ lệ dự đoán đúng.',
'Trung bình F1 trên 12 lượt nghề dao động từ khoảng 0,139 với Hưu trí đến 0,639 với Chủ Doanh nghiệp nhỏ. Chênh lệch Raw/Full nhỏ và dương ở trung bình cả hai mô hình. Không suy ra biến đổi bảo vệ luôn làm giảm khả năng suy luận.',
'![F1 từng nghề](runs/extended_attribute_b3_2/figures/occupation_per_class.png)',
'## 4. Balance Group · ROC-AUC',
score('balance'),aux('balance'),
'Trung vị Raw train cho seed 42/43/44 lần lượt là 30.984.223, 30.902.758 và 30.760.456,5 theo giá trị CSV. Không gán đơn vị tiền tệ. Mỗi train có đúng 24.000 dòng mỗi lớp. Cùng nhãn dùng cho Raw, Full và ablation. Các seed có thể gán nhãn khác nhau cho dòng gần trung vị.',
'Khả năng xếp hạng vẫn cao trên Full dù không quan sát số dư. Brier khoảng 0,128–0,130 so với 0,25 của prior cố định. Các chỉ số tại ngưỡng xác suất là chẩn đoán vì cùng validation được dùng để tối đa BA và báo điểm. Đây là suy luận nhóm tương đối từ các thuộc tính khác. Không khôi phục số dư hoặc kiểm định trực tiếp nhiễu trên balance. Xem [đối chứng monthly_ir](MONTHLY_IR_ABLATION_PILOT_REPORT.md).',
'## 5. Đối chứng',
table(['Đích','Đối chứng','Chỉ số chính','Accuracy','BA','Log loss prior'],base),
'Đối chứng dùng chung theo đích và seed. Hai lớp số dư hòa nhau trên train. Quy tắc đa số chọn Class 0, còn xác suất hằng 0,5 đi kèm quy tắc ≥ 0,5 chọn Class 1. Vì vậy F1 khác nhau dù AUC đều 0,5. Với đa lớp, prior và đa số có cùng nhãn argmax nhưng xác suất khác nhau. Đối chứng ngẫu nhiên rút một nhãn theo prior với seed cố định, không phải kỳ vọng trên nhiều lượt. [Chi tiết](runs/extended_attribute_b3_2/baseline_comparison.csv).',
'## 6. Kiểm toán và khả năng tái lập',
'Toàn bộ 48 pipeline hội tụ, không tăng số vòng. LR dùng 36–40 vòng cho mã hôn nhân, 161–172 cho nghề và 22–33 cho hai nhánh số dư. HGB chạy đủ 150 vòng mỗi lượt. Sai lệch tổng hàng xác suất tối đa dưới 10⁻¹⁵. Các tập validation có 4, 10 và 2 cột xác suất, mỗi tệp 16.000 hàng. Đối chiếu lại 768.000 hàng, 3.456.000 xác suất lớp, 24 ngưỡng nhị phân và toàn bộ ma trận nhầm lẫn. Sai lệch lớn nhất giữa tính lại và hồ sơ lưu bằng 0.',
'Đã xác minh 24 kiểm tra đầu vào gồm 4 thiết kế × 3 seed × 2 điều kiện. Không thấy thay đổi đầu vào hoặc chuỗi giá trị khi đổi độc lập nguồn nhãn. Chỉ kiểm tra văn bản trước tokenizer. Các ID huấn luyện và validation tách biệt trong từng seed. Tham số tiền xử lý chỉ học từ train. Dấu tệp chỉ số và khoảng của 180 kết quả cũ khớp hồ sơ B3.1. Không huấn luyện lại các giai đoạn cũ.',
'[36 kết quả](runs/extended_attribute_b3_2/metrics_36.csv) · [Tổng hợp](runs/extended_attribute_b3_2/summary.csv) · [Từng lớp](runs/extended_attribute_b3_2/per_class_metrics.csv) · [Ma trận](runs/extended_attribute_b3_2/confusion_matrices/) · [Ngưỡng](runs/extended_attribute_b3_2/balance_thresholds.csv) · [Kiểm toán](runs/extended_attribute_b3_2/audit.json). Các ô trống trong bảng chung là chỉ số không áp dụng. Các số đếm dạng chuỗi trong bản ghi JSON trung gian được chuyển về số khi đối chiếu.',
'## 7. Giới hạn và đề xuất',
'GO về kỹ thuật cho cả ba mục tiêu đúng như định nghĩa đã duyệt, kể cả kết quả yếu ở mã hôn nhân. Chỉ suy luận mã, không suy diễn nghĩa xã hội. Độ chính xác cục bộ của proxy không phải tỷ lệ thành công toàn dân số. Thiếu mã sinh dữ liệu, liên hệ giữa nguồn tài chính và nghề, mốc theo seed và việc đã xem validation đều hạn chế kết luận. Không kết luận an toàn, tương đương hoặc nhân quả từ pilot. Xem [kế hoạch thống kê](EXTENDED_ATTRIBUTE_STATISTICAL_PLAN.md) và [đề xuất B3.3](EXTENDED_ATTRIBUTE_B3_3_PROPOSAL.md). Dừng tại B3.2.'])
def abtable(metric):
    rows=[]
    for (m,c),v in q.groupby(['model','condition']):
        vals=[v[metric+'_'+i] for i in ['with','without','delta']]
        rows.append([m,c.title(),*[n(x.mean()) for x in vals],n(vals[2].std())])
    return table(['Mô hình','Điều kiện','Có','Bỏ','Có − bỏ','SD hiệu'],rows)
write('MONTHLY_IR_ABLATION_PILOT_REPORT.md',[
'# Đối chứng thăm dò · Vai trò của monthly_ir trong suy luận nhóm số dư',
'**Validation B3.2.** So sánh 12 lượt giữ monthly_ir thuộc nhánh chính với 12 lượt phụ bỏ trường này. Không tính nhánh phụ vào ma trận chính thức. Dùng cùng seed, mô hình, nhãn, dòng, điều kiện, thứ tự và cấu hình. Cả hai bỏ balance và balance_income_ratio trước xử lý học. Đã đối chiếu chính xác 11 trường chung sau biến đổi. Bỏ dữ liệu monthly_ir ở vị trí RNG cố định bằng đệm kỹ thuật rồi loại cột, nên không dịch nhiễu trường khác.',
'## 1. Hiệu AUC ghép cặp',
'ΔAUC monthly_ir = AUC có monthly_ir − AUC không có monthly_ir. Không nhầm với hiệu Full − Raw. Bảng ghi trung bình của ba seed và SD mẫu của hiệu.',
abtable('roc_auc'),
'![Thay đổi AUC](runs/extended_attribute_b3_2/figures/monthly_ir.png)',
'Cả 12 hiệu đều dương, từ 0,02222 đến 0,03039. Mức giảm khi bỏ trường lớn hơn về trị tuyệt đối so với mức thay đổi AUC trung bình Raw–Full dưới 0,00015 của nhánh chính. Đây là hai phép so sánh khác nhau. Khi bỏ monthly_ir, AUC trung bình vẫn từ 0,8723 đến 0,8733. Chưa thể quy phần tín hiệu còn lại cho riêng nghề nghiệp hoặc biến cụ thể.',
'## 2. Chỉ số hỗ trợ',
*[f'### {title}\n\n'+abtable(metric) for title,metric in [('Balanced Accuracy','balanced_accuracy'),('F1','f1'),('Brier Score','brier'),('Log Loss','log_loss'),('SD xác suất dương trong từng lượt','probability_std')]],
'Khi giữ monthly_ir, BA và F1 trung bình cao hơn, Brier và log loss thấp hơn. Chênh lệch Brier và log loss âm có lợi cho nhánh giữ trường. SD xác suất lớn hơn chỉ mô tả độ phân tán. Các ngưỡng quyết định được chọn riêng trên cùng validation nên BA và F1 chỉ dùng chẩn đoán.',
'## 3. Quan hệ với B3.1',
'Trong [B3.1](EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md), khóa có ≥ 20 dòng tham chiếu và ≥ 95% cùng lớp được chọn trên 32.000 dòng đầu train. Chúng phủ 3.365–3.440/16.000 dòng đối chứng nội bộ train, đúng 97,44–97,70% trong nhóm được phủ. Các con số này không đại diện toàn tập và không phải ROC-AUC validation. B3.2 dùng toàn validation của mỗi seed cho so sánh mô hình.',
'Quan sát phù hợp với monthly_ir mang tín hiệu mạnh. Không có bằng chứng mới trong pipeline cho thấy nó được tính trực tiếp từ balance, nhưng thiếu công thức sinh CSV nên chưa thể loại trừ nguồn phụ thuộc chung. Không diễn giải nhân quả, không gán đơn vị hoặc nghĩa nghiệp vụ chưa xác nhận. Không tính CI test, không tái dựng số dư, không đo trực tiếp hiệu quả Gaussian noise trên balance.',
'[12 lượt phụ](runs/extended_attribute_b3_2/ablation_12.csv) · [Hiệu từng cặp](runs/extended_attribute_b3_2/monthly_ir_paired.csv) · [Thông tin pipeline và xác suất](runs/extended_attribute_b3_2/validation_manifest.csv).'])

