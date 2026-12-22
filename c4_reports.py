from c4_common import *
files=[name+'.md' for name in 'C4_CANDIDATE_A_PROTOCOL C4_PIPELINE_V2_ARCHITECTURE C4_CANDIDATE_A_VALIDATION_REPORT C4_PRIVACY_UTILITY_COMPARISON C4_G1_G2_INTERACTION_ANALYSIS C4_SCIENTIFIC_AUDIT_REPORT C5_CONFIRMATION_PLAN'.split()]
titles=['Giao thức đã khóa','Kiến trúc Candidate A','Kết quả validation','Quyền riêng tư và hữu dụng','Tương tác G1 và G2','Kiểm toán khoa học','Kế hoạch xác nhận C5']
def report(i,s):
 nav=' · '.join(f'[{title}]({files[j]})' for j,title in enumerate(titles) if i!=j)
 (L4/files[i]).write_text(f'# C4 · {titles[i]}\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+s.strip()+'\n\n---\n\n'+nav+'\n',encoding='utf8')
def tab(df,fields,labels):
 a=df[fields.split()];hdr=labels.split('|');assert len(a.columns)==len(hdr)
 def line(row):return '| '+' | '.join(f'{x:.6f}'.replace('.',',') if isinstance(x,float) else str(x) for x in row)+' |'
 return '\n'.join([line(hdr),line(['---']*len(hdr))]+[line(r) for r in a.itertuples(index=False,name=None)])
su=get('summary');pu=get('privacy_utility_summary');cs=get('comparison_summary');op=get('operational_error_analysis');osm=get('operational_summary');ins=get('interaction_summary')
ck=js(P4/'locked_protocol.json');cv=rd(A4/'convergence.csv')
report(1,"""
## Quyết định về phát hành

Candidate A chỉ phục vụ phân loại churn hồi cứu không cần nối bản ghi bằng tên hay địa chỉ. Đây là nhánh thử nghiệm độc lập trong pipeline_v2_candidate_a.py. V1 giữ nguyên. Số trường được kiểm bằng giao của hai schema C3 đã bỏ từng nhóm, đối chiếu với danh sách cho phép và bảng phát hành thực tế. [Ma trận từng trường](../data/feature_release_matrix.csv) · [Hình so sánh](../figures/png/06_release.png).

| Bước | Cơ chế của Candidate A | Bằng chứng |
|---|---|---|
| 1. Kiểm tra nguồn | Đối chiếu dấu vân tay CSV và phân hoạch. Chỉ nạp train và validation. | Khóa giao thức, row_index gốc |
| 2. Chính sách PII | Chỉ nhận 17 cột nguồn đã duyệt. Không nhận full_name, address, age, gender, married, occupation. | Bảng cột cho phép, thay từng trường |
| 3. Token hóa | Bỏ qua do không còn trường cá nhân trực tiếp. Không phát hành mapping. | Bộ đếm lời gọi bằng 0 |
| 4. Loại khóa | ID và digest không vào nhánh học. Hai cột nhãn giả hằng dùng cho giao diện hàm V1 bị loại ngay. | Không có ID, digest, nhãn, chỉ số nguồn hay token trong đầu ra |
| 5. Bảo vệ số | Giữ nhiễu nhân Gaussian σ = 0,01 trên balance, monthly_ir, credit_sco và risk_score. | Cùng vị trí trường và dòng trong chuỗi RNG |
| 6. Tạo đặc trưng | Đổi hai ngày thành số ngày từ epoch và tính ba biến dẫn xuất sau bảo vệ. | Kiểm lại từng công thức và giá trị |
| 7. Đánh giá | Cùng bảng cho mô hình địa lý và churn, fit riêng từng nhãn, học tiền xử lý trên train. | 12 pipeline mới và xác suất validation cục bộ |
| 8. Báo cáo | Giữ các điểm theo seed, hiệu ghép cặp và SD mẫu. | Chỉ xuất tổng hợp vào ZIP |

## Kiểm tra giá trị và phụ thuộc

Full C3 có 26 trường đầu vào sau tạo đặc trưng. Bỏ G1 còn 24, bỏ G2 còn 22. Bỏ đồng thời cả hai còn 20. Tập giao đúng vì G1 và G2 không là đầu vào của ba công thức đã biết.

- balance_income_ratio = balance / (monthly_ir + 1).
- customer_value_score = 0,4 × engagement_score + 0,4 × credit_sco + 0,2 × tenure_ye.
- risk_credit_ratio = risk_score / (credit_sco + 1).

[Kiểm tra đầu ra](../audit/leakage_checks.csv) gồm 64.000 × 20 giá trị mỗi seed. Dòng ngoài phạm vi chỉ giữ vị trí trống cho RNG. Trước khi bỏ chỉ số nguồn, đối chiếu theo thứ tự CSV duy nhất. Kết quả khớp chính xác phép chiếu Full C3 cả kiểu và giá trị. Nhánh tham chiếu dùng mã cũ để tái dựng Full, tách biệt với nhánh A không gọi token hóa. Thay riêng từng trường bị loại, hai nhãn và ID, chèn thêm cột giả dùng cho token và digest đều không thay đổi bảng A. Kiểm tra này chỉ bao phủ các đường phụ thuộc có trong mã.

## Xuất xứ chưa xác minh

customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group là cột CSV có sẵn, giữ trạng thái **unknown provenance**. Không có mã sinh để biết chúng có tóm tắt trường đã loại, kết quả sau thời điểm churn hay quan hệ ẩn nào khác. engagement_score còn đi vào customer_value_score. Giữ cả sáu theo giao thức, chưa xác nhận là cần thiết về nghiệp vụ.

## H3 và rủi ro còn lại

Ở B1 và C3, tra cứu giới qua tên hoặc token chung ánh xạ khớp 16.000, 16.000, 15.990 dòng trong 16.000 mỗi seed và đúng toàn bộ phần khớp. Bên nhận Candidate A không có hai trường hay token tương ứng để thực hiện phép tra đó. Trạng thái cho cả hai là **Not applicable — field not released**. Không ghi độ đúng bằng 0. H3 được hỗ trợ ở phạm vi kênh phát hành đã kiểm tra.

Tài chính, hoạt động, điểm rủi ro, tỷ số và phân đoạn vẫn có thể mang thông tin gián tiếp hoặc hỗ trợ liên kết khác. Không thực hiện nhận dạng cá nhân. C4 không đo khả năng suy luận giới, tuổi, số dư, hôn nhân hay nghề sau thay đổi.
""")
report(2,f"""
## Kết luận để xét duyệt

**Đề nghị chuyển Candidate A sang bước chuẩn bị xác nhận có điều kiện.** Chưa thay V1 hoặc triển khai C5. Địa lý giảm AUC trên cả sáu cặp. Xếp hạng churn thay đổi ít về độ lớn trung bình, nhưng số lỗi theo ngưỡng thay đổi đáng kể và khác chiều theo mô hình. C3 đã dùng cùng validation để ưu tiên A. Đây là kết quả khám phá trên dữ liệu tổng hợp.

- **H1** được hỗ trợ trong phạm vi hai mô hình và ba lần chia. Mức giảm AUC địa lý từ 0,042330 đến 0,054312. AUC còn quanh 0,531, chưa thể kết luận an toàn.
- **H2** phù hợp với mức AUC còn giữ được. Churn tăng ở hai điểm seed 42 và giảm ở bốn điểm còn lại. Không có biên tương đương hoặc chi phí được xác nhận nên chưa thể kết luận duy trì được tiện ích vận hành.
- **H3** được xác minh ở cấp bảng phát hành. Không phát tên, địa chỉ, token tương ứng hoặc bảng ánh xạ. Không suy rộng sang các kênh khác.

## Mười hai kết quả mới

Mỗi hàng là 16.000 dòng validation. Δ là Candidate A trừ Full V1 của C3 cùng tác vụ, mô hình và seed. Ngưỡng riêng chọn trên validation. [Đầy đủ chỉ số](../data/candidate_a_metrics_12.csv) · [Địa lý](../figures/png/01_geography.png) · [Churn](../figures/png/02_churn.png).

{tab(get('candidate_a_metrics_12').sort_values(K),'task model seed roc_auc delta_roc_auc ap threshold fp fn','Tác vụ|Mô hình|Seed|AUC|Δ AUC|AP|Ngưỡng|FP|FN')}

## Toàn bộ 48 tổ hợp

Full là đối chứng V1, G1 là bỏ tên và địa chỉ, G2 là bỏ tuổi, giới, mã hôn nhân và nghề, V2 là bỏ cả hai nhóm. [Bản ghi và hiệu](../data/validation_metrics_48.csv) · [Trung bình và SD](../data/summary.csv). Gồm 36 kết quả C3 và 12 lượt mới. Không cộng vào B4 hoặc C3.

{tab(su.sort_values(['task','model','config']),'task model config roc_auc_mean roc_auc_std delta_roc_auc_mean delta_roc_auc_std ap_mean f1_mean','Tác vụ|Mô hình|Điều kiện|AUC|SD|Δ AUC|SD Δ|AP|F1')}

SD tính theo mẫu qua ba seed. SD Δ dùng ba hiệu ghép cặp. Khi xếp hạng địa lý kém đi, recall địa lý vẫn tăng. HGB dự đoán dương trung bình từ 27,46% lên 61,74%, tạo thêm khoảng 3.007 FP mỗi seed. Thay đổi ngưỡng và tỷ lệ dự đoán giải thích vì sao không thể dùng một chỉ số quyết định để thay cho AUC.

## Quyết định về B

Không đủ căn cứ cần Candidate B. Chưa có yêu cầu giữ tuổi theo nhóm hoặc bằng chứng riêng cho thấy phải phục hồi dữ liệu tuổi để đạt mục tiêu churn. Chỉ xem xét lại khi có mục đích cụ thể và ràng buộc hữu dụng được xác lập trước. Không đánh giá B hoặc C trong C4.
""")
report(3,f"""
## Hai chiều đánh giá

Ghép đúng mô hình, seed và điều kiện trên cùng bảng phát hành. AUC địa lý thấp hơn cho thấy giảm phân biệt địa lý đối với mô hình đang xét. AUC churn cao hơn cho thấy xếp hạng hồi cứu tốt hơn. Không gộp thành một điểm. [Dữ liệu từng seed](../data/privacy_utility.csv) · [Đồ thị](../figures/png/03_tradeoff.png) · [Độ ổn định](../figures/png/11_stability.png).

{tab(pu,'model config privacy_mean delta_privacy_mean delta_privacy_std utility_mean delta_utility_mean delta_utility_std','Mô hình|Cấu hình|Địa lý|Δ địa lý|SD Δ|Churn|Δ churn|SD Δ')}

Độ phân tán của Δ churn lớn hơn độ lớn trung bình cho cả hai mô hình. Với HGB, Δ churn từ −0,001182 đến +0,000588. Cả hai phương pháp đều giảm AUC địa lý ở cả ba seed. Không có kiểm định xác nhận từ sáu điểm phụ thuộc này.

## Quyết định churn ở ngưỡng riêng

{tab(op,'model seed total_delta_fp total_delta_fn total_delta_recall total_delta_f1 total_delta_balanced_accuracy delta_ap delta_brier delta_log_loss','Mô hình|Seed|Δ FP|Δ FN|Δ Recall|Δ F1|Δ BA|Δ AP|Δ Brier|Δ Log loss')}

{tab(osm,'model total_delta_fp_mean total_delta_fn_mean total_delta_recall_mean total_delta_f1_mean total_delta_balanced_accuracy_mean delta_ap_mean delta_brier_mean delta_log_loss_mean','Trung bình|Δ FP|Δ FN|Δ Recall|Δ F1|Δ BA|Δ AP|Δ Brier|Δ Log loss')}

AP là Average Precision, PR-AUC dùng quy tắc hình thang. BA là balanced accuracy. Brier và log loss thấp hơn tốt hơn. Cả hai mô hình có AP trung bình giảm và hai hàm mất mát tăng nhẹ. LR bỏ sót thêm trung bình 36,67 ca churn trong khi HGB bỏ sót ít hơn 18,33 ca. Trên từng seed, dấu thay đổi không đồng nhất.

## Phân tích bổ sung giữ ngưỡng V1

So V1 tại ngưỡng V1 với điểm V2 tại ngưỡng V1, sau đó giữ điểm V2 và chuyển sang ngưỡng V2. Hai bước cộng thành hiệu số đếm ở ngưỡng riêng. Đây là phân rã mô tả theo thứ tự đã chọn. Không thay ngưỡng chính. [Bảng ngưỡng](../data/threshold_analysis.csv) · [Số lỗi](../data/operational_error_analysis.csv).

{tab(op,'model seed full_threshold candidate_threshold score_step_fp score_step_fn cutoff_step_fp cutoff_step_fn v2_cutoff_only_changes','Mô hình|Seed|Ngưỡng V1|Ngưỡng V2|FP do điểm|FN do điểm|FP do ngưỡng|FN do ngưỡng|Đổi lớp trên điểm V2')}

Ở cùng ngưỡng Full, LR tăng trung bình 13,33 FP và 10,33 FN. HGB tăng 49 FP và 10,67 FN. Bước đổi ngưỡng riêng LR làm giảm 170,67 FP và tăng 26,33 FN. Với HGB, bước này tăng 89 FP và giảm 29 FN. Các hiệu ứng trung bình có thể che khuất khác biệt từng seed.

Cột cuối đếm trực tiếp trên cùng xác suất V2 khi thay ngưỡng. C3 không lưu xác suất từng dòng cho ba đối chứng chính. Không thể đếm quyết định đổi lớp giữa Full và V2, trường full_to_v2_changed_rows để NA. Xác suất cũ từ bản tái dựng không thay thế được Full C3 vì khác thứ tự cấp token. Không suy số quyết định thay đổi từ các ma trận nhầm lẫn.

Chi phí thay đổi trung bình mỗi 16.000 dòng là ΔCost = C_FP × ΔFP + C_FN × ΔFN. Với LR, biểu thức xấp xỉ −157,33 × C_FP + 36,67 × C_FN. Với HGB là 138 × C_FP − 18,33 × C_FN. Chưa biết hai đơn giá, không xếp hạng vận hành.
""")
report(4,f"""
## Kiểm tra thiết kế 2 × 2

Hai yếu tố là bỏ G1 và bỏ G2. Cùng nhãn, thứ tự dòng, chia tập, bộ xử lý theo kiểu cột và thuật toán trong từng mô hình. Không đổi vị trí nhiễu. Ba schema C3 khớp khóa, giao của G1 và G2 bằng đầu ra Candidate A. Các trường dẫn xuất đã biết không cần nguồn bị loại. Thiết kế đủ bốn ô để tính tương tác mô tả. Tái fit từng điều kiện và chọn ngưỡng riêng khiến tương tác có thể gồm cả phản ứng của mô hình và chính sách quyết định.

## Năm hiệu số trung bình

[60 đối chiếu từng seed](../data/paired_comparisons.csv) · [Tổng hợp](../data/comparison_summary.csv). Tên cột chỉ số trong bảng đối chiếu biểu thị hiệu trái trừ phải.

{tab(cs,'task model left right roc_auc_mean roc_auc_std ap_mean balanced_accuracy_mean','Tác vụ|Mô hình|Trái|Phải|Δ AUC|SD Δ|Δ AP|Δ BA')}

G2 riêng đã giảm AUC địa lý 0,048825 với LR và 0,051091 với HGB. Khi bỏ tiếp G1, AUC địa lý tăng nhẹ 0,000254 và 0,000940 so với G2. AUC churn cũng tăng 0,000222 và 0,000219. Lý do bổ sung G1 trong A là bỏ kênh liên kết trực tiếp không cần cho mục đích phát hành. Không khẳng định thêm G1 cải thiện mọi chỉ số.

## Tương tác

Với từng chỉ số M, tính I = M(V2) − M(G1) − M(G2) + M(Full). Đây cũng là chênh giữa hiệu bỏ G1 khi đã bỏ G2 và hiệu bỏ G1 trên Full. [Từng seed](../data/interaction_effects.csv) · [Toàn bộ chỉ số](../data/interaction_summary.csv) · [Hình](../figures/png/05_interaction.png).

{tab(ins,'task model roc_auc_mean roc_auc_std ap_mean balanced_accuracy_mean f1_mean recall_mean precision_mean','Tác vụ|Mô hình|I AUC|SD|I AP|I BA|I F1|I recall|I precision')}

{tab(ins,'task model brier_mean log_loss_mean fp_mean fn_mean','Tác vụ|Mô hình|I Brier|I log loss|I FP|I FN')}

Với HGB địa lý, tương tác AUC khoảng −0,004663 ở seed 42 nhưng dương ở 43 và 44. Cả bốn chuỗi tương tác AUC đổi dấu theo seed. Không cộng hai hiệu riêng để dự báo V2 và không quy tương tác cho quan hệ nhân quả giữa các trường.
""")
