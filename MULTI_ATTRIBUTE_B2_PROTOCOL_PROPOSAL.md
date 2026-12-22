# Đề xuất B2 sau B1.1 · 120 tổ hợp có kiểm soát

**Chưa được phê duyệt chạy.** Đề xuất này cập nhật thiết kế dự kiến 15 trường trong [tài liệu sau B1](MULTI_ATTRIBUTE_EXPERIMENT_PROPOSAL.md). [Nhánh A](MULTI_ATTRIBUTE_PROXY_AUDIT.md) giữ bằng chứng tra cứu tên riêng. Chỉ [nhánh B](MULTI_ATTRIBUTE_B1_1_REPORT.md) với 14 trường được đề xuất cho bảng so sánh B2.

## Câu hỏi và phạm vi

Khi đồng thời ẩn tên, giới tính và tuổi, các mô hình khai thác được bao nhiêu tín hiệu giới tính và tuổi ≥ 50 từ cùng bản phát hành? Full thay đổi mức xếp hạng so với Raw đến đâu? Duy trì cả hai mục tiêu dù giới tính gần mức ngẫu nhiên ở B1.1 để tránh lựa chọn theo kết quả. Tuổi cho phép khảo sát tín hiệu còn lại. Giới tính cho phép kiểm tra giới hạn của kết luận từ hai họ mô hình bảng. Không đặt giả thuyết rằng Transformer phải tốt hơn.

| Nhóm | Thiết kế | Số tổ hợp |
|---|---|---:|
| Mô hình bảng | 2 nhãn × LR/HGB × Raw/Full × 3 seed | 24 |
| Probe tuyến tính | 2 nhãn × 4 encoder × 2 pooling × Raw/Full × 3 seed | 96 |
| Tổng | 10 phương pháp mỗi nhãn, 60 cặp theo seed | 120 |

Không cộng các lượt pilot vào bảng chính thức. Giữ nguyên 60 kết quả địa lý. Không thêm mục tiêu hoặc chạy lại nghiên cứu địa lý.

## Điều kiện phải đáp ứng trước B2

1. Chủ nhiệm phê duyệt giao thức mới, bao gồm quyết định về test. Lưu phiên bản bất biến cùng SHA-256 của mã, trường, dữ liệu, split, môi trường, checkpoint và tokenizer. Không sử dụng cấu hình dựa trên điểm test.
2. Giữ nguyên [quy tắc B1.1](MULTI_ATTRIBUTE_B1_1_PROTOCOL.md), gồm nhãn, seed, phân hoạch, chính sách ẩn đồng thời và [thứ tự 14 trường](runs/multi_attribute_b1_1/selected_features.csv). Kiểm tra lại từng dòng Raw/Full, định danh, khớp biến đổi, chỉ số và tính bất biến khi thay riêng nhãn. Dừng khi có rò rỉ trực tiếp, khác schema hoặc nguồn dữ liệu.
3. Với LR/HGB, giữ make_model và cấu hình hiện tại. Với encoder, dùng bốn checkpoint đã kiểm toán của PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3. Giữ tokenizer, cách tách từ theo từng họ và quy tắc giá trị V2. Tạo **chuỗi mới gồm 14 giá trị**, không thêm tên cột hoặc index. CLS đầu, SEP sau mỗi trường, đệm phải, tối đa 256 token. Kiểm tra trùng chuỗi, UNK và độ dài. Nếu vượt trần, dừng, không cắt hay loại mẫu tùy mô hình.
4. Đóng băng encoder ở FP32, eval và inference_mode. Tính First và Mean từ một forward của tầng cuối. Mean loại marker và padding. Fit StandardScaler và LR riêng cho từng nhãn và cấu hình trên train, L2, C=1, LBFGS, tol=1e−4, random_state theo seed. Tối đa 1.000 vòng, riêng mDeBERTa-v3 theo [V2](MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md) là 5.000. Ghi rõ chênh lệch ngân sách và dừng nếu không hội tụ.

## Chia sẻ embedding và quản lý tài nguyên

**Có thể chia sẻ giữa hai nhãn** vì đầu vào B1.1 giống nhau. Chỉ dùng cache mới nếu khớp giá trị 14 trường, thứ tự dòng, checksum, cách tuần tự hóa, tokenizer, checkpoint, pooling và điều kiện. Cấm embedding địa lý chứa nhãn mới và mọi biểu diễn B1 có tên. Không dùng chung mô hình phân loại, ngưỡng hay xác suất.

Raw có thể trích xuất một lần theo thứ tự CSV rồi chọn hàng bằng chỉ số đã xác minh. Full phải tách theo seed do token và nhiễu. Kiểm tra vector hữu hạn, phương sai, checksum và tái trích xuất 16 hàng đầu mỗi khối với sai số tuyệt đối tối đa dưới 10⁻⁵. Ghi thời gian và VRAM thực tế. Với vector 768 chiều FP32, 4 encoder × 2 pooling × 4 biểu diễn × 80.000 dòng cần khoảng 7,32 GiB cho embedding. Dự toán cũ 5–8 giờ, VRAM 3–4 GiB và 20–30 GiB đĩa là mốc tham khảo từ [chi phí địa lý](runs/transformer_comparison_final/computational_cost.csv), chưa đo trên 14 trường.

## Khóa đánh giá và diễn giải

- Chọn ngưỡng tối đa balanced accuracy trên validation theo choose_threshold. Khóa toàn bộ cấu hình, hash mô hình và ngưỡng trước khi mở chấm test một lần theo phê duyệt. Ghi xác suất, nhãn, index được kiểm soát truy cập và chỉ số để tính lại độc lập. Không đưa PII vào báo cáo.
- Báo ROC-AUC và ΔAUC Full − Raw theo từng nhãn, phương pháp, seed. Bổ sung các chỉ số B1.1, Brier, log loss và đối chứng xác suất hằng từ train. Không chọn pooling theo test. Không lấy F1 làm bằng chứng riêng về khả năng xếp hạng.
- Tính khoảng 95% từ 200 bootstrap phân tầng theo nhãn đang xét, ghép Raw/Full cùng dòng, RNG theo seed. Báo trung bình và SD mẫu qua ba seed, không gộp dự đoán lặp hay lấy trung bình cận khoảng. Nêu rõ điều kiện trên mô hình đã fit và tính mô tả khi có nhiều so sánh.
- Duy trì cách diễn giải khám phá do đã xem thống kê tổng thể và validation, có trùng mẫu giữa các seed, benchmark tổng hợp và thiếu công thức sinh. Dữ liệu địa lý cũ có thêm thông tin đầu vào nên không thể quy khác biệt AUC cho riêng nhãn. Đánh đổi với churn đòi hỏi đánh giá utility cùng bản phát hành nếu được phê duyệt riêng.

B2 chỉ bắt đầu sau quyết định tiếp theo. Tài liệu này không cấp quyền chạy.
