# Rủi ro còn lại và điều kiện so sánh

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

## A khi nguồn đích bị ẩn

| task | method | metric | mean | std | lo | hi |
|---|---|---|---|---|---|---|
| occupation | LR | macro_f1 | 0.384363 | 0.003368 | 0.380308 | 0.388447 |
| occupation | HGB | macro_f1 | 0.375266 | 0.002826 | 0.371614 | 0.378576 |
| married | LR | macro_f1 | 0.199698 | 0.000940 | 0.198899 | 0.200476 |
| married | HGB | macro_f1 | 0.201288 | 0.001505 | 0.200391 | 0.202176 |
| balance | LR | roc_auc | 0.930672 | 0.001596 | 0.928433 | 0.932936 |
| balance | HGB | roc_auc | 0.934991 | 0.001567 | 0.932847 | 0.937116 |
| gender | LR | roc_auc | 0.497545 | 0.006796 | 0.493114 | 0.502019 |
| gender | HGB | roc_auc | 0.500662 | 0.007248 | 0.496824 | 0.504777 |
| age | LR | roc_auc | 0.646896 | 0.003807 | 0.641335 | 0.652241 |
| age | HGB | roc_auc | 0.649554 | 0.003159 | 0.644494 | 0.654723 |
| geography | LR | roc_auc | 0.532417 | 0.005871 | 0.527067 | 0.537760 |
| geography | HGB | roc_auc | 0.526038 | 0.006722 | 0.521506 | 0.530332 |

![Suy luận](../figures/06.png)

Cột lo và hi là CI biên 95% có điều kiện. Bốn nhiệm vụ nhị phân dùng AUC. Macro F1 đo hai nhiệm vụ đa lớp. Với giới, cả hai khoảng chứa 0,5. Với tuổi, 0,646896 và 0,649554 cho thấy tín hiệu dù tuổi không được phát hành. Nghề có Macro F1 khoảng 0,38 so với random theo prior 0,098953. Với mã hôn nhân, LR dự đoán mã 1 trên mọi dòng, HGB khoảng 99,724%. Đối chứng random đạt 0,249753, cao hơn cả hai. Không lấy accuracy gần 66,5% làm bằng chứng phân biệt tốt. Bảng [chỉ số phụ](../data/residual_secondary.csv) và [theo lớp](../data/c53_class_summary.csv) cho phép xem phân phối và recall.

## Số dư trực tiếp trên 20 trường

| metric | mean | lo | hi |
|---|---|---|---|
| mae | 489859.50292637 | 482204.88163494 | 497650.27095015 |
| low_high | 0.00117045 | 0.00096667 | 0.00138927 |
| high_low | 0.00137365 | 0.00113980 | 0.00160944 |
| retained | 0.99745591 | 0.99711942 | 0.99779685 |
| rmse | 1092757.64373741 | 1063336.29356206 | 1120944.50471176 |
| mean_relative | 0.00797555 | 0.00794349 | 0.00800662 |
| pearson | 0.99992488 | 0.99992266 | 0.99992747 |

Tỷ lệ giữ nhóm 99,7456% khác với sai lệch tương đối tuyệt đối trung bình 0,7976%. Không có số dư 0 trong phần đánh giá này. Lấy cùng trung vị Raw train làm mốc cho hai vế. Thấp→cao chiếm 0,1170% và cao→thấp 0,1374% toàn mẫu. Tổng cộng 313 lần đổi trong 123.030 lượt có lặp. Nhóm 1% gần mốc nhất theo phân vị train có tỷ lệ đổi trung bình 24,23%. Không xác định đơn vị tiền tệ. Spearman mô tả khoảng 0,999956, CI phụ có cờ cảnh báo.

![Phơi lộ trực tiếp](../figures/07.png)

## Đường tín hiệu

| fields | coverage | matched_accuracy | pure_matched | pure_correct |
|---|---|---|---|---|
| cluster_group | 1.00000 | 0.67992 | 0 | 0 |
| customer_segment | 1.00000 | 0.76494 | 0 | 0 |
| customer_segment+digital_behavior+risk_segment+cluster_group | 0.99993 | 0.80205 | 77 | 69 |
| digital_behavior | 1.00000 | 0.53848 | 0 | 0 |
| engagement_score | 1.00000 | 0.63893 | 79 | 60 |
| loyalty_level | 1.00000 | 0.54101 | 0 | 0 |
| monthly_ir | 0.00000 | — | 0 | 0 |
| monthly_ir_decile | 1.00000 | 0.78393 | 0 | 0 |
| risk_segment | 1.00000 | 0.55780 | 0 | 0 |

- **Phơi lộ trực tiếp** xảy ra khi bên nhận thấy chính giá trị hoặc bản nhiễu. **Suy luận có kiểm soát** dùng các cột còn lại sau chặn nguồn, như balance và tỷ số bị chặn trong nhánh 18 cột. AUC 0,934991 đo thứ hạng hai nhóm, không định lượng khả năng khôi phục số dư liên tục.
- **Rò trực tiếp** là đưa nhãn hay hậu duệ bị cấm vào learner. Phép thay nguồn và kiểm cột C5.3 không phát hiện đường này trong mã đã biết. **Proxy xác định** là khóa ánh xạ nhất quán sang nhãn như token tên trên phần khớp ở C3. C5.3 không phát hiện proxy xác định trong 2.400 kiểm tra giới hạn.
- **Liên hệ thống kê** thể hiện khi phân vị monthly_ir và phân đoạn dự đoán nhóm tốt hơn mốc ngẫu nhiên. Giá trị monthly_ir sau nhiễu không khớp nguyên giá trị giữa train và inner, nên độ đúng tra cứu đó không xác định. Trong B3.3, bỏ monthly_ir làm AUC HGB Full từ 0,896071 còn 0,866831. Chỉ quy mức chênh đó cho phép ablation cùng thiết kế. Không chuyển mức ảnh hưởng sang A.
- **Chưa xác minh nguồn gốc** áp dụng cho customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group. Chưa có mã sinh để xác định chiều phụ thuộc.

## Ma trận khả năng so sánh

[Chi tiết theo mô hình và đích](../data/comparability.csv) · [Hash từng fold](../data/fold_fingerprints.csv) · [Schema B4](../data/schemas.csv).

| Đích | B4 Full | C5.3 | Đối chiếu có thể dùng |
|---|---|---|---|
| TP.HCM | 26 | 20 | Ghép địa lý ngay trong C4 hoặc C5.2 riêng. B4 với C5.3 chỉ mô tả |
| Giới nữ | 14 | 20 | Chỉ mô tả. V1 Full 26 phát giới và token tên |
| Tuổi ≥ 50 | 14 | 20 | Chỉ mô tả. V1 Full 26 phát tuổi |
| Mã hôn nhân | 13 | 20 | Chỉ mô tả. V1 Full 26 phát mã |
| Nghề NFC | 13 | 20 | Chỉ mô tả. V1 Full 26 phát nghề |
| Nhóm số dư | 12 | 18 | Chỉ mô tả hai phép ẩn nguồn. V1 Full và A thực tế đều phát số dư nhiễu |

B4 HGB 0,896071 dựa trên 48.000 dòng train và 16.000 test từng seed, median Raw train tương ứng 30.984.223, 30.902.758 và 30.760.456,5. C5.3 HGB 0,934991 dùng 24.606 train và 8.202 ngoài mỗi fold trên phần còn lại sau loại hợp test. Khác cả tập người quan sát, đặc trưng, ngưỡng định nghĩa nhãn và bootstrap. Số liệu không ước lượng hiệu V2 − V1. Trong đối chiếu trực tiếp đòi hỏi cùng đơn vị, mục tiêu, vai trò mẫu, learner, ngưỡng và cơ chế bất định, chỉ thay chính sách được xét. Churn 20 trường không phải đối ứng cho balance 18 trường.
