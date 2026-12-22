# B3.3 · Đối chứng chính thức monthly_ir

12 pipeline bỏ trường được chấm riêng và ghép với 12 lượt nhóm số dư trong [báo cáo chính](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md). Giữ cùng mô hình, seed, điều kiện, thứ tự 16.000 dòng test và nhãn theo trung vị Raw train. Cả hai bỏ balance và balance_income_ratio. Bỏ thêm monthly_ir làm số trường giảm từ 12 còn 11. Các trường chung và vị trí nhiễu trùng nhau. Mỗi pipeline giữ ngưỡng validation của mình.

## Giá trị dự đoán khi giữ trường

Hiệu có − bỏ. Điểm AUC và hiệu ghi trung bình ± SD mẫu qua ba seed.

| Mô hình | Điều kiện | Có | Bỏ | ΔAUC |
| --- | --- | --- | --- | --- |
| HGB | full | 0,896071 ± 0,001665 | 0,866831 ± 0,001478 | 0,029240 ± 0,001570 |
| HGB | raw | 0,895992 ± 0,001477 | 0,866922 ± 0,001291 | 0,029070 ± 0,001239 |
| LR | full | 0,893318 ± 0,001476 | 0,867954 ± 0,001791 | 0,025365 ± 0,001250 |
| LR | raw | 0,893344 ± 0,001474 | 0,867970 ± 0,001709 | 0,025374 ± 0,001241 |

| model | condition | seed | delta | lower | upper | delta_brier | delta_log_loss | delta_balanced_accuracy | delta_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LR | raw | 42 | 0,023949 | 0,021395 | 0,026463 | -0,014295 | -0,034120 | 0,029657 | 0,033085 |
| LR | full | 42 | 0,023923 | 0,021366 | 0,026436 | -0,014280 | -0,034087 | 0,026939 | 0,023989 |
| HGB | raw | 42 | 0,027688 | 0,024688 | 0,030639 | -0,016378 | -0,044312 | 0,032082 | 0,034195 |
| HGB | full | 42 | 0,027485 | 0,024425 | 0,030383 | -0,016265 | -0,044138 | 0,028820 | 0,030767 |
| LR | raw | 43 | 0,025958 | 0,023537 | 0,028309 | -0,015497 | -0,039405 | 0,030162 | 0,037431 |
| LR | full | 43 | 0,026031 | 0,023601 | 0,028370 | -0,015509 | -0,039549 | 0,030282 | 0,036435 |
| HGB | raw | 43 | 0,029441 | 0,026414 | 0,032313 | -0,017279 | -0,047530 | 0,027758 | 0,029740 |
| HGB | full | 43 | 0,029725 | 0,026687 | 0,032608 | -0,017471 | -0,047969 | 0,030183 | 0,030380 |
| LR | raw | 44 | 0,026215 | 0,023732 | 0,028716 | -0,015624 | -0,038378 | 0,028578 | 0,033045 |
| LR | full | 44 | 0,026141 | 0,023659 | 0,028659 | -0,015571 | -0,038187 | 0,028069 | 0,032674 |
| HGB | raw | 44 | 0,030081 | 0,027088 | 0,033080 | -0,017817 | -0,048147 | 0,029092 | 0,032735 |
| HGB | full | 44 | 0,030510 | 0,027634 | 0,033513 | -0,018115 | -0,048836 | 0,028378 | 0,036226 |

| Mô hình | Điều kiện | ΔBrier | ΔLog loss | ΔBA | ΔF1 |
| --- | --- | --- | --- | --- | --- |
| HGB | full | -0,017284 ± 0,000939 | -0,046981 ± 0,002500 | 0,029127 ± 0,000941 | 0,032458 ± 0,003269 |
| HGB | raw | -0,017158 ± 0,000727 | -0,046663 ± 0,002059 | 0,029644 ± 0,002215 | 0,032223 ± 0,002271 |
| LR | full | -0,015120 ± 0,000728 | -0,037274 ± 0,002843 | 0,028430 ± 0,001701 | 0,031033 ± 0,006383 |
| LR | raw | -0,015139 ± 0,000734 | -0,037301 ± 0,002803 | 0,029466 ± 0,000809 | 0,034520 ± 0,002521 |

Cả 12 hiệu AUC dương, khoảng 0,023923–0,030510. Cả 12 CI riêng nằm trên 0. Giữ trường đi cùng Brier và log loss trung bình thấp hơn, BA và F1 cao hơn. Đây là giá trị dự đoán tăng thêm trong thiết kế này. Hai nhánh có mô hình đã fit riêng và BA, F1 còn phụ thuộc ngưỡng riêng. Không suy diễn quan hệ nhân quả hay công thức sinh dữ liệu.

## Rủi ro còn lại và đối chiếu pilot

| Đích | Mô hình | Điều kiện | Validation | Test ± SD | Test − validation |
| --- | --- | --- | --- | --- | --- |
| balance | HGB | full | 0,872329 | 0,866831 ± 0,001478 | -0,005498 |
| balance | HGB | raw | 0,872358 | 0,866922 ± 0,001291 | -0,005437 |
| balance | LR | full | 0,873294 | 0,867954 ± 0,001791 | -0,005340 |
| balance | LR | raw | 0,873264 | 0,867970 ± 0,001709 | -0,005294 |

| model | condition | accuracy | balanced_accuracy | precision | recall | f1 | ap | pr_auc | brier | log_loss | predicted_positive_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | full | 0,778771 | 0,778914 | 0,805593 | 0,736556 | 0,769436 | 0,878576 | 0,878567 | 0,148040 | 0,449902 | 0,458354 |
| HGB | raw | 0,779333 | 0,779443 | 0,797931 | 0,749693 | 0,773023 | 0,878802 | 0,878793 | 0,147976 | 0,449784 | 0,470958 |
| LR | full | 0,780375 | 0,780433 | 0,798402 | 0,751595 | 0,774280 | 0,879141 | 0,879127 | 0,147440 | 0,448577 | 0,471875 |
| LR | raw | 0,779708 | 0,779743 | 0,803187 | 0,742404 | 0,771554 | 0,879177 | 0,879163 | 0,147435 | 0,448559 | 0,463375 |

Khi bỏ trường, AUC vẫn khoảng 0,867–0,868 so với prior 0,5. Điểm test thấp hơn pilot khoảng 0,0053–0,0055. Không thể quy toàn bộ tín hiệu còn lại cho nghề hoặc một trường cụ thể. Tỷ lệ đúng tra cứu 97,44–97,70% ở B3.1 chỉ trên khoảng 21% mẫu đối chứng nội bộ train có khóa đủ thuần. Không dùng nó làm tỷ lệ dự đoán test.

## Full − Raw khi bỏ trường

| Đích | Mô hình | Raw ± SD | Full ± SD | Full − Raw ± SD |
| --- | --- | --- | --- | --- |
| balance | HGB | 0,866922 ± 0,001291 | 0,866831 ± 0,001478 | -0,000091 ± 0,000220 |
| balance | LR | 0,867970 ± 0,001709 | 0,867954 ± 0,001791 | -0,000016 ± 0,000085 |

| model | seed | delta | lower | upper | delta_brier | delta_log_loss | delta_balanced_accuracy | delta_f1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LR | 42 | 0,000024 | -0,000057 | 0,000109 | -0,000012 | -0,000010 | 0,001875 | 0,006335 |
| HGB | 42 | 0,000144 | -0,000294 | 0,000573 | -0,000057 | -0,000048 | -0,000817 | -0,005589 |
| LR | 43 | -0,000114 | -0,000204 | -0,000022 | 0,000057 | 0,000131 | -0,000117 | 0,001484 |
| HGB | 43 | -0,000292 | -0,000749 | 0,000166 | 0,000187 | 0,000401 | -0,001380 | -0,002291 |
| LR | 44 | 0,000041 | -0,000040 | 0,000124 | -0,000030 | -0,000066 | 0,000310 | 0,000360 |
| HGB | 44 | -0,000125 | -0,000584 | 0,000317 | 0,000062 | 0,000003 | 0,000610 | -0,002883 |

Năm trong sáu CI chứa 0. Khoảng LR seed 43 nằm dưới 0, với hiệu nhỏ khoảng −0,000114. Mức thay đổi trung bình do chuyển Raw sang Full nhỏ hơn nhiều so với hiệu có − bỏ. Không chứng minh tương đương hoặc an toàn. Không đánh giá tác động trực tiếp của nhiễu trên số dư đã loại.

![monthly_ir](runs/extended_attribute_b3_3_official/figures/monthly_ir.png)

Theo [giao thức](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md), dùng 2.000 lượt ghép cặp phân tầng theo nhãn thật, percentile 95% có điều kiện trên mô hình đã fit, không hiệu chỉnh đa so sánh. Các seed có dòng test chung. Diễn giải mô tả. [12 lượt riêng](runs/extended_attribute_b3_3_official/ablation_12.csv) · [12 cặp có − bỏ](runs/extended_attribute_b3_3_official/paired_monthly_ir_12.csv) · [6 cặp Full − Raw](runs/extended_attribute_b3_3_official/paired_ablation_raw_full_6.csv) · [Tổng hợp hiệu](runs/extended_attribute_b3_3_official/paired_summary.csv).
