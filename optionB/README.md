# Phương án B · Thử nghiệm thăm dò trên dữ liệu tổng hợp
Giải nén vào dự án, giữ thư mục optionB. Gửi nội dung CODEX_NEXT.md cho Codex. Không kèm dữ liệu, trọng số hay khóa truy cập.

Bản chạy tham chiếu sử dụng mã tái dựng, verified_run/split_indices.csv và CSV đúng SHA-256 trong manifest. Dùng 3 phân hoạch gốc, phân tầng theo địa lý và churn, không phân tầng lại theo hai nhãn mới. 48.000 mẫu train và 16.000 validation mỗi seed. Đã xem thống kê toàn bộ dữ liệu để chọn mốc tuổi, không chấm test. Các seed có thể trùng mẫu. Đây là thiết kế khám phá.

Hai nhãn được ẩn đồng thời trước release_features. gender_female có 39.992 mẫu dương, age_ge50 có 35.339. Dùng danh sách 15 đầu vào trong manifest, gồm 14 cột gốc và balance_income_ratio. Đây là tập con khác với đầu vào địa lý. Không so sánh chênh lệch AUC giữa các tác vụ như tác động thuần của việc đổi nhãn. Các cột phân khúc, cụm, điểm tổng hợp và biến chưa rõ nguồn gốc được loại thận trọng. Chưa xác minh toàn bộ công thức sinh dữ liệu. Kiểm tra đổi nhãn trên 100 mẫu seed 42 chỉ đánh giá phụ thuộc trực tiếp của mã. Không loại trừ proxy hoặc thông tin có sẵn từ khâu sinh dữ liệu.

Raw và Full đều ẩn hai mục tiêu. Full dùng tokenizer thay thế tên và địa chỉ, nhiễu số và loại trường định danh theo bản dựng. Đo rủi ro suy luận khi cả hai cột bị giữ lại khỏi bản phát hành. Không đánh giá khả năng đảo hàm băm hay tuyên bố bảo đảm riêng tư.

Bảng means.csv là trung bình ROC-AUC validation của ba seed. Delta = Full trừ Raw. validation.csv có các chỉ số phụ tính trên chính tập chọn ngưỡng nên chỉ dùng chẩn đoán. Không có kết quả test hoặc CI chính thức. Không lấy kết quả validation để chọn lại mốc tuổi hoặc bỏ mục tiêu yếu.

Từ thư mục có protocol.py và evaluation.py, chạy bằng Python của môi trường LR/HGB, thay DATA.csv bằng đường dẫn CSV đúng:

    python -B optionB/pilot_b.py --data DATA.csv --splits runs/final_reconstruction/split_indices.csv --out runs/multi_attribute_b1_validation

Không dùng -O. Thư mục đầu ra phải chưa tồn tại. Lượt tham chiếu dùng một luồng tính toán. Xem CODEX_NEXT.md để kiểm tra trước khi mở rộng.
