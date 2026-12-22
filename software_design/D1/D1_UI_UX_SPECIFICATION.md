# Thiết kế giao diện và điều hướng

Giao diện tiếng Việt, giữ tên phương pháp, mã metric và phiên bản. Ưu tiên máy chiếu 1366×768, kiểm thêm 1280×720 và zoom 200%. Bố cục 12 cột, lề 24 px, sidebar 224 px thu gọn dưới 1024 px. Dưới 768 px xếp một cột, bảng cho cuộn ngang với tên trường cố định. Cỡ chữ nội dung 16 px, điểm chính 28 px, tiêu đề 32 px. Font hệ thống có dấu và số tabular. Nền #F8FAFC, chữ #102A43, hành động #075985. Đo tương phản khi triển khai.

## Khung chung

~~~text
BankPrivacy Lab       C6.1.0   PASS_WITH_LIMITATIONS    Offline
Khám phá     | Tiêu đề màn hình          Nguồn · pha · phạm vi
 01 02 03    | Bộ lọc có nhãn                         Xóa lọc
Thực hành    | Câu hỏi chính           Điểm và mẫu số
 04          | Biểu đồ                 Bảng thay thế
Đánh giá     | Cảnh báo và điều kiện so sánh
 05 06 07    | Xem nguồn                            Tiếp theo
Kiểm toán 08 |
~~~

- Route tĩnh /, /dataset, /pipeline, /lab, /inference, /benchmark, /tradeoff, /audit. URL chỉ chứa bộ lọc công khai, không có handle hay giá trị từng dòng. Back khôi phục lọc và focus. 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08. Lối tắt “Kiểm chứng” mở 08 từ mỗi điểm. Chế độ trình chiếu thu sidebar, giữ nhãn và cảnh báo.
- Trên từng panel dùng nhãn chữ và biểu tượng. Tài liệu xanh lam “Nghiên cứu có sẵn”, nút chạy xanh lục “Thực thi trực tiếp”, hình viền đứt màu nâu “Ví dụ minh họa”. Không tái sử dụng huy hiệu PASS cho live. Cảnh báo có biểu tượng và giải thích cạnh số.
- 04 chia trái điều khiển, phải hai nhánh, dưới là bảng chung. Khi người dùng đổi seed, đặt trạng thái chưa chạy. Chỉ công bố sau khi kiểm xong. Nhấn “Xem kết quả lịch sử” chuyển panel với câu “Các điểm sau thuộc thí nghiệm đã lưu”. Không vẽ liên kết nhân quả từ dòng mẫu đến điểm.
- 05/06 heatmap giới hạn cùng đích và metric, tooltip có phase, method, seed, mẫu số, đơn vị và bootstrap nếu có. Không nối đường qua null. 07 trục x ΔAUC địa lý, y ΔAUC churn. Trái trên thuận lợi theo điểm. Dùng marker riêng LR/HGB, trục hiệu đối xứng quanh 0. Cặp có CI giữ cả điểm ngoài khoảng và ký hiệu cảnh báo. Hiện 6 chữ số cho Δ nhỏ, xem độ chính xác gốc trong bảng. 08 hiển thị cờ CI theo khóa, không cắt trục khiến điểm mất.
- Tất cả biểu đồ có bảng HTML và tóm tắt văn bản. Tab theo thứ tự nhìn, Enter mở chi tiết, Esc đóng và trả focus. aria-live cho trạng thái job, tôn trọng reduced motion. Không chỉ dựa màu hoặc hover. Chặn double-submit, bỏ response đã cũ khi đổi lọc. Retry chỉ GET, POST phải do người dùng quyết định.

## Kiểm thử quan sát

Từ 07 mở nguồn LR địa lý rồi quay lại, giữ nguyên filter và không có thông tin hàng trong URL. Rút mạng trước khởi động. Tắt fixture vẫn vào 01/05/08. Giả lập lỗi snapshot hiển thị mã và không còn số trên chart cũ. Người xem đọc được giới hạn ngay cả khi thu menu.
