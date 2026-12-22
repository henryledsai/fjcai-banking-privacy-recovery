# BankPrivacy Lab 0.5.0 · Phase D5

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**

Hai trang tĩnh mới dùng bộ thành phần D2–D4, Next.js static export, React, ECharts SVG, bảng HTML và phông chữ cục bộ. Không thêm gói phụ thuộc. C6.1.0 — PASS_WITH_LIMITATIONS. Dừng chờ nghiệm thu D5.

## 05 · /privacy-utility/

- Đánh đổi. KPI theo LR hoặc HGB. Bộ lọc điểm độc lập cho phép giữ cả hai mô hình để đối chiếu. Hình tròn LR, hình thoi HGB. Chọn Toàn cảnh để thấy bốn vùng, Phóng đại để đọc phần có quan sát. Nhãn điểm là lần lặp và fold. Tooltip và bảng có Δ. Các điểm quá gần có thể ẩn bớt nhãn. Forest plot dùng hai thang riêng và mốc 0.
- Thành phần bảo vệ. Đối chiếu C1–C2 trên test tái dựng. Chín dòng tương ứng năm đầu vào phân biệt. Hiển thị alias, tương tác và các hiệu nhỏ đến 10 chữ số trong bảng.
- Nhóm đặc trưng. Chọn G1–G6, đọc trường nguồn và dẫn xuất. C3 và C4 là validation. Kết quả chọn thiết kế khác phạm vi đánh giá độ bền C5.2.
- Chi phí. Chọn mô hình, chính sách ngưỡng và tỷ lệ chi phí. Điểm đang chọn được phóng lớn. Bảng có chi phí hai phía, hiệu, CI và số fold giảm. Không suy ra dòng tiền.

## 06 · /residual-risk/

- Đặt sáu đích trong hai thang đo riêng. Mỗi bảng có hai mô hình và ba mốc đối chứng. Không xếp hạng chung hoặc lấy hiệu với B4.
- Tách phơi lộ trực tiếp khi thấy số dư nhiễu trên 20 trường khỏi suy luận kiểm soát trên 18 trường. Đồ thị dùng tỷ lệ trung bình từng dải qua 15 fold. Không tái dựng bản ghi.
- Tra cứu proxy theo từng đích, đối chiếu token tên trước và sau gộp danh mục hiếm. Cảnh báo về nguồn gốc và giới hạn suy luận nằm ở mục Giới hạn.

## Bảo trì

scripts/import.mjs kiểm tra SHA-256 và schema trước khi scripts/d5.mjs tạo trade.json và risk.json. Bốn bảng CSV bổ sung chỉ dùng dạng đơn giản đã khóa, dừng nếu xuất hiện dấu ngoặc kép hoặc sai số cột. Chỉ out được phục vụ. Mã giao diện nằm trong src/features/explore. URL lưu mục xem và mô hình KPI. Các lựa chọn cục bộ như tỷ lệ, proxy và phóng to đặt lại khi tải lại trang.

Tài liệu hướng dẫn và tiến độ đã cập nhật. Màn hình Phương pháp và kiểm toán giữ khung. Không có backend, dữ liệu cá nhân, mô hình chạy trực tiếp hoặc thay đổi nghiên cứu.
