from c6_claims import *
def tab(d,cols='',n=6):
 if cols:d=d[cols.split()]
 def fmt(x):
  if pd.isna(x):return '—'
  return f'{x:.{n}f}' if isinstance(x,float) else str(x).replace('|',' / ').replace('\n',' ')
 return '| '+' | '.join(map(str,d.columns))+' |\n|'+'---|'*len(d.columns)+'\n'+'\n'.join('| '+' | '.join(map(fmt,row))+' |' for row in d.itertuples(index=False,name=None))
def write(k,heading,s):
 path=L/((k if k.startswith('PHASE_D') else 'C6_'+k)+'.md')
 path.write_text('# '+heading+'\n\n*'+title+'*  \nC6.1.0 · Tổng hợp nội bộ\n\n'+s.strip()+'\n',encoding='utf8')
auc=table('c52_bootstrap_intervals').query("metric=='auc'")
pm=table('c53_primary').query("method in ['LR','HGB']")
best=table('target_comparison')
direct=table('c53_bootstrap_intervals').query("task=='direct'")
cost=table('c52_cost_summary')
c4=table('c4_privacy_utility_summary')
trans=table('c52_transitions_mean').query("task=='churn'")
stats=table('paper_122').groupby('table').recheck.agg(['sum','size']).reset_index()
write('RESEARCH_EVIDENCE_REGISTRY','Sổ bằng chứng nghiên cứu',f"""
[Chỉ mục từng kết quả](../data/evidence_registry.csv) dùng khóa riêng cho mỗi dòng công bố. file và line trỏ đến CSV trong dự án, tính tiêu đề là dòng 1. origin và origin_line dẫn tiếp về nguồn B4. result_key liên kết alias, 12 điểm địa lý tái dựng trong B4, 36 dòng C4 từ C3 và 30 điểm C5.3 từ C5.2. Đây là chỉ mục chéo, không cộng số dòng thành số thực nghiệm.

{tab(table('phase_inventory'),'phase successful_new_fits configs reuse scope protocol')}

Một lần chạy chương trình có thể tạo nhiều fit. Mỗi fit học tham số trên một tập train cho một nhãn. Một probe là bộ phân loại trên biểu diễn cố định. Hai pooling chia sẻ forward không biến thành hai lượt huấn luyện encoder. Một cấu hình đánh giá có thể dùng lại mô hình, điểm hoặc xác suất. Số fit thành công theo pha không bao gồm lượt lỗi. Với giai đoạn cũ thiếu tệp mô hình, tính theo khóa và nhật ký, không xác nhận tính duy nhất ở cấp byte.

- Reconstruction có năm biểu diễn × hai nhãn × hai learner × ba seed, sinh 60 fit và 108 hàng. [Bốn alias](../data/c1_2_representation_mapping.csv) lặp lại 48 hàng. [122 ô](../data/paper_122.csv) là giá trị tham chiếu.
- B1 dừng vì tên suy ra giới. B1.1 dùng validation sau chặn tên. B2 phải fit lại do không lưu pipeline pilot. B3 có 96 probe. Dòng “Không gộp vào B4” trong kế hoạch B3 cũ phản ánh phạm vi lúc đó. B4 cuối và yêu cầu C6 công nhận ma trận hợp nhất, giữ nguyên nhãn hậu nghiệm của nhánh B3.
- B3.2 cung cấp mô hình cho B3.3. C3 dùng lại sáu điểm validation HGB số dư Full và G3 từ nhánh chính và ablation Full của B3.3. C3 fit mới ba đường cơ sở tuổi do chưa xác minh thứ tự token B2. Không cộng lại kết quả đã dùng.
- B4 có 72 điểm bảng, 288 điểm probe. 134 probe B3.4 thành công ban đầu, 10 lỗi giới hạn vòng được thay bởi 10 kết quả phục hồi theo giao thức riêng. Chín cặp chứa phục hồi. Bảng [180 cặp](../data/paired_main_180.csv) giữ cả nguồn CI và phiên bản hai vế. [12 ablation](../data/ablation_12.csv) tách riêng.
- PhoBERT fine-tuning seed 42, smoke test, pilot và chẩn đoán ViDeBERTa có mục đích kỹ thuật riêng, không thêm vào 360. Các lượt thất bại không bị quy thành điểm 0. Xem [danh mục tài liệu](../audit/documents.csv).
- C5.2 và C5.3 có lần lượt 120 và 150 hash pipeline riêng biệt theo nhật ký. Hai chính sách ngưỡng dùng chung xác suất. Phơi lộ trực tiếp không fit. C6 chỉ đọc và tổng hợp.
""")
write('PAPER_VS_THESIS_COMPARISON','Bản thảo, bản tái dựng và phần mở rộng',f"""
A là phần đã làm trong bài, B là tái dựng, C là đề xuất tương lai trong bài, D là mở rộng đã làm ở đồ án và E là phần còn thiếu.

| Trục | A · Bản thảo | B · Tái dựng | C / D / E · Phạm vi đồ án |
|---|---|---|---|
| Mục tiêu | Đo tín hiệu còn lại sau bảo vệ | Kiểm tra khả năng tái tạo số liệu | D mở rộng sang rủi ro theo mục đích phát hành |
| Câu hỏi | Có còn suy ra TP.HCM, churn thay đổi ra sao | Kết quả nào tái hiện được | D xét sáu đích, pooling, proxy và độ bền |
| Kiến trúc | Tám trách nhiệm trong hình 1 | Tách biến đổi, đánh giá, báo cáo | D thêm chính sách A trong cùng kiến trúc. E ứng dụng hoàn chỉnh |
| Dữ liệu | 80.000 × 26 tổng hợp | Kiểm fingerprint, schema và ID | D thêm tập con 41.010. E nguồn độc lập |
| Bên nhận | Biết chính sách, có mẫu cùng nguồn gắn nhãn | Không thấy khóa và nhãn trong learner | D phân biệt thấy nguồn, ẩn nguồn, tra token |
| Bảo vệ | Token nhất quán, SHA-256, nhiễu nhân | Khóa giả định RNG và thứ tự | D tối thiểu hóa. C độ nhạy nhiễu. E bảo đảm hình thức |
| Đặc trưng | Ngày và ba dẫn xuất | 26 trường sau loại nhãn, ID và bổ sung dẫn xuất | D schema 14/13/12 theo đích, A 20 và kiểm soát 18 |
| Mô hình | LR và HGB | Tái dựng hai learner | C bốn encoder. D đã đo First/Mean với probe |
| Nhiệm vụ | Địa lý và churn hồi cứu | Fit riêng từng nhãn | D thêm giới, tuổi, mã hôn nhân, nghề, nhóm số dư |
| Chỉ số | AUC, AP, PR-AUC, BA, F1 và ma trận | Đối chiếu 122 ô | D thêm Macro F1, hiệu chuẩn, lỗi, chi phí, phơi lộ |
| Giao thức | Ba seed, ngưỡng validation, bootstrap địa lý 200 | Tái dựng 60/20/20, khóa tie-break | D thêm bootstrap 2.000 và outer CV, E xác nhận độc lập |
| Kết quả | Địa lý LR 0,5801→0,5795 và HGB 0,5868→0,5863 | LR 0,580110→0,579846 và HGB 0,586771→0,586649 | D A giảm AUC địa lý ở mọi cặp C5.2 |
| Hữu dụng | LR 0,8550→0,8550, HGB 0,8534→0,8531 | LR 0,855032→0,854829, HGB 0,853359→0,853396 | D hiệu nhỏ nhưng số lỗi thay đổi. E dự báo tương lai |
| Giới hạn | Không rõ bộ sinh, niên đại biến | Thiếu mã, xác suất và thứ tự RNG gốc | D định lượng phần còn lại. E lineage và ngoại kiểm |
| Đóng góp | Kiểm toán có đối chứng | Lưu giả định và sai lệch | D ma trận đa thuộc tính và bản phát hành theo mục đích |

## Đối chiếu trực tiếp

Đọc toàn văn và tám bảng từ DOCX, hash trong [hồ sơ bản thảo](../audit/manuscript.json). Cột sum là số khớp, size là số ô đã kiểm, không tính cột số seed cố định.

{tab(stats)}

**47/122 khớp, 75 khác.** Với LR seed 42, CI địa lý của bài là [−0,00194, −0,00011], tái dựng [−0,001323, 0,000684]. Vì vậy không chuyển nhận định loại trừ 0 sang bản tái dựng. Ngưỡng Raw tương ứng 0,52772 và 0,52775 sau làm tròn. Bảng VII lưu TN/FP/FN/TP theo đúng thứ tự. Không ép tham số để tăng số khớp.

![Đối chiếu](../figures/08.png)

[Chi tiết từng ô](../data/paper_122.csv). Không có căn cứ xác nhận mã gốc đã được phục hồi. Tham khảo về tác tử trong thư mục tài liệu của bài không thay đổi kiến trúc Modular Pipeline.
""")
write('V1_BENCHMARK_SYNTHESIS','V1 · Suy luận theo thuộc tính và biểu diễn',f"""
B4 gồm sáu đích × mười phương pháp × Raw/Full × ba seed. Bảng chọn trung bình cao nhất riêng từng điều kiện để mô tả đối thủ mạnh nhất đã thử. Hai cột có thể chọn phương pháp khác nhau. Để đo thay đổi, dùng đúng cặp cùng phương pháp và seed.

{tab(best,'target metric best_raw best_raw_value best_full best_full_value')}

![Ma trận phương pháp](../figures/01.png)

## Ảnh hưởng của Full

{tab(best,'target largest_reduction largest_reduction_value')}

Đây là cực trị hậu nghiệm của Full trừ Raw. Ví dụ cùng đích số dư, ViDeBERTa First giảm khoảng 0,176237 trong khi HGB Full vẫn đạt 0,896071. Với nghề, 24 cặp encoder đều giảm nhưng hai learner bảng tăng nhẹ về trung bình. Mức giảm của một cách mã hóa không mô tả được mọi đối thủ.

{tab(table('paired_summary_60').groupby('target')[['negative_ci','includes_zero','positive_ci']].sum().reset_index())}

69 khoảng hoàn toàn âm, 111 chứa 0, không khoảng nào hoàn toàn dương. Mỗi CI là percentile ghép theo lớp trong một test, 200 lượt cho ba đích đầu và 2.000 lượt cho ba đích mở rộng. Không kiểm định đồng thời 180 cặp. [Toàn bộ trung bình và độ lệch](../data/summary_120.csv) và [hiệu cùng phương pháp](../data/paired_summary_60.csv) giữ cả các mức tăng.

## Biểu diễn và chi phí

First lấy vị trí 0, Mean lấy trung bình subword nội dung theo mask, bỏ padding và token đặc biệt theo giao thức. Encoder đóng băng, probe tuyến tính học riêng trên train. Full mDeBERTa Mean hơn First khoảng 0,0328 Macro F1 cho nghề nhưng thấp hơn khoảng 0,0051 AUC địa lý. Không có pooling luôn tốt hơn.

![Pooling](../figures/02.png)

{tab(table('b4_cost'),n=2)}

Tổng xấp xỉ 21.597 giây forward cho 48 biểu diễn trong bảng chi phí B4. Đây là thời gian mã hóa đã ghi, không bao gồm toàn bộ fit và kiểm toán. Không cộng thời gian lặp khi dùng chung embedding. RAM và bộ nhớ GPU dự trữ có đơn vị MiB. Không có số vòng thực tế cho 12 cấu hình địa lý LR/HGB. Giao thức V2 của mDeBERTa nâng trần probe lên 5.000 sau lỗi First Raw 42. Ngoại lệ B3.4.1 riêng cho bảy ViDeBERTa và ba XLM-R.

## Khi điểm có thể đánh lừa

- PhoBERT fine-tuning địa lý seed 42 có AUC 0,513769→0,501627, xác suất gần hằng. Bốn lượt chẩn đoán G/H của ViDeBERTa không đạt bài thử ghi nhớ 16 dòng. Không đồng nhất lỗi tối ưu hoặc dự đoán gần hằng với hiệu quả bảo vệ.
- Trong 48 probe mã hôn nhân, 28 lượt thiếu ít nhất một lớp dự đoán. Không nhầm thiếu lớp với cờ collapse toàn phần. Full trung bình mười phương pháp dự đoán mã 1 khoảng 99,84%. BA gần 0,25 dù accuracy khoảng 0,67. Mã là danh nghĩa. [Theo lớp](../data/b4_per_class.csv).
- HGB Full có Brier địa lý 0,241932, giới 0,251146 và số dư 0,130756. Đọc cùng tỷ lệ lớp, log loss và AUC. Brier đo sai số xác suất, chưa chứng minh hiệu chuẩn hoàn hảo. Không có ECE đồng bộ cho mọi nhánh cũ. [Chỉ số phụ](../data/secondary.csv).
""")
write('PIPELINE_V2_SYNTHESIS','Từ chẩn đoán thành phần đến Candidate A',f"""
## Tại sao giảm cột

C1 đặt địa lý và churn trên cùng schema. C2 tách năm biểu diễn và bốn alias. Với HGB, Δ AUC địa lý Full − Raw xấp xỉ −0,000122, bằng mức noise-only theo độ chính xác này. Hash-only không thay đổi đầu vào vì khóa đã bị loại. Không suy ra SHA-256 vô ích trong mọi ngữ cảnh. [Đối chứng thành phần](../data/c1_2_component_summary.csv).

C3 thử bỏ nhóm trên validation. G1 gồm tên và địa chỉ, G2 gồm tuổi, giới, mã hôn nhân, nghề. Với tham chiếu gắn nhãn, token tên cho đúng giới trên các khóa khớp, kể cả khi learner sau nhóm hiếm chỉ còn tín hiệu yếu. G1 xử lý khả năng liên kết. G2 cho thấy giảm tín hiệu địa lý. C3 còn ghi nhận AUC HGB tuổi giảm từ 0,695301 xuống 0,610791 khi bỏ G3 theo schema tuổi. Đây là khảo sát nhiều nhóm. [Tần suất token](../data/c3_token_linkability_summary.csv) và [kết quả C3](../data/c3_summary.csv).

## C4 · Chỉ validation

{tab(c4,'model config privacy_mean utility_mean delta_privacy_mean delta_utility_mean')}

G1 và G2 là nhánh **bỏ** nhóm tương ứng. A bỏ đồng thời cả hai. Hiệu tương tác A − G1 − G2 + Full cho địa lý là −0,000748 LR và −0,001123 HGB. Chọn A và đo C4 dùng chung validation. Không diễn giải thành bằng chứng xác nhận độc lập. C3 thiếu xác suất từng dòng cho đối chứng, nên chưa thể đếm chuyển lớp chính xác ở C4.

## Chính sách theo trường

{tab(table('c4_feature_release_matrix').query("Full!='absent'"),'field Full V2 parents')}

V1 Full có 26 trường sau xử lý. Tên và địa chỉ mang token 128 bit nhất quán. ID băm SHA-256 kèm tiền tố cột, loại cả digest. A không tạo token, chỉ nhận 17 nguồn và ba dẫn xuất. Với balance, monthly_ir, credit_sco và risk_score, nhân x với 1 + ε, ε Gaussian σ=0,01 theo seed và vị trí trường trên 80.000 vị trí. Hai ngày đổi sang ngày từ mốc 1970. Tạo balance/(monthly_ir+1), 0,4 engagement_score + 0,4 credit_sco + 0,2 tenure_ye và risk_score/(credit_sco+1) sau biến đổi.

Nhánh số dư 18 trường chặn nguồn trước tạo biến, bỏ balance_income_ratio và giữ monthly_ir. [Lineage](../data/c53_lineage.csv) phân biệt công thức đã biết và nguồn chưa rõ. Nhánh này chỉ để đo rủi ro.
""")
write('PRIVACY_UTILITY_FINAL_REPORT','Đánh đổi giữa suy luận địa lý và churn hồi cứu',f"""
## Ba phạm vi

{tab(table('c1_2_privacy_utility_summary'),'model delta_auc_privacy_mean delta_auc_utility_mean')}

C1 lấy Full trừ Raw trên test tái dựng. C4 lấy A trừ Full trên validation cũ. C5.1 loại hợp 38.990 dòng test trước thiết kế nội bộ. C5.2 chỉ dùng 41.010 dòng còn lại và nhận được các hiệu dưới đây trên outer. Không gộp mức điểm giữa các giai đoạn.

{tab(auc,'task model V1 V2 delta delta_lo delta_hi')}

![Hiệu ghép cặp](../figures/03.png)

30/30 cặp địa lý giảm. Δ churn dương nhỏ về trung bình và CI chứa 0. Theo ước lượng điểm, 8/15 fold LR và 10/15 HGB giảm địa lý đồng thời không giảm churn. Bảy và năm fold còn lại đánh đổi. Không có margin để kết luận tương đương.

![Pareto](../figures/04.png)

## Ngưỡng và chi phí

A chọn ngưỡng riêng trên inner bằng BA, B áp ngưỡng V1 cho cả hai. threshold_only đổi ngưỡng trên chính xác suất V2. Tổng số đếm trên năm fold lấy trung bình ba lần, đơn vị trên 41.010 dòng. up là 0→1, down là 1→0.

{tab(trans,'model policy changed up down correct_to_wrong wrong_to_correct delta_fp delta_fn',2)}

Có thể cộng hai hiệu có dấu B và threshold_only để thu ΔFP, ΔFN của A. Không cộng số đổi lớp vì một dòng có thể đổi hai lần. Tại A, LR tăng 171,33 FP và giảm 50 FN, HGB tăng 172,33 FP và giảm 46,33 FN. ECE churn LR giảm từ 0,008176 xuống 0,007589, HGB từ 0,010537 xuống 0,009783. Cải thiện nhỏ của điểm xác suất không tự quyết định chi phí.

{tab(cost,'model policy ratio V1_1000 V2_1000 delta_1000 lo hi reduced',3)}

Chi phí FP + r FN trên 1.000 dòng, reduced là số fold V2 ít tốn hơn. Tại A, hòa vốn r khoảng 3,427 với LR và 3,719 với HGB. Tại B, HGB hòa ở 3,487, LR không có nghiệm dương theo trung bình. HGB A ở r=20 giảm trung bình 18,394 dù chỉ có 7/15 fold giảm. Đây là kịch bản giả định. [Bảng đầy đủ](../data/c52_cost_summary.csv).

![Chi phí](../figures/05.png)
""")
