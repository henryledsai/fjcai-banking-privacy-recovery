# Giới hạn và câu hỏi còn mở

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

1. Dữ liệu tổng hợp một nguồn, 5.100 tên và 16 địa chỉ. Không có mã sinh để xác minh tính đại diện, quan hệ nhân quả hay nguồn gốc sáu trường. Khóa dòng duy nhất chưa xác nhận độc lập khách hàng.
2. Ba tập test giao nhau lần lượt 3.205, 3.202, 3.218 dòng theo các cặp 42–43, 42–44, 43–44. Tập nội bộ gồm 17.427 dòng luôn thuộc train và 23.583 dòng từng làm validation. Loại test cũ không xóa tiếp xúc khi thiết kế A. Chưa có Independent Confirmation.
3. CI điều kiện giữ nguyên mô hình, ngưỡng và fold. Không đánh giá phân tán do fit lại. Không hiệu chỉnh đồng thời nhiều đích và mô hình. [Bảy khoảng phụ](../data/interval_flags.csv) cần thận trọng. Không chọn phương pháp theo test rồi gọi là xác nhận.
4. Bên nhận có dữ liệu gắn nhãn cùng nguồn. Hai mô hình kiểm tra A chưa giới hạn khả năng mọi đối thủ. Tra cứu trên khóa khớp không chứng minh tái định danh thực. Một mức σ không đủ khảo sát độ nhạy hay thiết lập Differential Privacy.
5. Chưa biết ngày exit và thời điểm tính biến, nhất là last_active_date, last_transaction_month, active_member và điểm hành vi. Churn hồi cứu chưa đo hiệu quả giữ chân. Chưa có tỷ lệ chi phí xác nhận, ngân sách liên hệ hay biên không thua kém.
6. Trước một nghiên cứu khác cần đăng ký nguồn mới, nhóm khách hàng, cửa sổ thời gian, endpoint, biên nghiệp vụ, cỡ mẫu, tiêu chí xử lý lỗi và ngân sách. Nếu cần đánh đổi khi ẩn số dư phải đo churn trên cùng 18 trường. Mọi fit bổ sung cần phê duyệt riêng. Không nằm trong bản đóng băng.
