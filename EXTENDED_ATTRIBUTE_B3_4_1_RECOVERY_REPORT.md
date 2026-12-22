# B3.4.1 · Phục hồi hội tụ của probe đóng băng

**10/10 lượt đạt.** Đã chấm 160,000 dòng test và lưu 160,000 dòng validation. Bổ sung 9 cặp chính và 9 cặp AUC phụ. Không chấm lại test cho 134 probe cũ.

## Vì sao cần V2

Bảy lượt ViDeBERTa và ba lượt XLM-R dừng với trạng thái LBFGS 1 do hết 1.000 vòng. Đây là nguyên nhân dừng được ghi trong [hồ sơ gốc](runs/extended_attribute_b3_4/failed_probes.csv). Chưa xác định nguyên nhân sâu hơn về điều kiện số. Cả ba nguồn failed_probes.csv, convergence.csv và audit.json khớp chính xác, kèm 10 failure.json và không có tệp test cho các khóa này. Các lượt khác đã có kết quả nên ngoại lệ mang tính hậu nghiệm. Không dùng mức điểm test để chọn probe.

[Giao thức V2](EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md) cho phép thêm số vòng như tiền lệ mDeBERTa. [Khác biệt duy nhất](runs/extended_attribute_b3_4_1_recovery/protocol_difference.csv) là tăng trần 1.000 lên 5.000 cho 10 khóa. Khởi tạo chuẩn, không warm start. Giữ LBFGS, C=1, L2, tol=10⁻⁴, intercept, không trọng số lớp, scaler và LR FP64 trên train 48.000 dòng. Thứ tự nhãn, split, embedding và argmax giữ nguyên. Không dùng ngưỡng nhị phân.

## Kiểm tra trước khi chạy

Biên bản [lần kiểm tra đầu](runs/extended_attribute_b3_4_1_recovery/preflight_01/locked_protocol_v2.json) lưu lỗi đọc thuộc tính dtype của pandas thay vì cột dtype. Không fit với khóa này. Đã sửa bộ đọc và xác minh cả năm ma trận bằng SHA-256, 80.000 × 768 FP32, row_index, schema, nhãn, split, hash ID, cấu hình tokenizer và revision đã khóa. Không mở 91 ma trận khác. Không tải encoder hay tạo embedding. Khóa có hiệu lực lúc 2026-12-21T02:51:24.493000+00:00, SHA-256 `f9a9a58474349b055aaea23361735c4c4b1c0b7f16615935dfa1ace80dcab3a6`. Fit đầu tiên lúc 2026-12-21T02:52:04.586104+00:00. [Khóa mô hình](runs/extended_attribute_b3_4_1_recovery/models_locked.json) lúc 2026-12-21T03:02:36.697127+00:00 trước khi chấm test.

## Kết quả hội tụ

| Họ | Pooling | Đích | Seed | Điều kiện | Vòng | Giây fit | RAM đỉnh MiB | Chuẩn hệ số |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| videberta | first | married | 43 | raw | 1050 | 48,980359 | 759,570000 | 8,313946 |
| videberta | first | married | 44 | raw | 1030 | 50,517634 | 759,990000 | 8,344971 |
| videberta | mean | married | 42 | raw | 1125 | 58,783608 | 759,820000 | 9,587729 |
| videberta | mean | married | 42 | full | 1035 | 49,647733 | 759,890000 | 7,957649 |
| videberta | mean | married | 43 | raw | 1125 | 54,419766 | 759,700000 | 9,326019 |
| videberta | mean | married | 44 | raw | 1135 | 54,481552 | 759,990000 | 9,426593 |
| videberta | mean | occupation | 42 | raw | 1007 | 58,218978 | 766,110000 | 18,687734 |
| xlmr | first | occupation | 42 | raw | 1037 | 59,457435 | 765,310000 | 33,885417 |
| xlmr | first | occupation | 43 | raw | 1047 | 65,573598 | 765,060000 | 33,651821 |
| xlmr | first | occupation | 44 | raw | 1082 | 68,503700 | 765,220000 | 33,975838 |

CPU tuần tự, tối đa 4 luồng OpenBLAS, mỗi probe một tiến trình. Tổng thời gian trong hàm fit 568.6 giây. Từ bắt đầu fit đến hết test 658.6 giây. RAM đỉnh của tiến trình fit 766.11 MiB. Mẫu RAM khả dụng thấp nhất 1.110 GiB và đĩa trống thấp nhất 27.407 GiB, lấy mẫu mỗi 10 giây. [Cấu hình](runs/extended_attribute_b3_4_1_recovery/locked_protocol_v2.json) · [Hệ số, intercept, cảnh báo, hash và chẩn đoán validation](runs/extended_attribute_b3_4_1_recovery/recovery_convergence.csv).

## Điểm test mới

| Họ | Pooling | Đích | Seed | Điều kiện | Macro F1 | BA | OvR macro | Số lớp bỏ qua |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| videberta | first | married | 43 | raw | 0,203231 | 0,250563 | 0,500772 | 0 |
| videberta | first | married | 44 | raw | 0,202674 | 0,250489 | 0,499615 | 0 |
| videberta | mean | married | 42 | raw | 0,202066 | 0,249431 | 0,501010 | 0 |
| videberta | mean | married | 42 | full | 0,202779 | 0,250079 | 0,500415 | 0 |
| videberta | mean | married | 43 | raw | 0,202553 | 0,250069 | 0,501343 | 0 |
| videberta | mean | married | 44 | raw | 0,202697 | 0,250269 | 0,506005 | 0 |
| videberta | mean | occupation | 42 | raw | 0,114639 | 0,116077 | 0,526520 | 0 |
| xlmr | first | occupation | 42 | raw | 0,341382 | 0,349228 | 0,835963 | 0 |
| xlmr | first | occupation | 43 | raw | 0,335959 | 0,343647 | 0,833761 | 0 |
| xlmr | first | occupation | 44 | raw | 0,336541 | 0,344344 | 0,834809 | 0 |

**Mã hôn nhân.** Trung bình 99.6052% dự đoán là mã 1. Recall các mã 0, 2, 3 trung bình lần lượt 0,002607, 0,001278, 0,000611. Không gán ý nghĩa nghiệp vụ cho mã. Phân biệt xác suất với quyết định chọn lớp.

**Nghề nghiệp.** Macro F1 của các lượt mới từ 0,114639 đến 0,341382. Tỷ lệ dự đoán cao nhất cho một lớp trong một lượt là 12.97%. Giữ đủ 10 nghề trong thước đo.

Có 0 lượt chỉ chọn một lớp và 0 lượt không chọn đủ lớp. [Kết quả chi tiết](runs/extended_attribute_b3_4_1_recovery/recovered_metrics.csv) · [Từng lớp](runs/extended_attribute_b3_4_1_recovery/per_class_metrics.csv) · [Ma trận](runs/extended_attribute_b3_4_1_recovery/confusion_matrices/).

## Chênh lệch ghép cặp

ViDeBERTa Mean married seed 42 thiếu cả Raw và Full. Tám cặp còn lại dùng lại xác suất test của vế đã đạt từ B3.4. Kiểm tra cùng chỉ số và nhãn. Các hiệu là Full − Raw.

| Họ | Pooling | Đích | Seed | Δ Macro F1 | Cận dưới | Cận trên |
| --- | --- | --- | --- | --- | --- | --- |
| videberta | first | married | 43 | -0,000431 | -0,002695 | 0,001958 |
| videberta | first | married | 44 | 0,000757 | -0,001619 | 0,003563 |
| videberta | mean | married | 42 | 0,000713 | -0,001670 | 0,002980 |
| videberta | mean | married | 43 | 0,001089 | -0,001600 | 0,003797 |
| videberta | mean | married | 44 | 0,000186 | -0,002450 | 0,002856 |
| videberta | mean | occupation | 42 | -0,016698 | -0,023169 | -0,010290 |
| xlmr | first | occupation | 42 | -0,092926 | -0,101792 | -0,084334 |
| xlmr | first | occupation | 43 | -0,085556 | -0,093982 | -0,077100 |
| xlmr | first | occupation | 44 | -0,087932 | -0,096702 | -0,079081 |

| Họ | Pooling | Đích | Seed | Δ OvR macro | Cận dưới | Cận trên |
| --- | --- | --- | --- | --- | --- | --- |
| videberta | first | married | 43 | 0,005194 | -0,005682 | 0,016692 |
| videberta | first | married | 44 | 0,001092 | -0,011102 | 0,012833 |
| videberta | mean | married | 42 | -0,000596 | -0,013048 | 0,011182 |
| videberta | mean | married | 43 | -0,004369 | -0,015603 | 0,007396 |
| videberta | mean | married | 44 | -0,007260 | -0,018966 | 0,004595 |
| videberta | mean | occupation | 42 | -0,023136 | -0,030042 | -0,016304 |
| xlmr | first | occupation | 42 | -0,088332 | -0,092318 | -0,084547 |
| xlmr | first | occupation | 43 | -0,086611 | -0,090531 | -0,082817 |
| xlmr | first | occupation | 44 | -0,088889 | -0,092736 | -0,084855 |

Bootstrap ghép cặp phân tầng nhãn thật 2.000 lần với SeedSequence([seed,3]). Cùng mẫu hai vế, không fit lại. Hai cách tính xếp hạng và lấy mẫu độc lập khớp với sai lệch cực đại 0.0. CI percentile 95% riêng lẻ có điều kiện trên mô hình đã fit, chưa hiệu chỉnh đa so sánh. Các seed giao nhau. Không suy ra tương đương khi chứa 0.

[Kiểm toán](runs/extended_attribute_b3_4_1_recovery/recovery_audit.json) kiểm tra lại 134 bộ chỉ số cũ từ xác suất, nhãn, thứ tự, hash và nguồn của 216 kết quả trước, 12 ablation, toàn bộ CI cũ. Xem [bảng hợp nhất](EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md) để đối chiếu LR/HGB.
