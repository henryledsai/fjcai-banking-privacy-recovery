# Đánh đổi giữa suy luận địa lý và churn hồi cứu

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

## Ba phạm vi

| model | delta_auc_privacy_mean | delta_auc_utility_mean |
|---|---|---|
| LR | -0.000264 | -0.000204 |
| HGB | -0.000122 | 0.000037 |

C1 lấy Full trừ Raw trên test tái dựng. C4 lấy A trừ Full trên validation cũ. C5.1 loại hợp 38.990 dòng test trước thiết kế nội bộ. C5.2 chỉ dùng 41.010 dòng còn lại và nhận được các hiệu dưới đây trên outer. Không gộp mức điểm giữa các giai đoạn.

| task | model | V1 | V2 | delta | delta_lo | delta_hi |
|---|---|---|---|---|---|---|
| geography | LR | 0.578663 | 0.532417 | -0.046247 | -0.051732 | -0.040781 |
| geography | HGB | 0.575227 | 0.526038 | -0.049189 | -0.053962 | -0.044509 |
| churn | LR | 0.855867 | 0.856103 | 0.000235 | -0.000195 | 0.000666 |
| churn | HGB | 0.852261 | 0.852753 | 0.000492 | -0.000242 | 0.001178 |

![Hiệu ghép cặp](../figures/03.png)

30/30 cặp địa lý giảm. Δ churn dương nhỏ về trung bình và CI chứa 0. Theo ước lượng điểm, 8/15 fold LR và 10/15 HGB giảm địa lý đồng thời không giảm churn. Bảy và năm fold còn lại đánh đổi. Không có margin để kết luận tương đương.

![Pareto](../figures/04.png)

## Ngưỡng và chi phí

A chọn ngưỡng riêng trên inner bằng BA, B áp ngưỡng V1 cho cả hai. threshold_only đổi ngưỡng trên chính xác suất V2. Tổng số đếm trên năm fold lấy trung bình ba lần, đơn vị trên 41.010 dòng. up là 0→1, down là 1→0.

| model | policy | changed | up | down | correct_to_wrong | wrong_to_correct | delta_fp | delta_fn |
|---|---|---|---|---|---|---|---|---|
| HGB | A | 2056.00 | 1137.33 | 918.67 | 1091.00 | 965.00 | 172.33 | -46.33 |
| HGB | B | 1698.33 | 906.00 | 792.33 | 880.67 | 817.67 | 88.33 | -25.33 |
| HGB | threshold_only | 1104.33 | 604.67 | 499.67 | 583.67 | 520.67 | 84.00 | -21.00 |
| LR | A | 1118.67 | 670.00 | 448.67 | 620.00 | 498.67 | 171.33 | -50.00 |
| LR | B | 825.67 | 412.00 | 413.67 | 398.33 | 427.33 | -15.33 | -13.67 |
| LR | threshold_only | 791.67 | 507.33 | 284.33 | 471.00 | 320.67 | 186.67 | -36.33 |

Có thể cộng hai hiệu có dấu B và threshold_only để thu ΔFP, ΔFN của A. Không cộng số đổi lớp vì một dòng có thể đổi hai lần. Tại A, LR tăng 171,33 FP và giảm 50 FN, HGB tăng 172,33 FP và giảm 46,33 FN. ECE churn LR giảm từ 0,008176 xuống 0,007589, HGB từ 0,010537 xuống 0,009783. Cải thiện nhỏ của điểm xác suất không tự quyết định chi phí.

| model | policy | ratio | V1_1000 | V2_1000 | delta_1000 | lo | hi | reduced |
|---|---|---|---|---|---|---|---|---|
| HGB | A | 1 | 269.650 | 272.722 | 3.072 | 1.755 | 4.357 | 7 |
| HGB | A | 2 | 298.960 | 300.902 | 1.943 | 0.276 | 3.585 | 7 |
| HGB | A | 5 | 386.889 | 385.443 | -1.447 | -4.528 | 1.634 | 8 |
| HGB | A | 10 | 533.439 | 526.343 | -7.096 | -12.875 | -1.227 | 8 |
| HGB | A | 20 | 826.538 | 808.144 | -18.394 | -29.863 | -6.851 | 7 |
| HGB | B | 1 | 269.650 | 271.186 | 1.536 | 0.309 | 2.739 | 4 |
| HGB | B | 2 | 298.960 | 299.878 | 0.918 | -0.659 | 2.472 | 7 |
| HGB | B | 5 | 386.889 | 385.955 | -0.935 | -4.032 | 2.065 | 9 |
| HGB | B | 10 | 533.439 | 529.416 | -4.023 | -9.885 | 1.514 | 9 |
| HGB | B | 20 | 826.538 | 816.337 | -10.201 | -21.524 | 0.733 | 10 |
| LR | A | 1 | 269.804 | 272.763 | 2.959 | 1.894 | 3.975 | 7 |
| LR | A | 2 | 298.675 | 300.415 | 1.739 | 0.390 | 3.056 | 8 |
| LR | A | 5 | 385.288 | 383.370 | -1.918 | -4.438 | 0.496 | 9 |
| LR | A | 10 | 529.643 | 521.629 | -8.014 | -12.664 | -3.487 | 10 |
| LR | A | 20 | 818.353 | 798.147 | -20.206 | -29.408 | -11.184 | 10 |
| LR | B | 1 | 269.804 | 269.097 | -0.707 | -1.610 | 0.187 | 12 |
| LR | B | 2 | 298.675 | 297.635 | -1.040 | -2.179 | 0.098 | 12 |
| LR | B | 5 | 385.288 | 383.248 | -2.040 | -4.195 | 0.098 | 12 |
| LR | B | 10 | 529.643 | 525.937 | -3.706 | -7.811 | 0.360 | 11 |
| LR | B | 20 | 818.353 | 811.314 | -7.039 | -14.989 | 1.081 | 11 |

Chi phí FP + r FN trên 1.000 dòng, reduced là số fold V2 ít tốn hơn. Tại A, hòa vốn r khoảng 3,427 với LR và 3,719 với HGB. Tại B, HGB hòa ở 3,487, LR không có nghiệm dương theo trung bình. HGB A ở r=20 giảm trung bình 18,394 dù chỉ có 7/15 fold giảm. Đây là kịch bản giả định. [Bảng đầy đủ](../data/c52_cost_summary.csv).

![Chi phí](../figures/05.png)
