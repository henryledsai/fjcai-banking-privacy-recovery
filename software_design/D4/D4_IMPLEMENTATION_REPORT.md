# BankPrivacy Lab 0.4.0 · Attribute Inference Explorer

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**

D4 hoàn thiện /inference/ ở chế độ tĩnh và chỉ đọc. C6.1.0 — PASS_WITH_LIMITATIONS. Bốn màn hình có nội dung gồm Tổng quan, Kiến trúc bảo vệ dữ liệu, So sánh mô hình và Suy luận thuộc tính. Ba màn hình còn lại giữ khung. D5 và D6 chưa triển khai.

## Đường đọc đề nghị

1. Chọn một thuộc tính. Đọc định nghĩa nhãn, số lớp, nguồn bị chặn và danh sách trường quan sát. Bộ chọn thuộc tính và seed B4 đồng bộ với URL. Trang mặc định là Geographic, tất cả seed.
2. So sánh điểm cao nhất của Raw và Full riêng từng điều kiện. Δ bên dưới luôn đối chiếu cùng phương pháp đạt cực đại Full với chính phương pháp đó ở Raw. Cách chọn cực đại hậu nghiệm chỉ mô tả đối thủ đã quan sát.
3. Đồ thị ghép cặp dùng vị trí ngang của hai điểm. Mốc nét đứt là baseline đúng theo nhiệm vụ. Nút Nhãn số bật/tắt cột Δ, nút phóng to mở rộng trong trang và Trục 0–1 đổi miền. Mở bảng lấy mean ± sample SD hoặc điểm seed. Nhấp tên phương pháp trong bảng để chuyển sang Benchmark với đích, phương pháp và seed tương ứng.
4. Xem ma trận công bố, hiệu theo seed và CI bootstrap. Ma trận tách trường sinh nhãn, hậu duệ bị chặn, mục loại chung và trường không nằm trong schema. Không quy mọi trường bị loại thành leakage đã chứng minh.
5. Khu vực Candidate A đọc C5.3 riêng, có bảng lớp LR/HGB. Geographic dẫn thêm cặp C5.2. Seed B4 không thay đổi C5.3. Không có phép trừ giữa hai thiết kế này.

## Tổ chức triển khai

- scripts/inference.mjs kiểm tra schema, số lớp, baseline và phạm vi, tạo src/lib/data/inference.json từ dữ liệu đã khóa. Đọc bảng baseline tổng hợp B3.3 theo digest. Chỉ bổ sung accuracy vào projection điểm B4 cho diễn giải mất cân bằng.
- src/features/inference/model.ts quản lý lựa chọn, liên kết, metadata, ma trận và phép tính. index.tsx kết hợp các phần, features.tsx hiển thị quyền quan sát, comparison.tsx trình bày đối chiếu, residual.tsx tách bằng chứng nội bộ.
- Dùng chung Paired của ECharts, Forest, định dạng số, thống kê, khung giao diện D2–D3. Route tĩnh dùng Suspense cho useSearchParams. Hỗ trợ theme, trình chiếu, mở rộng nội dung bằng bàn phím.
- Kiểm thử ở tests/inference.test.ts và tests/inference.mjs. Test-Dashboard.ps1 chạy cả hồi quy. Không có dịch vụ dữ liệu, nhập khách hàng, model, training hay inference runtime. Không thêm dependency ứng dụng trong D4.

## Giới hạn

Các diễn giải áp dụng cho dữ liệu tổng hợp và đối thủ đã thử. Trường nghiệp vụ có nguồn sinh chưa rõ vẫn có thể truyền tín hiệu. Các chỉ số khác loại không dùng để xếp hạng chéo. Không có chỉ số riêng tư tổng hợp hoặc tuyên bố ẩn danh.
