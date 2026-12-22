# Phương pháp và kiểm toán

## Ranh giới giữa các giao thức

Dòng thời gian chín mốc trình bày lịch sử từ tái dựng đến Research Freeze. Tái dựng khớp 47/122 ô ở độ chính xác in. Thiếu dự đoán gốc để khẳng định phục hồi mã hoặc kết quả gốc. Benchmark mở rộng B4 là công trình của đồ án.

B4 chia 48.000 / 16.000 / 16.000 ở mỗi seed 42, 43, 44. Chặn đích và hậu duệ bị cấm trước tạo đặc trưng. Chỉ học tiền xử lý trên train. Chọn ngưỡng ở validation, khóa trước test. Đa lớp dùng argmax. Hợp ba test là 38.990 dòng, có giao nhau. C3–C4 dùng validation để chẩn đoán và chọn thiết kế.

C5.2 và C5.3 dùng phần còn lại 41.010 dòng. Mỗi lần lặp gồm năm fold ngoài, mỗi fold có 24.606 train, 8.202 validation trong, 8.202 đánh giá ngoài. Từng dòng được đánh giá ngoài ba lần. C5.3 dùng lại địa lý từ C5.2. So sánh trực tiếp số dư không fit classifier. Đánh giá độ bền nội bộ chưa xác nhận độc lập.

## Danh mục mô hình

LR và HGB mỗi họ 36 dòng. Mỗi trong bốn encoder đóng băng có 72 dòng qua First và Mean. First lấy vị trí đầu. Mean bỏ token đặc biệt và đệm. LR học trên vector cố định, khác với cập nhật trọng số trong thử nghiệm fine-tuning lịch sử. Không cộng pilot hoặc recovery lần hai. Trong B4 có 72 dòng mDeBERTa dùng trần 5.000 vòng. Ngoài ra đúng 10 probe phục hồi theo V2 gồm 7 ViDeBERTa và 3 XLM-R. Trần số vòng không phải số vòng thực chạy.

Nguồn kỹ thuật lịch sử gồm MULTI_ATTRIBUTE_B2_PROTOCOL.md, EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md, EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md, MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md và các báo cáo TECHNICAL_VALIDATION của từng họ. Hồ sơ ghi số tham số backbone ViDeBERTa 183.754.752, XLM-R 277.453.056, mDeBERTa 278.218.752. Không nội suy số tham số PhoBERT từ nhãn Base. Một số lượt tabular thiếu n_iter.

## Thống kê

24 mục từ điển có tìm kiếm, công thức hoặc quy tắc thực hành, ví dụ và giới hạn. Nhóm B4 địa lý, giới, tuổi dùng 200 lượt bootstrap ghép cặp phân tầng. Ba đích còn lại dùng 2.000. C5.2 và C5.3 dùng 2.000 lượt với trọng số chung theo dòng và giữ cố định mô hình, ngưỡng. Không dùng CI chứa 0 để kết luận tương đương. Không tạo p-value.

Sáu cảnh báo ECE gồm balance LR, HGB, prior, age HGB, prior và geography prior. Cảnh báo thứ bảy là Spearman của số dư trực tiếp. Ước lượng điểm nằm ngoài khoảng phân vị. Chưa có cơ sở kết luận lỗi triển khai. Giữ nguyên điểm và hai cận, không dùng bảy CI phụ này làm bằng chứng chính.
