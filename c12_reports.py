from c12_data import *
titles=['Quyền riêng tư và hữu dụng hồi cứu','Đóng góp của các thành phần bảo vệ','Bối cảnh rủi ro suy luận còn lại','Giới hạn khoa học','Đề xuất chẩn đoán và cải tiến']
files=[v+'.md' for v in 'C1_PRIVACY_UTILITY_REPORT C2_PROTECTION_COMPONENT_ANALYSIS C2_RESIDUAL_PRIVACY_RISK_CONTEXT C2_SCIENTIFIC_LIMITATIONS C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL'.split()]
def report(i,s):
 nav=' · '.join(f'[{v}]({files[j]})' for j,v in enumerate(titles) if i!=j)
 (L/files[i]).write_text(f'# {titles[i]}\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+s.strip()+'\n\n---\n\n'+nav+'\n',encoding='utf8')
def fmt(x,n):
 if isinstance(x,float):
  if x==0:return '0'
  return (f'{x:.{n}f}' if abs(x)>=.5*10**(-n) else f'{x:.2e}').replace('.',',')
 return str(x)
def table(a,header=None,n=6):
 def line(row):return '| '+' | '.join(fmt(v,n) for v in row)+' |'
 return '\n'.join([line(header or a.columns),line(['---']*len(a.columns))]+[line(r) for r in a.itertuples(index=False,name=None)])
def data(k):return rd(D/(k+'.csv'))
p=data('privacy_utility_6').sort_values(['model','seed'],ascending=[False,True]);sm=data('metric_summary')
def summary(k):
 a=sm[['task','model']+[s+'_'+k+'_'+t for s in ['raw','full','delta'] for t in ['mean','std']]]
 return table(a,['Tác vụ','Mô hình','Raw','SD Raw','Full','SD Full','Δ','SD Δ'],7)
ch=data('threshold_analysis').merge(data('error_analysis')[key+['delta_fp','delta_fn']],on=key,validate='1:1').merge(data('decision_changes'),on=key,validate='1:1').sort_values(key)
report(0,f"""
## Kết luận cho đồ án

Full duy trì mức xếp hạng churn hồi cứu gần Raw trên dữ liệu tổng hợp. AUC trung bình thay đổi −0,000204 với LR và +0,000037 với HGB. AUC địa lý giảm trung bình 0,000264 và 0,000122 tương ứng, nhưng tăng ở ba trong sáu điểm. HGB seed 42 là trường hợp duy nhất vừa giảm AUC địa lý vừa tăng AUC churn. Chưa có cơ sở kết luận hai điều kiện tương đương hay có lợi ích bảo vệ ổn định.

## Kiểm tra trước khi ghép

[Bằng chứng kiểm toán](../audit/audit.json) và [chỉ mục](../audit/evidence_index.csv) nối kết dữ liệu với mã và tệp đã lưu. Đối chiếu trực tiếp bản thảo, giao thức tái dựng V2, main.py, protocol.py, evaluation.py, audit.py và report.py. Kết quả ở đây thuộc bản tái dựng, dùng độ chính xác CSV gốc.

- SHA-256 dữ liệu 80.000 × 26 là `{checks['dataset_sha256']}`. SHA-256 split_indices.csv là `{checks['split_sha256']}`. Run không dùng split lưu từ bên ngoài. Đã tạo lại chỉ số phân tầng đồng thời địa lý và churn, khớp đúng thứ tự cả ba tập ở cả ba seed.
- Mỗi seed có 48.000/16.000/16.000 dòng train/validation/test rời nhau. ID nguồn duy nhất, không thiếu. Với cùng dấu vân tay CSV, row_index ánh xạ một-một tới ID. Cả 960.000 dòng mỗi tệp xác suất validation và test khớp thứ tự và nhãn tác vụ tương ứng. Không đưa ID vào mô hình.
- main.run tạo biểu diễn trước vòng lặp tác vụ. Cả hai bỏ origin_province, exit và mọi khóa nhận dạng, kể cả digest. Hai nhiệm vụ dùng cùng 26 trường sau tạo đặc trưng ở Raw và Full. Địa lý dự đoán TP.HCM, churn phân loại exit hồi cứu. Mỗi mô hình fit riêng theo nhãn. LR và HGB đều điền trung vị rồi chuẩn hóa số, điền mode cho biến phân loại, sau đó LR dùng one-hot còn HGB dùng ordinal. Quy tắc train-only như nhau giữa hai tác vụ trong từng mô hình. Không có bản lưu ma trận sau tiền xử lý để so bit, bằng chứng là mã, split và dữ liệu phát hành chung.
- Xác minh lại ngưỡng từ validation cho 60 fit, tính lại toàn bộ chỉ số lịch sử từ xác suất test và đối chiếu 36 hàng summary. Dung sai số thực tuyệt đối 10⁻¹². Đã đối chiếu 12 dòng địa lý với B4 experiments_360, 12 dòng churn với churn_input và 6 CI với paired_main_180. Chỉ ghép 24 dòng này. Không suy ra churn cho Transformer hay năm schema khác.

## Sáu điểm ghép

Δ là Full trừ Raw. Δ địa lý âm cho thấy đối thủ xếp hạng kém đi. Δ churn âm cho thấy giảm hữu dụng về xếp hạng. [Dữ liệu](../data/privacy_utility_6.csv) · [Đồ thị](../figures/png/01_tradeoff.png).

{table(p.iloc[:,:8],['Mô hình','Seed','Địa lý Raw','Địa lý Full','Δ địa lý','Churn Raw','Churn Full','Δ churn'],9)}

- LR 42 và 43 giảm cả hai AUC. LR 44 tăng địa lý 0,000001375 và giảm churn 0,000052322, gần gốc tọa độ nhất theo quan sát cả hai trục.
- HGB 42 giảm địa lý và tăng churn. HGB 43 tăng địa lý và giảm churn. HGB 44 tăng cả hai. Bốn trên sáu điểm giảm churn. Đây là phân loại theo dấu, không áp dụng biên nghiệp vụ hay chọn seed.
- Cả sáu CI địa lý 95% lịch sử chứa 0. Không có CI churn tương ứng. Không suy ra khoảng chung cho hai trục.

## ROC-AUC theo mô hình

{summary('roc_auc')}

SD mẫu qua ba seed, mẫu số 2. SD Δ tính trên ba hiệu ghép cặp. HGB có SD Δ địa lý khoảng 0,002175, lớn hơn nhiều độ lớn trung bình. Không lấy hiệu của các giá trị đã làm tròn.

## Average Precision và chất lượng xác suất

{summary('ap')}

AP tích lũy precision theo bước tăng recall. PR-AUC dùng hình thang. Churn HGB có ΔAUC dương nhỏ nhưng ΔAP −0,000512 và ΔPR-AUC −0,000545. Brier tăng 0,000015 còn log loss giảm 0,000063. Với LR churn, Brier tăng 0,000058 và log loss tăng 0,000148. Hai hàm mất mát càng thấp càng tốt. Không đủ căn cứ kết luận chất lượng xác suất tăng đồng đều.

## Ảnh hưởng của quyết định theo ngưỡng

Mỗi fit chọn ngưỡng trên validation từ điểm cắt ROC và 0,5 theo balanced accuracy cao nhất, xét hòa theo dung sai của giao thức, ưu tiên gần 0,5 rồi ngưỡng nhỏ hơn. Không tìm ngưỡng trên test. [Ngưỡng](../data/threshold_analysis.csv), [lỗi](../data/error_analysis.csv) và [đổi quyết định](../data/decision_changes.csv) đo thay đổi đồng thời của điểm dự đoán và ngưỡng. Không cô lập nhân quả riêng ngưỡng.

{table(ch[key+['raw_threshold','full_threshold','delta_recall','delta_f1','delta_fp','delta_fn','decision_changes']],['Tác vụ','Mô hình','Seed','Ngưỡng Raw','Ngưỡng Full','Δ Recall','Δ F1','Δ FP','Δ FN','Đổi lớp'],6)}

Ở địa lý LR 43, ngưỡng hạ từ 0,540538 xuống 0,513207, có 2.064 quyết định thay đổi. FP tăng 1.003 và FN giảm 1.055. F1 tăng 0,080000 dù AUC giảm. Ở churn HGB 43, ngưỡng tăng lên 0,180343, FP giảm 365 và FN tăng 71. Chỉ số xếp hạng không phụ thuộc một điểm cắt.

HGB churn trung bình giảm 249,67 FP nhưng tăng 42,33 FN trên 16.000 dòng mỗi seed. Recall giảm 0,014699 còn F1 tăng 0,007400. LR churn tăng 33,67 FP và giảm 5,33 FN. Khi chưa có chi phí từng loại lỗi, không thể quyết định cấu hình nào có lợi hơn cho vận hành.

[Bảng địa lý](../data/geographic_comparison.csv) · [Bảng churn](../data/churn_comparison.csv) · [Toàn bộ trung bình và SD](../data/metric_summary.csv). Hai bảng đầu giữ số dòng nguồn của metrics.csv tính cả tiêu đề, điểm tuyệt đối và hiệu của tất cả chỉ số.
""")
cs=data('component_summary')
def contrasts():
 a=cs.pivot(index='contrast',columns=['task','model'],values='delta_roc_auc_mean').loc[:,list(itertools.product(tasks,models))]
 a.columns=['Địa lý LR','Địa lý HGB','Churn LR','Churn HGB'];a.insert(0,'Trái trừ phải',names)
 return table(a,n=9)
report(1,f"""
## Từ chín điều kiện đến năm biểu diễn

Trong Modular Pipeline tám mô-đun, phép so sánh này xét đầu vào learner sau chính sách loại trường, token hóa, băm và nhiễu. Các bước kiểm tra dữ liệu, tạo đặc trưng, đánh giá và báo cáo giữ cùng quy tắc. [Sơ đồ](../figures/png/13_equivalence.png) · [Schema](../data/representation_mapping.csv) · [Dấu vân tay biểu diễn](../audit/representation_checks.csv).

| Điều kiện | Biến đổi thêm so với Raw | Fit dùng để đánh giá | Số trường |
|---|---|---|---|
| Raw | Loại nhãn và khóa theo quy tắc chung | Raw | 26 |
| Identifier Deletion | Bỏ full_name và address | Identifier Deletion | 24 |
| Token-only | Thay hai trường bằng token nhất quán | Token-only | 26 |
| Hash-only | Băm khóa rồi loại digest | Raw | 26 |
| Noise-only | Nhiễu nhân bốn trường số | Noise-only | 26 |
| Full | Token, băm rồi loại digest, nhiễu | Full | 26 |
| No-token | Băm rồi loại digest, nhiễu | Noise-only | 26 |
| No-hash | Token và nhiễu | Full | 26 |
| No-noise | Token và băm rồi loại digest | Token-only | 26 |

Đã dựng lại trong bộ nhớ chín bảng cho từng seed bằng release_features. Bốn alias khớp chính xác với bảng chuẩn cả giá trị, kiểu và thứ tự. Mỗi seed có năm dấu vân tay khác nhau. main.py lưu xác suất một lần theo fit_condition rồi dùng lại qua cache. Vì vậy không có tệp xác suất alias độc lập. So khớp chỉ số và ngưỡng của từng alias với xác suất chuẩn. 5 × 2 tác vụ × 2 mô hình × 3 seed = 60 fit. 9 × 2 × 2 × 3 = [108 bản ghi](../data/conditions_108.csv).

## Tám đối chứng

Trung bình Δ ROC-AUC qua ba seed, bên trái trừ bên phải. Delete viết tắt Identifier Deletion. Token, Noise và Hash đứng riêng là các điều kiện only. [96 hiệu từng seed](../data/component_contrasts.csv) · [SD và chỉ số phụ](../data/component_summary.csv) · [Điểm tuyệt đối](../data/condition_summary.csv).

{contrasts()}

1. Delete trừ Raw đo việc bỏ đồng thời tên và địa chỉ. Định danh ID đã bị loại ở Raw. Không tách được đóng góp riêng tên hay địa chỉ.
2. Token trừ Raw đo thay thế hai trường khi chưa nhiễu. Mã hóa ngẫu nhiên 128 bit theo cột giữ quan hệ bằng nhau. Kiểm tra mã nhóm theo thứ tự xuất hiện khớp tất cả seed. Bên có tham chiếu gán nhãn cùng ánh xạ vẫn có thể liên kết khóa trùng, chưa chứng minh được nhận diện duy nhất.
3. Noise trừ Raw đo cả nhóm bốn trường và ảnh hưởng lan sang ba biến dẫn xuất. Với balance, monthly_ir, credit_sco, risk_score, x mới bằng x nhân (1 + ε), ε Gaussian trung bình 0, σ = 0,01. Đây là độ lệch chuẩn tương đối, không phải chặn thay đổi ở 1%. Sau nhiễu mới tạo balance_income_ratio, customer_value_score và risk_credit_ratio.
4. Full trừ Raw đo thay đổi chung của gói bảo vệ quan sát được ở learner.
5. Full trừ Noise đo phần token hóa khi có nhiễu do digest đã loại.
6. Full trừ Token đo phần nhiễu khi có token, với cùng lý do.
7. Hash trừ Raw và 8. Full trừ No-hash kiểm tra tương đương đầu vào. Cả hai bằng 0 theo thiết kế. Băm SHA-256 có tiền tố cột là xử lý khóa trước khi loại. Không đo được lợi ích độc lập của hàm băm đối với suy luận, liên kết hay an toàn dữ liệu phát hành.

## Thành phần tạo thay đổi lớn nhất

Xét độ lớn của trung bình ΔAUC trong ba thao tác riêng so với Raw. Ở địa lý HGB, bỏ tên và địa chỉ lớn nhất (−0,001421832), giảm ở cả ba seed nhưng vẫn còn AUC trung bình 0,585349. Ở địa lý LR, nhiễu lớn nhất (−0,000263931), sát mức tăng do bỏ hai trường (+0,000255754). Ở churn, bỏ hai trường lớn nhất cho cả LR (+0,000292387) và HGB (+0,000436388). Đây là nhánh riêng, Full vẫn giữ token của hai trường.

Trong Full, thay đổi xếp hạng gần với Noise-only. [Xác suất lưu](../audit/token_probability_checks.csv) cho thấy cả 12 đối chiếu HGB thêm token đều trùng 16.000/16.000 giá trị mỗi đối chiếu. LR có chênh lệch, lớn nhất về xác suất tuyệt đối khoảng 0,0029103 ở churn 43 khi chưa có nhiễu. Không coi các fit có điểm giống nhau là cùng một fit. Phân nhóm tần suất, thứ tự mã hóa và tối ưu số có thể góp phần, chưa xác nhận cơ chế.

## Tương tác token và nhiễu

Thiết kế 2 × 2 hợp lệ ở đầu vào learner. Token của Full khớp Token-only, các trường ngoài token của Full khớp Noise-only, và băm không đi vào mô hình. Tính (Full − Noise-only) − (Token-only − Raw) trong từng tác vụ, mô hình và seed. [Từng seed](../data/interaction.csv) · [Tổng hợp](../data/interaction_summary.csv).

{table(data('interaction_summary')[['task','model','roc_auc_mean','roc_auc_std']],['Tác vụ','Mô hình','Tương tác AUC','SD mẫu'],10)}

HGB bằng 0 ở cả hai nhiệm vụ. LR churn bị ảnh hưởng nhiều bởi seed 43 với hiệu khoảng 0,000010798. Tương tác mô tả có thể phản ánh cả cách học và sai số số học. Với chỉ số theo ngưỡng còn có thay đổi điểm cắt. Không diễn giải nhân quả.
""")
