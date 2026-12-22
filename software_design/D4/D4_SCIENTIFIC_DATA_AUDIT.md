# Kiểm toán bằng chứng D4

## Nguồn và toàn vẹn

Đối chiếu bản D3 với manifest bàn giao trước khi sửa. Kiểm tra SHA-256 cho 6.631/6.631 mục lịch sử và 112/112 mục manifest C6. ZIP C6 khớp sidecar, RESEARCH_FREEZE.md khớp audit.json. Manifest C6 ghim b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. Build kiểm 13 cặp JSON và schema Draft 2020-12. Hướng dẫn hiện hành là tài liệu phát triển phần mềm, không thay các tệp trong C6.

## B4 · Phân loại và điều kiện quan sát

| Đích | Định nghĩa | Số trường | Chỉ số | Mốc trung bình |
|---|---|---:|---|---:|
| Geographic | TP.HCM so với phần còn lại | 26 | ROC-AUC | 0,5 |
| Gender | Nữ là lớp 1, nam lớp 0 | 14 | ROC-AUC | 0,5 |
| Age Group | Tuổi ≥ 50 là lớp 1 | 14 | ROC-AUC | 0,5 |
| Encoded Marital Status | Mã danh nghĩa 0, 1, 2, 3 | 13 | Macro F1 | 0,248960 |
| Occupation | 10 nhóm nghề NFC | 13 | Macro F1 | 0,099219 |
| Balance Group | Số dư Raw ≥ trung vị train theo seed | 12 | ROC-AUC | 0,5 |

Mốc nhị phân là xếp hạng ngẫu nhiên. Mốc đa lớp là Macro F1 khi rút nhãn theo phân bố train. Chỉ số lớp đa số trình bày riêng. Dữ liệu seed từ runs/extended_attribute_b3_3_official/baselines.csv, SHA-256 6a8628948bd276d7ebd01b27bf8a3dc89c1213819928c76674045296a2cbd762 đã đối chiếu historical_hashes. Đây là bảng thống kê tổng hợp, không có bản ghi khách hàng. Trung bình khớp six_attribute_evaluation. Ba trung vị B4 theo seed 42/43/44 là 30.984.223, 30.902.758 và 30.760.456,5. Không gán đơn vị tiền chưa xác minh.

B1 tra cứu bằng tên hoặc token tên không sai trên các khóa validation tìm thấy, vẫn có khóa chưa gặp ở seed 44. Đây là chẩn đoán riêng theo MULTI_ATTRIBUTE_B1_AUDIT.md. B4 đã loại tên khi đánh giá Gender. Với Occupation, cả 24 cặp encoder giảm điểm, LR/HGB lại tăng nhẹ về trung bình. Với married, mô hình có thể nghiêng mạnh về mã phổ biến nên xem Macro F1 và balanced accuracy. Không suy đoán nghĩa các mã.

## Đối chiếu độc lập

Dùng phép đọc CSV và thống kê mô tả riêng, dung sai 10⁻¹² cho số thực, so chuỗi chính xác. Đã kiểm từng tệp CSV dưới đây với manifest trước khi đọc. Không dùng model hoặc xác suất từng người.

- v1_360, paired_main_180, summary_120, schemas. Kiểm 360 điểm và metric, 180 cặp cùng phương pháp, seed, Δ và khoảng, 120 nhóm trung bình, sample SD mẫu số n−1, mốc tham chiếu và 92 vị trí trường. Ba đích Geographic, Gender, Age dùng 200 lượt. Ba đích mở rộng dùng 2.000. Không gộp cận. CI chứa 0 không chứng minh tương đương.
- c52_fold_summary và c52_bootstrap_intervals. Kiểm các cặp địa lý và điểm AUC cùng khoảng của hiệu V2−V1. Giảm ở 30/30 cặp. Điểm A của địa lý được C5.3 dùng lại.
- c53_primary, c53_class_summary, residual_secondary và c53_direct_balance. Kiểm trung bình, cận, thống kê lớp LR/HGB, độ chính xác và tỷ lệ giữ nhóm. 41.010 dòng đủ điều kiện trong 3 lần × 5 fold. Các fold có lặp. 99,7456% là tỷ lệ lượt giữ nhóm khi quan sát số dư đã nhiễu trên 20 trường. Chặn balance và balance_income_ratio còn 18 trường, HGB ROC-AUC 0,934991 đo thứ hạng hai nhóm. Không có bằng chứng tái dựng chính xác số dư. Không lấy hiệu với B4.

Không mở lại 6 CI ECE và 1 CI Spearman phụ đã cảnh báo. Không có xác nhận độc lập ngoài dữ liệu tổng hợp. Các phép kiểm xác nhận tính nhất quán, không kiểm định mới.
