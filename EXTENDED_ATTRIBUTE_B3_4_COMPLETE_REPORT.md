# B3.4 hoàn chỉnh · Ba thuộc tính, bốn encoder, hai pooling

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**144/144 probe đạt kiểm toán.** 134 lượt gốc cộng 10 lượt [phục hồi V2](EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md). Toàn dự án có 216 + 144 = **360/360** tổ hợp chính, 180 cặp chính và 12 ablation riêng. Không tính pilot hay lần fit lỗi. [Báo cáo gốc](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md) vẫn ghi nhận đúng trạng thái trước phục hồi.

[Phiên bản từng lượt](runs/extended_attribute_b3_4_complete/protocol_versions.csv) ghi nguồn, trần gốc, trần thực tế, số vòng, hash mô hình, tham chiếu dự đoán và hồ sơ thất bại. Chỉ thay giới hạn vòng lặp đã duyệt. Không trích xuất lại embedding. Các bảng ghi trung bình ± SD mẫu ba seed 42, 43, 44 và hiệu từng cặp Full − Raw. Cột CI âm đếm số cặp Transformer có cận trên dưới 0. Không so trực tiếp thước đo giữa các đích.

![Số vòng phục hồi](runs/extended_attribute_b3_4_complete/figures/recovery_iterations.png)

## Mã hôn nhân · Macro F1

| Họ | Pooling | Raw | Full | Full − Raw | CI âm |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,201283 ± 0,000088 | 0,201021 ± 0,000303 | -0,000262 ± 0,000338 | 0 |
| mdeberta | mean | 0,201288 ± 0,000646 | 0,201143 ± 0,000531 | -0,000145 ± 0,000139 | 0 |
| phobert | first | 0,201398 ± 0,000468 | 0,201220 ± 0,000436 | -0,000178 ± 0,000122 | 0 |
| phobert | mean | 0,201172 ± 0,000482 | 0,201058 ± 0,000267 | -0,000114 ± 0,000257 | 0 |
| videberta | first | 0,202725 ± 0,000483 | 0,203176 ± 0,000332 | 0,000451 ± 0,000775 | 0 |
| videberta | mean | 0,202439 ± 0,000331 | 0,203101 ± 0,000471 | 0,000663 ± 0,000453 | 0 |
| xlmr | first | 0,201232 ± 0,000432 | 0,201224 ± 0,000257 | -0,000007 ± 0,000249 | 0 |
| xlmr | mean | 0,200989 ± 0,000601 | 0,200982 ± 0,000290 | -0,000007 ± 0,000311 | 0 |
| HGB | B3.3 | 0,201590 ± 0,000095 | 0,201422 ± 0,000292 | -0,000168 ± 0,000234 | — |
| LR | B3.3 | 0,200755 ± 0,000337 | 0,200755 ± 0,000337 | 0,000000 ± 0,000000 | — |

Đối chứng theo train gồm đa số 0,200755, prior 0,200755 và rút theo prior 0,248960. Có 0 lượt chỉ chọn một lớp và 28 lượt không chọn đủ lớp.

B3.4 ban đầu có 19 cặp hợp lệ, trong đó 0 CI âm. Sau hợp nhất có 24 cặp, với 0 CI âm, 0 CI dương và 24 CI chứa 0. OvR macro phụ có 0 khoảng âm và 0 khoảng dương trong 24 cặp.

Sáu lượt phục hồi bổ sung năm cặp, tất cả đều có CI chứa 0. ViDeBERTa First và Mean có hiệu trung bình dương nhỏ. Các probe vẫn tập trung trung bình 99,824% dự đoán vào mã 1 so với 99,855% trước phục hồi. Recall trung bình của mã 0, 2, 3 lần lượt khoảng 0,146%, 0,034%, 0,018%. OvR AUC trung bình mã 0 khoảng 0,519 dù argmax hiếm khi chọn mã 0. Macro F1 gần LR và HGB, thấp hơn đối chứng ngẫu nhiên. Không suy ra an toàn từ phân loại yếu hoặc gán nghĩa nghiệp vụ cho mã.

![So sánh 3 seed](runs/extended_attribute_b3_4_complete/figures/married_vs_table.png)

![Khoảng 95%](runs/extended_attribute_b3_4_complete/figures/married_ci.png)

## Nghề nghiệp · Macro F1

| Họ | Pooling | Raw | Full | Full − Raw | CI âm |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,310564 ± 0,001646 | 0,241505 ± 0,000325 | -0,069059 ± 0,001351 | 3 |
| mdeberta | mean | 0,335431 ± 0,002262 | 0,274321 ± 0,001241 | -0,061110 ± 0,001528 | 3 |
| phobert | first | 0,309089 ± 0,003698 | 0,245517 ± 0,000840 | -0,063571 ± 0,003034 | 3 |
| phobert | mean | 0,331217 ± 0,003166 | 0,256311 ± 0,001632 | -0,074906 ± 0,001613 | 3 |
| videberta | first | 0,115549 ± 0,001307 | 0,099750 ± 0,000666 | -0,015799 ± 0,001315 | 3 |
| videberta | mean | 0,111740 ± 0,002550 | 0,098597 ± 0,000989 | -0,013143 ± 0,003100 | 3 |
| xlmr | first | 0,337960 ± 0,002977 | 0,249156 ± 0,001082 | -0,088805 ± 0,003762 | 3 |
| xlmr | mean | 0,341342 ± 0,002572 | 0,259832 ± 0,001556 | -0,081511 ± 0,001921 | 3 |
| HGB | B3.3 | 0,380528 ± 0,001308 | 0,381093 ± 0,002339 | 0,000565 ± 0,001752 | — |
| LR | B3.3 | 0,376300 ± 0,002534 | 0,376764 ± 0,001718 | 0,000464 ± 0,000928 | — |

Đối chứng theo train gồm đa số 0,018704, prior 0,018704 và rút theo prior 0,099219. Có 0 lượt chỉ chọn một lớp và 0 lượt không chọn đủ lớp.

B3.4 ban đầu có 20 cặp hợp lệ, trong đó 20 CI âm. Sau hợp nhất có 24 cặp, với 24 CI âm, 0 CI dương và 0 CI chứa 0. OvR macro phụ có 24 khoảng âm và 0 khoảng dương trong 24 cặp.

Bốn cặp mới đều có CI âm, giữ nguyên xu hướng của 20 cặp ban đầu. XLM-R First nay đủ ba seed, giảm trung bình 0,088805, lớn nhất về trị tuyệt đối trong tám cấu hình. Mức giảm của ViDeBERTa Mean là 0,013143. Trên Full, ViDeBERTa gần đối chứng ngẫu nhiên, trong khi mDeBERTa Mean còn đạt 0,274321. LR và HGB vẫn đạt 0,376764 và 0,381093, với hiệu dương nhỏ. Tín hiệu nghề còn có thể bị khai thác và khác nhau theo biểu diễn. Không dùng độ giảm của một họ làm bằng chứng bảo vệ chung.

![So sánh 3 seed](runs/extended_attribute_b3_4_complete/figures/occupation_vs_table.png)

![Khoảng 95%](runs/extended_attribute_b3_4_complete/figures/occupation_ci.png)

## Nhóm số dư · ROC-AUC

| Họ | Pooling | Raw | Full | Full − Raw | CI âm |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,876427 ± 0,000352 | 0,864327 ± 0,002158 | -0,012099 ± 0,002118 | 3 |
| mdeberta | mean | 0,884210 ± 0,001864 | 0,869927 ± 0,001428 | -0,014283 ± 0,002133 | 3 |
| phobert | first | 0,869632 ± 0,000542 | 0,869237 ± 0,000549 | -0,000395 ± 0,000200 | 0 |
| phobert | mean | 0,878365 ± 0,001381 | 0,867727 ± 0,001409 | -0,010638 ± 0,000653 | 3 |
| videberta | first | 0,726120 ± 0,005402 | 0,549883 ± 0,003101 | -0,176237 ± 0,002336 | 3 |
| videberta | mean | 0,707564 ± 0,001621 | 0,546594 ± 0,007828 | -0,160970 ± 0,007091 | 3 |
| xlmr | first | 0,884019 ± 0,000705 | 0,864540 ± 0,001378 | -0,019478 ± 0,001077 | 3 |
| xlmr | mean | 0,886695 ± 0,001633 | 0,865559 ± 0,000987 | -0,021136 ± 0,001524 | 3 |
| HGB | B3.3 | 0,895992 ± 0,001477 | 0,896071 ± 0,001665 | 0,000079 ± 0,000197 | — |
| LR | B3.3 | 0,893344 ± 0,001474 | 0,893318 ± 0,001476 | -0,000026 ± 0,000021 | — |

Đối chứng theo train gồm đa số 0,500000, prior 0,500000 và rút theo prior 0,500461. Có 0 lượt chỉ chọn một lớp và 0 lượt không chọn đủ lớp.

B3.4 ban đầu có 24 cặp hợp lệ, trong đó 21 CI âm. Sau hợp nhất có 24 cặp, với 21 CI âm, 0 CI dương và 3 CI chứa 0. 

Không phục hồi hay chấm lại probe nhóm số dư. Giữ 24 hiệu âm, ba CI chứa 0 thuộc PhoBERT First. Ngoài ViDeBERTa, AUC Full vẫn khoảng 0,864–0,870. LR và HGB cao hơn, lần lượt 0,893318 và 0,896071. Đây là thứ hạng nhóm theo trung vị train. Không diễn giải thành tỷ lệ khôi phục số dư, không đánh giá trực tiếp nhiễu trên trường đã loại. Đối chứng monthly_ir thuộc báo cáo riêng.

![So sánh 3 seed](runs/extended_attribute_b3_4_complete/figures/balance_vs_table.png)

![Khoảng 95%](runs/extended_attribute_b3_4_complete/figures/balance_ci.png)

## Kiểm toán và giới hạn

Có 2.304.000 dòng validation và 2.304.000 dòng test từ các tệp gốc và V2. Khớp 144 khóa duy nhất, 72 cặp chính, 48 cặp OvR phụ. Giữ đúng các giá trị cũ trong 63 cặp chính và 39 cặp phụ, bổ sung chín cặp cho mỗi nhóm. Đối chiếu xác suất lưu và phân vị từ các chuỗi bootstrap. Ba cặp seed có 3.205, 3.202, 3.218 dòng test chung. Không coi ba seed độc lập hoặc gộp dòng.

CI 95% có điều kiện trên mô hình đã fit. Đây là phân tích thăm dò, chưa hiệu chỉnh đa so sánh. CI chứa 0 không xác nhận tương đương. Các CI của hiệu Raw–Full không phải kiểm định giữa các mô hình. Đọc kết quả cùng khác biệt tokenizer và ngoại lệ hội tụ, gồm mDeBERTa V2 từ trước, cùng cảnh báo regex ViDeBERTa đã ghi ở B3.4. Dữ liệu tổng hợp và việc đã xem kết quả các tổ hợp khác giới hạn suy rộng. Không chứng minh bảo đảm riêng tư hoặc nhân quả.

[Điểm](runs/extended_attribute_b3_4_complete/metrics_144.csv) · [Tổng hợp](runs/extended_attribute_b3_4_complete/summary.csv) · [Cặp chính](runs/extended_attribute_b3_4_complete/paired_main_72.csv) · [Cặp phụ](runs/extended_attribute_b3_4_complete/paired_secondary_48.csv) · [Từng lớp](runs/extended_attribute_b3_4_complete/per_class_metrics.csv) · [Hình](runs/extended_attribute_b3_4_complete/figures/) · [Kiểm toán](runs/extended_attribute_b3_4_complete/audit.json) · [Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md).
