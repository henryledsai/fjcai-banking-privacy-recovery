# B3.2 · Pilot đánh giá suy luận ba thuộc tính bổ sung

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**Kết quả validation, chưa chấm test.** Hoàn tất 36 tổ hợp chính và 12 đối chứng khám phá. Nghề nghiệp và nhóm số dư có tín hiệu dự đoán rõ khi so với đối chứng. Với mã hôn nhân, dự đoán argmax gần như chỉ chọn lớp phổ biến nhất. Giữ cả ba mục tiêu để tránh chọn theo điểm. Chưa bổ sung kết quả chính thức.

## 1. Mục tiêu, nguồn và thiết kế

[Giao thức B3.2](EXTENDED_ATTRIBUTE_B3_2_PROTOCOL.md) được [khóa](runs/extended_attribute_b3_2/locked_protocol.json) trước fit. Kiến trúc Modular Pipeline tám mô-đun giữ nguyên. Bên nhận quan sát hai thuộc tính ứng viên còn lại và các trường hợp lệ theo từng đích. Ba đầu vào khác nhau nên không xếp hạng mức nhạy cảm giữa các đích bằng điểm số tuyệt đối.

Dữ liệu ngân hàng tổng hợp 80.000 × 26. Kế thừa phân hoạch thiết kế cho địa lý và churn. Với seed 42/43/44, chỉ xử lý 48.000 train và 16.000 validation theo đúng chỉ số, không lấy nhãn test. [Phân phối](runs/extended_attribute_b3_2/class_distribution.csv) đủ các lớp. Thống kê theo seed ở đây luôn dùng trung bình và SD mẫu, không gộp dòng lặp. Chỉ số phụ trong các bảng là trung bình ba seed. Hiệu tính trên điểm chưa làm tròn.

[Đầu vào](runs/extended_attribute_b3_2/feature_sets.csv) kế thừa B3.1. Bỏ tên, token tên, tuổi, giới tính, khóa, nhãn cũ và trường ngoài danh sách. Ẩn riêng đích trước tạo đặc trưng. Raw giữ địa chỉ, Full token hóa địa chỉ từ train và thêm nhiễu nhân σ=0,01 theo đúng vị trí số ngẫu nhiên. Không dùng dữ liệu test để cấp token. Với các nguồn số bắt buộc đã loại, dùng giá trị đệm độc lập và loại hoàn toàn cột đệm, tỷ số khỏi ma trận. Không thấy bằng chứng mới về phụ thuộc công thức trực tiếp của monthly_ir vào balance trong mã dự án.

![Chỉ số chính](runs/extended_attribute_b3_2/figures/primary.png)

## 2. Encoded Marital Status · Macro F1

| Mô hình | Raw | Full | Full − Raw |
|---|---|---|---|
| LR | 0,200303 ± 0,000322 | 0,200303 ± 0,000322 | 0,000000 ± 0,000000 |
| HGB | 0,201051 ± 0,000549 | 0,200839 ± 0,000423 | -0,000212 ± 0,000175 |

| Mô hình | Điều kiện | accuracy | balanced_accuracy | macro_precision | macro_recall | weighted_f1 | auc_ovr_macro | log_loss |
|---|---|---|---|---|---|---|---|---|
| HGB | Full | 0,667937 | 0,250054 | 0,222767 | 0,250054 | 0,535813 | 0,521394 | 0,943681 |
| HGB | Raw | 0,668083 | 0,250178 | 0,243454 | 0,250178 | 0,536009 | 0,520900 | 0,943611 |
| LR | Full | 0,668354 | 0,250000 | 0,167089 | 0,250000 | 0,535495 | 0,530927 | 0,936837 |
| LR | Raw | 0,668354 | 0,250000 | 0,167089 | 0,250000 | 0,535495 | 0,531045 | 0,936818 |

Class 1 chiếm khoảng 66,6% train và 66,84% validation. LR chọn Class 1 trên mọi dòng ở cả hai điều kiện. HGB chọn trung bình 15.982,8/16.000 dòng vào Class 1 qua sáu lượt và không dự đoán Class 2 hoặc Class 3 ở bất kỳ lượt nào. Class 0 cũng có recall trung bình chỉ khoảng 0,14% với HGB. Các lớp bị bỏ qua vẫn có mặt trong Macro F1. Accuracy khoảng 66,8% đi cùng BA xấp xỉ 0,25 và Macro F1 khoảng 0,20, thấp hơn đối chứng rút lớp theo prior (~0,249). Weighted F1 cao hơn vì lớp đông có trọng số lớn.

OvR macro trên 0,5 một chút cho thấy thứ hạng xác suất và argmax có thể kể hai câu chuyện khác nhau. Không đủ căn cứ tuyên bố phân loại tốt bốn lớp. Không gán nghĩa nghiệp vụ hoặc thứ tự xã hội cho bất kỳ mã nào. Không thay class_weight hay ngưỡng theo kết quả.

![Phân phối dự đoán](runs/extended_attribute_b3_2/figures/married_distribution.png)

[F1 theo từng mã](runs/extended_attribute_b3_2/figures/married_per_class.png)

## 3. Occupation · Macro F1

| Mô hình | Raw | Full | Full − Raw |
|---|---|---|---|
| LR | 0,376853 ± 0,006058 | 0,377721 ± 0,005908 | 0,000868 ± 0,000300 |
| HGB | 0,378909 ± 0,002625 | 0,380686 ± 0,003696 | 0,001777 ± 0,001090 |

| Mô hình | Điều kiện | accuracy | balanced_accuracy | macro_precision | macro_recall | weighted_f1 | auc_ovr_macro | log_loss |
|---|---|---|---|---|---|---|---|---|
| HGB | Full | 0,402187 | 0,401128 | 0,396345 | 0,401128 | 0,382006 | 0,872269 | 1,324323 |
| HGB | Raw | 0,401042 | 0,399956 | 0,393734 | 0,399956 | 0,380237 | 0,872640 | 1,322391 |
| LR | Full | 0,391271 | 0,389697 | 0,378286 | 0,389697 | 0,379118 | 0,868148 | 1,367737 |
| LR | Raw | 0,390354 | 0,388778 | 0,377326 | 0,388778 | 0,378248 | 0,868311 | 1,366869 |

Đủ 10 lớp theo thứ tự Unicode đã khóa. Mỗi lớp validation có ít nhất 1.530 dòng. Macro F1 trung bình 0,377–0,381 vượt đối chứng ngẫu nhiên khoảng 0,101. OvR macro cao vì đánh giá thứ hạng một lớp so với phần còn lại, trong khi dự đoán đúng một nghề đòi hỏi thắng cả chín lớp cạnh tranh. Không diễn giải AUC OvR như tỷ lệ dự đoán đúng.

Trung bình F1 trên 12 lượt nghề dao động từ khoảng 0,139 với Hưu trí đến 0,639 với Chủ Doanh nghiệp nhỏ. Chênh lệch Raw/Full nhỏ và dương ở trung bình cả hai mô hình. Không suy ra biến đổi bảo vệ luôn làm giảm khả năng suy luận.

![F1 từng nghề](runs/extended_attribute_b3_2/figures/occupation_per_class.png)

## 4. Balance Group · ROC-AUC

| Mô hình | Raw | Full | Full − Raw |
|---|---|---|---|
| LR | 0,897184 ± 0,002012 | 0,897137 ± 0,001991 | -0,000047 ± 0,000038 |
| HGB | 0,900274 ± 0,001619 | 0,900128 ± 0,001925 | -0,000146 ± 0,000347 |

| Mô hình | Điều kiện | accuracy | balanced_accuracy | precision | recall | f1 | ap | pr_auc | brier | log_loss |
|---|---|---|---|---|---|---|---|---|---|---|
| HGB | Full | 0,813125 | 0,813091 | 0,833915 | 0,782090 | 0,807119 | 0,906081 | 0,906074 | 0,128327 | 0,395901 |
| HGB | Raw | 0,814229 | 0,814235 | 0,826584 | 0,795381 | 0,810665 | 0,906209 | 0,906203 | 0,128208 | 0,395629 |
| LR | Full | 0,812312 | 0,812247 | 0,824638 | 0,793894 | 0,808750 | 0,904084 | 0,904077 | 0,130113 | 0,405409 |
| LR | Raw | 0,812771 | 0,812728 | 0,823884 | 0,795833 | 0,809528 | 0,904139 | 0,904132 | 0,130080 | 0,405336 |

Trung vị Raw train cho seed 42/43/44 lần lượt là 30.984.223, 30.902.758 và 30.760.456,5 theo giá trị CSV. Không gán đơn vị tiền tệ. Mỗi train có đúng 24.000 dòng mỗi lớp. Cùng nhãn dùng cho Raw, Full và ablation. Các seed có thể gán nhãn khác nhau cho dòng gần trung vị.

Khả năng xếp hạng vẫn cao trên Full dù không quan sát số dư. Brier khoảng 0,128–0,130 so với 0,25 của prior cố định. Các chỉ số tại ngưỡng xác suất là chẩn đoán vì cùng validation được dùng để tối đa BA và báo điểm. Đây là suy luận nhóm tương đối từ các thuộc tính khác. Không khôi phục số dư hoặc kiểm định trực tiếp nhiễu trên balance. Xem [đối chứng monthly_ir](MONTHLY_IR_ABLATION_PILOT_REPORT.md).

## 5. Đối chứng

| Đích | Đối chứng | Chỉ số chính | Accuracy | BA | Log loss prior |
|---|---|---|---|---|---|
| balance | majority | 0,500000 | 0,500000 | 0,500000 | — |
| balance | random_train_prior | 0,501451 | 0,501458 | 0,501451 | — |
| balance | train_prior | 0,500000 | 0,500000 | 0,500000 | 0,693147 |
| married | majority | 0,200303 | 0,668354 | 0,250000 | — |
| married | random_train_prior | 0,248890 | 0,495458 | 0,248891 | — |
| married | train_prior | 0,200303 | 0,668354 | 0,250000 | 0,939356 |
| occupation | majority | 0,018391 | 0,101271 | 0,100000 | — |
| occupation | random_train_prior | 0,100608 | 0,100604 | 0,100637 | — |
| occupation | train_prior | 0,018391 | 0,101271 | 0,100000 | 2,302788 |

Đối chứng dùng chung theo đích và seed. Hai lớp số dư hòa nhau trên train. Quy tắc đa số chọn Class 0, còn xác suất hằng 0,5 đi kèm quy tắc ≥ 0,5 chọn Class 1. Vì vậy F1 khác nhau dù AUC đều 0,5. Với đa lớp, prior và đa số có cùng nhãn argmax nhưng xác suất khác nhau. Đối chứng ngẫu nhiên rút một nhãn theo prior với seed cố định, không phải kỳ vọng trên nhiều lượt. [Chi tiết](runs/extended_attribute_b3_2/baseline_comparison.csv).

## 6. Kiểm toán và khả năng tái lập

Toàn bộ 48 pipeline hội tụ, không tăng số vòng. LR dùng 36–40 vòng cho mã hôn nhân, 161–172 cho nghề và 22–33 cho hai nhánh số dư. HGB chạy đủ 150 vòng mỗi lượt. Sai lệch tổng hàng xác suất tối đa dưới 10⁻¹⁵. Các tập validation có 4, 10 và 2 cột xác suất, mỗi tệp 16.000 hàng. Đối chiếu lại 768.000 hàng, 3.456.000 xác suất lớp, 24 ngưỡng nhị phân và toàn bộ ma trận nhầm lẫn. Sai lệch lớn nhất giữa tính lại và hồ sơ lưu bằng 0.

Đã xác minh 24 kiểm tra đầu vào gồm 4 thiết kế × 3 seed × 2 điều kiện. Không thấy thay đổi đầu vào hoặc chuỗi giá trị khi đổi độc lập nguồn nhãn. Chỉ kiểm tra văn bản trước tokenizer. Các ID huấn luyện và validation tách biệt trong từng seed. Tham số tiền xử lý chỉ học từ train. Dấu tệp chỉ số và khoảng của 180 kết quả cũ khớp hồ sơ B3.1. Không huấn luyện lại các giai đoạn cũ.

[36 kết quả](runs/extended_attribute_b3_2/metrics_36.csv) · [Tổng hợp](runs/extended_attribute_b3_2/summary.csv) · [Từng lớp](runs/extended_attribute_b3_2/per_class_metrics.csv) · [Ma trận](runs/extended_attribute_b3_2/confusion_matrices/) · [Ngưỡng](runs/extended_attribute_b3_2/balance_thresholds.csv) · [Kiểm toán](runs/extended_attribute_b3_2/audit.json). Các ô trống trong bảng chung là chỉ số không áp dụng. Các số đếm dạng chuỗi trong bản ghi JSON trung gian được chuyển về số khi đối chiếu.

## 7. Giới hạn và đề xuất

GO về kỹ thuật cho cả ba mục tiêu đúng như định nghĩa đã duyệt, kể cả kết quả yếu ở mã hôn nhân. Chỉ suy luận mã, không suy diễn nghĩa xã hội. Độ chính xác cục bộ của proxy không phải tỷ lệ thành công toàn dân số. Thiếu mã sinh dữ liệu, liên hệ giữa nguồn tài chính và nghề, mốc theo seed và việc đã xem validation đều hạn chế kết luận. Không kết luận an toàn, tương đương hoặc nhân quả từ pilot. Xem [kế hoạch thống kê](EXTENDED_ATTRIBUTE_STATISTICAL_PLAN.md) và [đề xuất B3.3](EXTENDED_ATTRIBUTE_B3_3_PROPOSAL.md). Dừng tại B3.2.
