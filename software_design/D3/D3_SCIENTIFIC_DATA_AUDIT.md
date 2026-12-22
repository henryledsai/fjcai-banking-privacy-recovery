# Kiểm toán dữ liệu D3

C6.1.0 — PASS_WITH_LIMITATIONS. Đối chiếu SHA-256 chỉ đọc ngày 22/12/2026 cho 6.631/6.631 mục historical_hashes.json, 112/112 tệp manifest C6 và ZIP C6 so với sidecar. Manifest có SHA-256 b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. Không chỉnh sửa kết quả, phân hoạch, báo cáo cũ hoặc môi trường Python.

## Đầu vào và thống kê

- 13/13 cặp JSON và schema hợp lệ. Kiểm digest, phiên bản, topic, scope, kiểu, giá trị hữu hạn, enum, required và kích thước theo Draft 2020-12. Registry dùng nội bộ để kiểm ID, giao thức và lineage.
- B4 có 6 × 10 × 2 × 3 = 360 khóa duy nhất theo đích, phương pháp, điều kiện và seed. 180 cặp bỏ điều kiện. 120 nhóm bỏ seed. Đối chiếu score với metric chính, mean theo nhóm và sample SD Geographic. Kiểm điểm frozen của transformer_comparison với tập con của six_attribute_evaluation.
- 69 CI có upper < 0, 111 CI có lower ≤ 0 ≤ upper, 0 CI có lower > 0. Forest dùng Δ, lower, upper và 200 hoặc 2.000 lượt theo bản ghi. Không tính lại bootstrap. Không diễn giải dấu như bằng chứng vượt trội đồng thời trên nhiều phép thử.
- Metric thiếu hiển thị N/A. Một seed không ước lượng SD. Các điểm cùng phương pháp, khác điều kiện được trừ trước khi định dạng. Không trộn ROC-AUC và Macro F1.
- Giữ mDeBERTa V2 và 10 probe phục hồi ViDeBERTa/XLM-R với trần 5.000. Không cộng thêm vào 360. Không đưa fine-tuning chẩn đoán, pilot, lần fit lỗi hay 12 ablation monthly_ir vào bảng chính. C5.3 không phải đối chứng V1.
- Ma trận 31 mục, chỉ 26/20/18 đi ra theo ba schema. Sáu trường unknown provenance. File CSV chỉ xuất danh sách cột trong model.ts, không chứa source_file, đường dẫn, digest hoặc khóa khách hàng.

Kiểm tra tính nhất quán với bằng chứng đã khóa. Không xác minh độc lập trên ngân hàng thật. Không chạy mô hình hoặc sửa bảy cảnh báo khoảng phụ ECE/Spearman.
