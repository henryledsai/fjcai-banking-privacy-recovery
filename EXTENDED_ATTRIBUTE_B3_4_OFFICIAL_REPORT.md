# B3.4 · Suy luận ba thuộc tính bằng encoder đóng băng

**134/144 probe đạt kiểm toán, 350/360 tổ hợp chính.** Giữ riêng 12 đối chứng monthly_ir. [Giao thức](EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md) · [Kiểm chứng](EXTENDED_ATTRIBUTE_B3_4_TECHNICAL_VALIDATION.md) · [Kiểm toán](EXTENDED_ATTRIBUTE_B3_4_AUDIT_REPORT.md).

## Độ phủ

Có 10 lượt chưa được công nhận. Các lượt không hội tụ được giữ riêng, không chấm test, không đổi giới hạn vòng lặp hoặc dùng điểm thay thế. [Bằng chứng](runs/extended_attribute_b3_4/failed_probes.csv) · [Độ phủ](runs/extended_attribute_b3_4/coverage.csv) · [Cặp hợp lệ](runs/extended_attribute_b3_4/pair_coverage.csv). Tên metrics_144 và paired_main_72 chỉ quy mô dự kiến. Các ô ghi n là mô tả trên số seed thực có. Chỉ tính hiệu khi cả hai điều kiện cùng seed hợp lệ. Không so trung bình hai vế khác seed để suy ra hiệu. Hình biểu diễn trung bình trên lượt có sẵn, ô trống là thiếu dữ liệu.

| Họ | Pooling | Đích | Seed | Điều kiện | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| videberta | first | married | 43 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | first | married | 44 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | mean | married | 42 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | mean | married | 42 | full | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | mean | married | 43 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | mean | married | 44 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| videberta | mean | occupation | 42 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| xlmr | first | occupation | 42 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| xlmr | first | occupation | 43 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |
| xlmr | first | occupation | 44 | raw | lbfgs failed to converge after 1000 iteration(s) (status=1): |

Từng bảng dùng trung bình ± SD mẫu ba seed và hiệu Full − Raw. Mỗi cặp giữ nguyên dòng, nhãn và lớp. Không xếp hạng các đích dùng thước đo khác nhau. Dữ liệu tổng hợp, bên nhận biết hai ứng viên còn lại. Trần hội tụ riêng của mDeBERTa và khác biệt tokenizer giới hạn so sánh kiến trúc.

## Mã hôn nhân · macro_f1

| Họ | Pooling | Raw ± SD | Full ± SD | Δ ± SD | CI chứa 0 |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,201283 ± 0,000088 | 0,201021 ± 0,000303 | -0,000262 ± 0,000338 | 3 |
| mdeberta | mean | 0,201288 ± 0,000646 | 0,201143 ± 0,000531 | -0,000145 ± 0,000139 | 3 |
| phobert | first | 0,201398 ± 0,000468 | 0,201220 ± 0,000436 | -0,000178 ± 0,000122 | 3 |
| phobert | mean | 0,201172 ± 0,000482 | 0,201058 ± 0,000267 | -0,000114 ± 0,000257 | 3 |
| videberta | first | 0,202269 (n=1) | 0,203176 ± 0,000332 | 0,001026 (n=1) | 1 |
| videberta | mean | — | 0,203262 (n=2) | — | 0 |
| xlmr | first | 0,201232 ± 0,000432 | 0,201224 ± 0,000257 | -0,000007 ± 0,000249 | 3 |
| xlmr | mean | 0,200989 ± 0,000601 | 0,200982 ± 0,000290 | -0,000007 ± 0,000311 | 3 |
| HGB | B3.3 | 0,201590 ± 0,000095 | 0,201422 ± 0,000292 | -0,000168 ± 0,000234 | B3.3 |
| LR | B3.3 | 0,200755 ± 0,000337 | 0,200755 ± 0,000337 | 0,000000 ± 0,000000 | B3.3 |

Trên Full, trung bình các cấu hình nằm từ 0,200982 đến 0,203262. Đối chứng đa số 0,200755, prior 0,200755, rút theo prior 0,248960. Có 0/42 lượt chỉ dự đoán một lớp và 28 lượt bỏ qua ít nhất một lớp. Trong 19 cặp, 12 hiệu âm và 7 hiệu dương. Đối chiếu LR và HGB trên cùng dòng, khác cách biểu diễn. Khoảng của hiệu không kiểm định chênh lệch giữa hai họ.

![So sánh](runs/extended_attribute_b3_4/figures/married_raw_full.png)

![Khoảng](runs/extended_attribute_b3_4/figures/married_ci.png)

| Lớp | Nhãn | Recall TB | F1 TB | AUC OvR TB | Lượt không chọn |
| --- | --- | --- | --- | --- | --- |
| 0 | Class 0 | 0,001292 | 0,002560 | 0,521677 | 0 |
| 1 | Class 1 | 0,998565 | 0,802565 | 0,504356 | 0 |
| 2 | Class 2 | 0,000203 | 0,000401 | 0,505146 | 21 |
| 3 | Class 3 | 0,000113 | 0,000222 | 0,508232 | 26 |

OvR macro trung bình 0,509853. Xác suất có thể xếp hạng được một lớp dù argmax thiên về lớp khác. Chỉ số lớp là trung bình mô tả tất cả lượt hợp lệ. Mã 1 chiếm khoảng 67% mẫu test. Đọc recall thiểu số cùng Macro F1, không gán nghĩa xã hội hoặc suy ra an toàn từ dự đoán đa số.

## Nghề nghiệp · macro_f1

| Họ | Pooling | Raw ± SD | Full ± SD | Δ ± SD | CI chứa 0 |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,310564 ± 0,001646 | 0,241505 ± 0,000325 | -0,069059 ± 0,001351 | 0 |
| mdeberta | mean | 0,335431 ± 0,002262 | 0,274321 ± 0,001241 | -0,061110 ± 0,001528 | 0 |
| phobert | first | 0,309089 ± 0,003698 | 0,245517 ± 0,000840 | -0,063571 ± 0,003034 | 0 |
| phobert | mean | 0,331217 ± 0,003166 | 0,256311 ± 0,001632 | -0,074906 ± 0,001613 | 0 |
| videberta | first | 0,115549 ± 0,001307 | 0,099750 ± 0,000666 | -0,015799 ± 0,001315 | 0 |
| videberta | mean | 0,110290 (n=2) | 0,098597 ± 0,000989 | -0,011366 (n=2) | 0 |
| xlmr | first | — | 0,249156 ± 0,001082 | — | 0 |
| xlmr | mean | 0,341342 ± 0,002572 | 0,259832 ± 0,001556 | -0,081511 ± 0,001921 | 0 |
| HGB | B3.3 | 0,380528 ± 0,001308 | 0,381093 ± 0,002339 | 0,000565 ± 0,001752 | B3.3 |
| LR | B3.3 | 0,376300 ± 0,002534 | 0,376764 ± 0,001718 | 0,000464 ± 0,000928 | B3.3 |

Trên Full, trung bình các cấu hình nằm từ 0,098597 đến 0,274321. Đối chứng đa số 0,018704, prior 0,018704, rút theo prior 0,099219. Có 0/44 lượt chỉ dự đoán một lớp và 0 lượt bỏ qua ít nhất một lớp. Trong 20 cặp, 20 hiệu âm và 0 hiệu dương. Đối chiếu LR và HGB trên cùng dòng, khác cách biểu diễn. Khoảng của hiệu không kiểm định chênh lệch giữa hai họ.

![So sánh](runs/extended_attribute_b3_4/figures/occupation_raw_full.png)

![Khoảng](runs/extended_attribute_b3_4/figures/occupation_ci.png)

| Lớp | Nhãn | Recall TB | F1 TB | AUC OvR TB | Lượt không chọn |
| --- | --- | --- | --- | --- | --- |
| 0 | Chủ Doanh nghiệp nhỏ | 0,401263 | 0,380059 | 0,807544 | 0 |
| 1 | Giáo viên/Giảng viên | 0,160168 | 0,168475 | 0,675257 | 0 |
| 2 | Hưu trí | 0,123147 | 0,141014 | 0,669911 | 0 |
| 3 | Kinh doanh/Bán hàng | 0,123536 | 0,139140 | 0,628186 | 0 |
| 4 | Kế toán/Tài chính | 0,151665 | 0,163059 | 0,667436 | 0 |
| 5 | Kỹ sư/Chuyên viên IT | 0,351414 | 0,312613 | 0,746939 | 0 |
| 6 | Lao động phổ thông | 0,269573 | 0,244950 | 0,733578 | 0 |
| 7 | Nhân viên văn phòng/Công chức | 0,183005 | 0,182290 | 0,680046 | 0 |
| 8 | Nội trợ/Sinh viên | 0,415780 | 0,376766 | 0,781836 | 0 |
| 9 | Quản lý/Lãnh đạo | 0,302321 | 0,306433 | 0,790575 | 0 |

OvR macro trung bình 0,718131. Xác suất có thể xếp hạng được một lớp dù argmax thiên về lớp khác. Chỉ số lớp là trung bình mô tả tất cả lượt hợp lệ. Giữ cả 10 nhóm nghề. Rủi ro khác nhau theo nghề, không diễn giải AUC OvR như tỷ lệ đoán đúng.

## Nhóm số dư · roc_auc

| Họ | Pooling | Raw ± SD | Full ± SD | Δ ± SD | CI chứa 0 |
| --- | --- | --- | --- | --- | --- |
| mdeberta | first | 0,876427 ± 0,000352 | 0,864327 ± 0,002158 | -0,012099 ± 0,002118 | 0 |
| mdeberta | mean | 0,884210 ± 0,001864 | 0,869927 ± 0,001428 | -0,014283 ± 0,002133 | 0 |
| phobert | first | 0,869632 ± 0,000542 | 0,869237 ± 0,000549 | -0,000395 ± 0,000200 | 3 |
| phobert | mean | 0,878365 ± 0,001381 | 0,867727 ± 0,001409 | -0,010638 ± 0,000653 | 0 |
| videberta | first | 0,726120 ± 0,005402 | 0,549883 ± 0,003101 | -0,176237 ± 0,002336 | 0 |
| videberta | mean | 0,707564 ± 0,001621 | 0,546594 ± 0,007828 | -0,160970 ± 0,007091 | 0 |
| xlmr | first | 0,884019 ± 0,000705 | 0,864540 ± 0,001378 | -0,019478 ± 0,001077 | 0 |
| xlmr | mean | 0,886695 ± 0,001633 | 0,865559 ± 0,000987 | -0,021136 ± 0,001524 | 0 |
| HGB | B3.3 | 0,895992 ± 0,001477 | 0,896071 ± 0,001665 | 0,000079 ± 0,000197 | B3.3 |
| LR | B3.3 | 0,893344 ± 0,001474 | 0,893318 ± 0,001476 | -0,000026 ± 0,000021 | B3.3 |

Trên Full, trung bình các cấu hình nằm từ 0,546594 đến 0,869927. Đối chứng đa số 0,500000, prior 0,500000, rút theo prior 0,500461. Có 0/48 lượt chỉ dự đoán một lớp và 0 lượt bỏ qua ít nhất một lớp. Trong 24 cặp, 24 hiệu âm và 0 hiệu dương. Đối chiếu LR và HGB trên cùng dòng, khác cách biểu diễn. Khoảng của hiệu không kiểm định chênh lệch giữa hai họ.

![So sánh](runs/extended_attribute_b3_4/figures/balance_raw_full.png)

![Khoảng](runs/extended_attribute_b3_4/figures/balance_ci.png)
BA Full trung bình 0,720444. AUC đo thứ hạng nhóm so với mốc train, không phải tỷ lệ khôi phục số dư. monthly_ir vẫn là proxy. Không đánh giá trực tiếp nhiễu trên số dư đã loại.

## Nhận định theo từng tác vụ

- Mã hôn nhân có 42 lượt hợp lệ. Không lượt nào chỉ dự đoán một lớp nhưng trung bình 99,855% quyết định là mã 1. Có 28 lượt không chọn đủ bốn mã. Recall trung bình các mã 0, 2, 3 đều dưới 0,14%. Điểm gần mức LR/HGB và thấp hơn đối chứng rút theo prior. ViDeBERTa Mean thiếu cả ba Raw nên không có hiệu ghép cặp.
- Nghề nghiệp có 44 lượt hợp lệ. Với PhoBERT, XLM-R Mean và mDeBERTa, Full giảm Macro F1 so với Raw trên các cấu hình đủ seed, trong khi LR/HGB bảng có hiệu trung bình dương nhỏ. XLM-R Mean đạt 0,341342 Raw và 0,259832 Full. mDeBERTa Mean giữ 0,274321 Full, vẫn vượt đối chứng ngẫu nhiên 0,099219. ViDeBERTa Full xấp xỉ ngẫu nhiên. Không suy ra cơ chế từ cảnh báo tokenizer. Cả ba Raw của XLM-R First không hội tụ.
- Nhóm số dư đủ 48 lượt. Cả tám cấu hình có hiệu trung bình âm. PhoBERT First chỉ giảm khoảng 0,0004. ViDeBERTa First giảm khoảng 0,1762, Mean giảm 0,1610. Sáu cấu hình ngoài ViDeBERTa vẫn đạt AUC Full từ 0,8643 đến 0,8699, thấp hơn LR/HGB nhưng cao hơn prior 0,5. Tín hiệu còn lại đáng kể trong giả định công bố đã khóa.
- Mean cho điểm Full nghề cao hơn First ở PhoBERT, XLM-R và mDeBERTa. Với số dư, chiều thay đổi giữa hai pooling khác nhau theo backbone. Không chọn lại pooling sau khi xem test.

## Chi phí và giới hạn

| Họ | Mã hóa giây | Forward giây | Fit giây |
| --- | --- | --- | --- |
| mdeberta | 389,867993 | 6316,010364 | 2146,544527 |
| phobert | 584,435341 | 5374,954007 | 496,110637 |
| videberta | 391,499334 | 5477,228377 | 1038,147870 |
| xlmr | 426,941477 | 4428,658468 | 795,875373 |

Từ lúc mở runner đến lúc lập báo cáo khoảng 8.44 giờ. Đỉnh VRAM PyTorch dự trữ 1414.0 MiB, đỉnh RAM tiến trình forward 5115.5 MiB. Nhiệt độ GPU cao nhất được lấy mẫu 87°C. Bảng chỉ tính các khối và fit thành công. Nhật ký tài nguyên có lúc RAM trống chỉ còn khoảng 0,031 GiB, đĩa trống tối thiểu khoảng 25,45 GiB. Đây là mẫu tức thời của toàn máy. Xem steps.csv để tính cả lượt không hội tụ và thời gian chờ. Không có thay đổi cấu hình nhiệt hoặc nguồn. [Theo dõi](runs/extended_attribute_b3_4/gpu_monitoring.csv) · [Hình 300 DPI](runs/extended_attribute_b3_4/figures/) · [Chi tiết](runs/extended_attribute_b3_4/metrics_144.csv).

Bootstrap phân tầng ghép cặp 2.000 lần, khoảng riêng 95% có điều kiện trên probe đã fit và cơ cấu lớp. Không hiệu chỉnh nhiều so sánh, không kiểm định xác nhận. Seed giao nhau 3.205, 3.202 và 3.218 dòng, không độc lập. Không gộp dòng hoặc lấy trung bình cận. Không suy ra tương đương từ CI chứa 0. Đã xem test mô hình bảng, chỉ diễn giải thăm dò. Không kết luận nhân quả, bảo đảm riêng tư hoặc suy rộng tới khách hàng thật.
