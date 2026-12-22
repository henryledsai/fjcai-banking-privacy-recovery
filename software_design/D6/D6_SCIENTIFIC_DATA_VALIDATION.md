# Đối chiếu dữ liệu khoa học D6

## Tính toàn vẹn

C6.1.0 — PASS_WITH_LIMITATIONS. Manifest nguồn có SHA-256 b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. Đối chiếu SHA-256 112 mục và 6.631 mục lịch sử trong phạm vi dự án, không có khác biệt. ZIP C6 khớp sidecar 398bb546af8c66c81c3347b5964b14de9b3d7e4997bba146264c72dbc0524cc4. Kiểm tra digest RESEARCH_FREEZE.md với audit. Build kiểm 13 JSON và 13 schema bằng Ajv, đúng phiên bản, chủ đề, số hữu hạn và hash.

## Kiểm tra chéo

Phép đọc độc lập dùng thư viện chuẩn trên CSV tổng hợp đã xác minh. Dung sai tuyệt đối 10⁻¹² đối với điểm và cận, dùng sai số tương đối 10⁻¹² khi đối chiếu trung bình sai số số dư. Không đọc lại dự đoán để chấm test.

| Nguồn | Kết quả |
|---|---|
| modules | Khớp đủ 8 vị trí, trách nhiệm và quy tắc A |
| v1_360, paired_main_180, summary_120 | Khớp 360 kết quả, 180 cặp và 120 trung bình với SD mẫu. 6 đích, 6 họ, 10 phương pháp |
| schemas và baselines | Khớp 92 vị trí trường, nguồn nhãn, mốc theo seed, trung vị số dư |
| ablation_12 | Đủ 12 khóa riêng. Trung bình từng nhóm 3 seed khớp 4 dòng tổng hợp |
| C1–C4 | Khớp 9 điều kiện, 5 đầu vào, 32 tương phản, 6 nhóm, 42 dòng chẩn đoán, 8 dòng validation, 9 dòng tra token |
| C5.2 | Ghép 60 cặp thành 30 điểm ở 15 fold. Kiểm 4 CI AUC, 20 chi phí và 8 dòng FP/FN |
| C5.3 | Khớp 30 dòng điểm và CI, 48 dòng proxy được dùng, 15 fold trực tiếp, 90 dòng dải khoảng cách, 18 thống kê trực tiếp và các bảng lớp được dùng |
| c53_bootstrap_intervals | Lọc điểm nằm ngoài cận, đối chiếu đủ 7 khóa và giá trị với scientific_limitations |
| catalog | 807 ID duy nhất. Mỗi bản ghi đối chiếu trường nguồn hoặc phép đếm phân biệt, CI khi có và SHA-256 |

## Diễn giải

C5.2 có Δ địa lý LR −0,046247 và HGB −0,049189. Δ churn +0,000235 và +0,000492 với hai CI chứa 0. Theo điểm, 18/30 lượt cùng cải thiện và 12 lượt đánh đổi. Chi phí phụ thuộc tỷ lệ FP/FN. HGB A ở tỷ lệ 20 giảm trung bình 18,394 đơn vị giả định mỗi 1.000 lượt dù chỉ 7/15 fold giảm.

C5.3 giữ nhóm 99,7456% khi quan sát số dư nhiễu. Có 313 lượt đổi trong 123.030 lượt đánh giá lặp. Sau khi chặn balance và balance_income_ratio, AUC nhóm số dư LR 0,930672 và HGB 0,934991. Đây là thứ hạng hai lớp. Không suy ra độ chính xác hoặc khả năng khôi phục số dư liên tục. Không lấy hiệu trực tiếp với B4.

Các phép kiểm chứng minh tính nhất quán với nguồn đã lưu. Không có tái lập độc lập hoặc thí nghiệm mới.
