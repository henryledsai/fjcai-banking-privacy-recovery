# Model Benchmark · /benchmark/

## Bộ lọc và phạm vi

Tập B4 có 360 kết quả. Mặc định Geographic gồm 60 kết quả. Chọn đích, họ, phương pháp, pooling, điều kiện, seed hoặc chỉ số chính. Đổi họ đặt lại phương pháp và pooling, đổi phương pháp đặt lại pooling. Chỉ có pooling First/Mean cho frozen encoder. Chọn metric chuyển sang đích tương thích đầu tiên. URL lưu bộ lọc chính, tab và thứ tự biểu đồ. Tìm kiếm bảng, trang, thu phóng và ẩn phương pháp là trạng thái tạm.

Thẻ tóm tắt chọn phương pháp có điểm lớn nhất trong các điều kiện đã lọc. Raw, Full và Δ luôn cùng phương pháp. Điều kiện ngoài bộ lọc hiển thị N/A. Trường hợp đồng điểm lấy phương pháp đầu tiên theo thứ tự đang xét. Kết quả xếp hạng chỉ mô tả.

## Năm chế độ xem

1. So sánh bằng vị trí hai điểm. Chọn Raw, Full hoặc Delta để sắp giảm dần, thu phóng hoặc mở trục 0–1. Ẩn từng phương pháp chỉ tác động biểu đồ và giữ ít nhất một hàng.
2. Bootstrap CI hiển thị đúng một khoảng 95% trên mỗi cặp phương pháp và seed. Trục đối xứng quanh 0, chấm ở delta và đoạn từ lower đến upper. CI chứa 0 không chứng minh tương đương. Cần cả Raw và Full.
3. Độ ổn định hiển thị điểm riêng theo seed và điều kiện, không nối theo thời gian. Để so tất cả, chọn Tất cả seed.
4. Heatmap mở rộng sang mọi đích cùng metric. Geographic, Gender, Age Group và Balance Group dùng ROC-AUC. Occupation và Encoded Marital Status dùng Macro F1. Giữ bộ lọc phương pháp, điều kiện và seed. Không dùng chênh lệch điểm thô để xếp rủi ro giữa các đích.
5. Bảng có tìm kiếm, sắp xếp theo tiêu đề, 10 dòng mỗi trang. CSV UTF-8 BOM xuất mọi dòng sau lọc và tìm kiếm, theo thứ tự đã chọn, giữ số gốc và N/A. Không xuất đường dẫn hay ID. Cuộn ngang cục bộ để đọc các chỉ số phụ và protocol.

Với nhiều seed, dùng trung bình số học và SD mẫu với mẫu số n−1. Với một seed chỉ dùng điểm đã lưu. Δ bằng Full trừ Raw ở độ chính xác gốc. Không tính trung bình hai cận CI. Các điểm và CI là bằng chứng lịch sử, không có dự đoán mới.
