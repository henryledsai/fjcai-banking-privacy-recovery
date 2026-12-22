# Đánh giá khả năng suy luận thuộc tính trên dữ liệu ngân hàng tổng hợp

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

**Tóm tắt.** Đồ án kiểm tra thông tin mà người nhận dữ liệu vẫn có thể suy ra sau khi xử lý các trường nhạy cảm. Khi bỏ thêm sáu cột, khả năng phân biệt khách hàng có nguồn gốc TP.HCM giảm trong cả 30 cặp đánh giá nội bộ. Mức thay đổi trung bình AUC churn hồi cứu dưới 0,0005 ở cả hai mô hình, nhưng số cảnh báo giả tăng khi dùng ngưỡng riêng. Rủi ro lớn nhất cần xem xét khi phát hành là số dư. Bản phát hành có nhiễu giữ nhóm của 99,7456% lượt quan sát. Ngay cả khi ẩn cả số dư và tỷ số liên quan, HGB vẫn xếp hạng hai nhóm với AUC 0,934991. Mỗi kết quả chỉ có nghĩa trong phạm vi dữ liệu, chính sách và đối thủ đã đo.

## 1. Bối cảnh

Một bảng phục vụ phân tích churn có thể chứa thông tin tài chính, hoạt động, đặc điểm dân số và dấu thời gian. Việc thay tên bằng một mã ổn định vẫn giữ quan hệ giữa các dòng có cùng tên. Việc bỏ tuổi cũng không loại được các liên hệ giữa tuổi, thâm niên và sản phẩm. Do đó cần kiểm tra cả dữ liệu người nhận nhìn thấy và thông tin họ có thể học từ các trường còn lại.

## 2. Vấn đề nghiên cứu

Đầu bài có hai mục tiêu đồng thời. Bên phát hành muốn hạn chế suy luận ngoài mục đích và giữ khả năng phân biệt các bản ghi có churn. AUC địa lý thấp hơn là hướng mong muốn cho mục tiêu thứ nhất. AUC churn cao hơn phù hợp với mục tiêu thứ hai. Tuy vậy, AUC chỉ mô tả thứ hạng. Hai bộ điểm có thể xếp hạng tương tự nhưng tạo số quyết định sai khác nhau ở ngưỡng vận hành.

## 3. Mục tiêu

Tái dựng thí nghiệm được mô tả trong bản thảo, công khai sai khác, mở rộng phép đánh giá sang sáu đích và sáu họ mô hình, sau đó kiểm tra một chính sách giảm dữ liệu theo mục đích. Đích cuối của giai đoạn nghiên cứu là hồ sơ bằng chứng có thể kiểm tra từng kết luận.

## 4. Câu hỏi nghiên cứu

1. Kết quả tái dựng nhất quán với số công bố đến mức nào?
2. Full V1 làm thay đổi khả năng suy luận thế nào theo đích và cách biểu diễn?
3. Khi bỏ sáu trường, hiệu địa lý và churn có ổn định qua phân hoạch không?
4. Thay điểm và thay ngưỡng ảnh hưởng ra sao đến quyết định và chi phí?
5. Người nhận A còn thấy trực tiếp hay suy ra được những thuộc tính nào?

## 5. Phương pháp

Bộ dữ liệu tổng hợp có 80.000 bản ghi, 26 cột nguồn, 80.000 ID khác nhau, không có ô thiếu hay dòng trùng toàn bộ. Có 40.148 dòng mang nhãn TP.HCM và 14.400 dòng exit. Mã sinh dữ liệu chưa được xác minh. Người nhận biết chính sách phát hành, có mẫu cùng nguồn gắn nhãn để học, không nhận bảng ánh xạ token, khóa định danh hay nhãn bị ẩn khi suy luận.

Phân loại nhị phân dùng ROC-AUC để đo thứ hạng. AP tổng hợp precision theo bước recall, còn PR-AUC dùng hình thang. Brier và log loss phản ánh sai số xác suất. Mã hôn nhân 0–3 và mười nghề chuẩn Unicode NFC dùng Macro F1, trong đó các lớp có trọng số bằng nhau. Đa lớp dùng argmax, hòa chọn mã đầu. Đánh giá riêng cạnh tranh với lớp đa số, xác suất hằng theo train và rút ngẫu nhiên theo prior. Không cộng các thước đo thành một điểm bảo mật.

## 6. Kiến trúc Modular Pipeline

| position | module | candidate |
|---|---|---|
| 1 | Kiểm tra dữ liệu và SHA-256 | Giữ trách nhiệm |
| 2 | Chính sách PII theo trường | Chỉ cho phép 17 nguồn |
| 3 | Token hóa nhất quán 128 bit | Không tạo token |
| 4 | Băm định danh theo cột và loại khóa | Loại ID và digest trước learner |
| 5 | Nhiễu nhân Gaussian | Giữ trách nhiệm |
| 6 | Tạo đặc trưng | Giữ trách nhiệm |
| 7 | Đánh giá mô hình | Giữ trách nhiệm |
| 8 | Tổng hợp và báo cáo | Giữ trách nhiệm |

Full V1 của nhánh địa lý và churn bỏ hai nhãn cùng ID, tạo ba dẫn xuất nên vẫn có 26 cột học. Raw cũng loại nhãn và định danh. Token ngẫu nhiên 128 bit của tên và địa chỉ bảo toàn bằng nhau trong phạm vi ánh xạ. ID qua SHA-256 có tiền tố cột rồi bị loại. Nhiễu nhân x(1+ε) với ε Gaussian trung bình 0, σ=0,01 áp dụng cho balance, monthly_ir, credit_sco, risk_score. Tỷ số số dư trên monthly_ir cộng một ở mẫu, điểm giá trị khách hàng và tỷ số rủi ro trên điểm tín dụng được tính sau nhiễu.

Candidate A bỏ full_name, address, age, gender, married và occupation. Hai trường đầu không tạo token. A gồm 17 nguồn và ba dẫn xuất. Nhánh kiểm soát số dư chỉ dùng 18 trường sau khi chặn balance và balance_income_ratio. Đây là điều kiện nghiên cứu riêng. Tên nhóm trong B4 cũng không hàm ý mọi nhiệm vụ nhận cùng 26 cột.

## 7. Thiết kế thực nghiệm

- **Bài báo và tái dựng.** LR và HGB được fit riêng cho địa lý và churn, ba seed 42–44, phân tầng chung theo cặp nhãn. Mỗi seed có 48.000 train, 16.000 validation và 16.000 test. Năm biểu diễn thực cần 60 fit. Bốn alias tạo thêm 48 bản ghi chỉ số. Bootstrap địa lý dùng 200 mẫu ghép theo lớp.
- **B4.** Sáu họ gồm LR, HGB, PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3. Bốn encoder đóng băng, lấy token đầu hoặc trung bình subword nội dung rồi học probe tuyến tính. Mười phương pháp × sáu đích × hai điều kiện × ba seed tạo 360 khóa và 180 cặp. Tách 12 ablation monthly_ir. Tuổi và giới dùng 14 trường, nghề và hôn nhân 13, nhóm số dư 12, địa lý 26. Không dùng các cột nguồn đích trong phép suy luận được kiểm soát.
- **C1–C4.** Đọc lại đối chứng thành phần, kiểm tra liên kết token, bỏ nhóm cột, thử A trên validation. Không dùng lại các giá trị validation này làm quan sát độc lập trong C5.2.
- **C5.1–C5.3.** Loại hợp 38.990 dòng test cũ. Giữ 41.010 dòng từng tham gia phát triển. Ba lần lặp, mỗi lần năm fold phân tầng địa lý × churn. Mỗi fold có 24.606 train, 8.202 validation trong, 8.202 đánh giá ngoài. Dùng seed chia ngoài 5101–5103 và seed bảo vệ 42–44. C5.2 có 120 fit, C5.3 thêm 150 fit và dùng lại 30 đầu ra địa lý A. Không cộng các tập kết quả vào B4.
- **Kiểm soát thống kê.** Tiền xử lý học trên train. LR dùng LBFGS, C=1 và trần 1.000 ở nhánh bảng. HGB 150 vòng, 15 lá, learning rate 0,08, L2=1. Với nhị phân chọn ngưỡng tối đa balanced accuracy trên validation. Trung bình đều năm fold rồi ba lần. Bootstrap 2.000 mẫu theo dòng giữ cùng trọng số qua các lần đánh giá. Khoảng 95% có điều kiện giữ mô hình và ngưỡng cố định.

## 8. Kết quả

### 8.1. Tái dựng

Đối chiếu trực tiếp tám bảng trong DOCX và tính lại các giá trị báo cáo từ chỉ số đã lưu. Trong 122 ô kết quả thuộc bảng IV–VIII, 47 khớp ở độ chính xác in và 75 khác. CI LR seed 42 loại trừ 0 trong bài nhưng chứa 0 khi tái dựng. Chưa xác định đầy đủ thứ tự phân hoạch và dòng ngẫu nhiên gốc. Không có căn cứ nhận là khôi phục đúng mã.

![Đối chiếu bài báo](../figures/08.png)

### 8.2. Kết quả V1

| target | metric | best_raw | best_raw_value | best_full | best_full_value |
|---|---|---|---|---|---|
| Geographic | roc_auc | HistGradientBoosting | 0.586771 | HistGradientBoosting | 0.586649 |
| Gender | roc_auc | ViDeBERTa Mean | 0.501169 | ViDeBERTa Mean | 0.503178 |
| Age Group | roc_auc | HistGradientBoosting | 0.698370 | HistGradientBoosting | 0.697782 |
| Encoded Marital Status | macro_f1 | ViDeBERTa First | 0.202725 | ViDeBERTa First | 0.203176 |
| Occupation | macro_f1 | HistGradientBoosting | 0.380528 | HistGradientBoosting | 0.381093 |
| Balance Group | roc_auc | HistGradientBoosting | 0.895992 | HistGradientBoosting | 0.896071 |

HGB dẫn đầu Full về địa lý, tuổi, nghề và nhóm số dư theo điểm trung bình. ViDeBERTa Mean đứng đầu cho giới nhưng chỉ đạt 0,503178. Với mã hôn nhân, phương pháp đứng đầu vẫn chủ yếu dự đoán lớp đa số. Tại 24 cặp nghề dùng encoder đóng băng, Macro F1 giảm ở mọi cặp. LR và HGB lại tăng nhẹ về trung bình. Do đó phải nêu rõ đối thủ khi mô tả tác dụng biến đổi.

![Mười phương pháp](../figures/01.png)

### 8.3. Lựa chọn A và độ bền

C4 ghi nhận A giảm AUC địa lý 0,048571 với LR và 0,050151 với HGB trên validation. Sau khi khóa thiết kế, C5.2 ghi nhận các hiệu ngoài sau đây. Delta là V2 trừ V1.

| task | model | V1 | V2 | delta | delta_lo | delta_hi |
|---|---|---|---|---|---|---|
| geography | LR | 0.578663 | 0.532417 | -0.046247 | -0.051732 | -0.040781 |
| geography | HGB | 0.575227 | 0.526038 | -0.049189 | -0.053962 | -0.044509 |
| churn | LR | 0.855867 | 0.856103 | 0.000235 | -0.000195 | 0.000666 |
| churn | HGB | 0.852261 | 0.852753 | 0.000492 | -0.000242 | 0.001178 |

Cả 15 fold của từng mô hình đều giảm AUC địa lý. 8 fold LR và 10 fold HGB đồng thời giữ hoặc tăng AUC churn. Các fold còn lại giảm cả hai. CI churn chứa 0, chưa chứng minh tương đương.

![Độ bền](../figures/03.png)

### 8.4. Quyết định và chi phí

Policy A chọn ngưỡng riêng. Policy B áp ngưỡng V1 trên cả hai dãy điểm. Mỗi hàng dưới là số trung bình trên 41.010 bản ghi sau khi cộng năm fold trong từng lần. up là 0 sang 1, down là chiều ngược lại.

| model | policy | changed | up | down | correct_to_wrong | wrong_to_correct | delta_fp | delta_fn |
|---|---|---|---|---|---|---|---|---|
| HGB | A | 2056.00 | 1137.33 | 918.67 | 1091.00 | 965.00 | 172.33 | -46.33 |
| HGB | B | 1698.33 | 906.00 | 792.33 | 880.67 | 817.67 | 88.33 | -25.33 |
| LR | A | 1118.67 | 670.00 | 448.67 | 620.00 | 498.67 | 171.33 | -50.00 |
| LR | B | 825.67 | 412.00 | 413.67 | 398.33 | 427.33 | -15.33 | -13.67 |

Đặt chi phí FP bằng một đơn vị và FN bằng r. Với A, V2 tăng chi phí ở r=1, giảm trung bình từ các kịch bản r=5 trở lên. Điểm hòa vốn trung bình xấp xỉ 3,43 với LR và 3,72 với HGB. Khi giữ ngưỡng V1, LR giảm cả hai loại lỗi trung bình. Mức giảm trung bình và số fold có lợi có thể khác hướng. Đây là kịch bản giả định, chưa xác nhận giá trị tiền tệ.

![Độ nhạy](../figures/05.png)

### 8.5. Sáu rủi ro còn lại

| task | method | metric | mean | lo | hi |
|---|---|---|---|---|---|
| occupation | LR | macro_f1 | 0.384363 | 0.380308 | 0.388447 |
| occupation | HGB | macro_f1 | 0.375266 | 0.371614 | 0.378576 |
| married | LR | macro_f1 | 0.199698 | 0.198899 | 0.200476 |
| married | HGB | macro_f1 | 0.201288 | 0.200391 | 0.202176 |
| balance | LR | roc_auc | 0.930672 | 0.928433 | 0.932936 |
| balance | HGB | roc_auc | 0.934991 | 0.932847 | 0.937116 |
| gender | LR | roc_auc | 0.497545 | 0.493114 | 0.502019 |
| gender | HGB | roc_auc | 0.500662 | 0.496824 | 0.504777 |
| age | LR | roc_auc | 0.646896 | 0.641335 | 0.652241 |
| age | HGB | roc_auc | 0.649554 | 0.644494 | 0.654723 |
| geography | LR | roc_auc | 0.532417 | 0.527067 | 0.537760 |
| geography | HGB | roc_auc | 0.526038 | 0.521506 | 0.530332 |

Giới gần mốc 0,5, trong khi điểm tuổi khoảng 0,65. Macro F1 nghề khoảng 0,38 so với 0,098953 của đối chứng ngẫu nhiên theo prior. Với mã hôn nhân, LR luôn dự đoán mã 1, HGB chọn mã này khoảng 99,724% lượt. Không diễn giải mã thành tình trạng gia đình thực.

Trên bản phát hành 20 cột, sai lệch tương đối tuyệt đối trung bình của số dư là 0,7976%. Cùng trung vị Raw train, nhóm được giữ trong 99,7456% lượt. Trong nhóm khoảng cách gần mốc nhất theo phân vị 1% của train, tỷ lệ đổi trung bình là 24,23%. Trên 18 cột đã chặn nguồn, HGB vẫn đạt AUC 0,934991. Đây là xếp hạng hai nhóm, không phải ước lượng số dư chính xác.

![Tín hiệu số dư](../figures/07.png)

## 9. Thảo luận

A loại khóa có thể liên kết và bốn trường cá nhân. Phân tích bỏ nhóm cho thấy phần lớn mức giảm địa lý gắn với nhóm thứ hai trên validation. Việc bỏ tên vẫn có cơ sở riêng vì cùng token tên có thể liên kết với giới nếu có tham chiếu gắn nhãn. Không phát hiện proxy xác định trong tập kiểm tra A. Các phân vị monthly_ir và customer_segment dự đoán nhóm số dư đúng khoảng 78,39% và 76,49% lượt inner khi dùng bảng tra train. Những liên hệ này chưa xác định chiều sinh dữ liệu.

Không thể lấy 0,934991 trừ 0,896071 của HGB Full B4 để kết luận A làm tăng rủi ro. Một bên dùng 18 trường và outer trên tập con, bên kia 12 trường và test lịch sử, mốc median theo các train khác nhau. Trong sáu thuộc tính chỉ địa lý có cặp V1–V2 tương thích trong C4 và C5.2, đọc riêng từng giai đoạn. Không ghép churn 20 trường với số dư 18 trường thành quan sát Pareto.

## 10. Đóng góp

Đồ án xây dựng sổ dẫn nguồn, mở rộng từ hai learner sang sáu họ, kiểm tra nhiều thuộc tính, phân biệt phơi lộ trực tiếp và suy luận khi ẩn nguồn, đồng thời đánh giá giảm dữ liệu theo cả thứ hạng lẫn quyết định. Việc ghi nhận mô hình lỗi, giao thức phục hồi và kết quả bất lợi làm rõ phạm vi bằng chứng. Đây là đóng góp so với bản thảo của nhóm.

## 11. Giới hạn

Dữ liệu tổng hợp chưa có mã sinh, sáu trường chưa rõ nguồn gốc. Chưa xác định thời điểm exit và thời điểm tính biến nên churn chỉ là hồi cứu. Tập đánh giá nội bộ đã từng tham gia phát triển. Các fold không độc lập. CI không gồm bất định fit lại, không điều chỉnh đồng thời và không có biên nghiệp vụ. Sáu CI ECE và một CI Spearman phụ lệch khỏi điểm gốc, cần thận trọng khi dùng. Chưa có bảo đảm Differential Privacy, chứng minh chống tái định danh hay xác nhận trên ngân hàng thực tế.

## 12. Hướng phát triển

Trước mắt nên ưu tiên phần mềm đọc kết quả đã khóa, kiểm schema, giải thích nguồn và cho phép demo cục bộ mà không tự fit. Luận văn cần giữ tách phần bài báo, tái dựng và mở rộng. Nếu mở nghiên cứu tiếp, cần phê duyệt riêng nguồn độc lập, thời điểm quan sát, chi phí sai số và đối chứng tương thích. Hồ sơ C6 kết thúc ở đề xuất kiến trúc phần mềm.

**Nguồn kiểm tra.** [Đối chiếu bản thảo](C6_PAPER_VS_THESIS_COMPARISON.md) · [Sổ bằng chứng](C6_RESEARCH_EVIDENCE_REGISTRY.md) · [Ma trận lập luận](C6_SCIENTIFIC_CLAIMS_AUDIT.md) · [Phương pháp kiểm tra](C6_REPRODUCIBILITY_REPORT.md).
