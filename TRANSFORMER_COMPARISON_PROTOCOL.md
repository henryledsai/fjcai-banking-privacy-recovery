# Giao thức đề xuất cho bốn encoder đóng băng

**Phân tích khám phá hậu nghiệm.** Đề xuất sau khi đã xem kết quả PhoBERT và ViDeBERTa, kể cả test seed 42. Hai giao thức riêng đã khóa vẫn là nguồn mô tả những lần chạy trước. XLM-R và mDeBERTa-v3 mới nằm trong kế hoạch. Cần tập đánh giá chưa xem và đăng ký trước nếu muốn kiểm định xác nhận.

## Câu hỏi và đơn vị so sánh

Trên cùng các dòng ngân hàng, LR học được bao nhiêu tín hiệu TP.HCM từ biểu diễn của mỗi encoder, và ROC-AUC thay đổi thế nào khi áp dụng Full? Đơn vị so sánh là cùng seed, cùng điều kiện và cùng pooling. Báo cả hai pooling. Giữ LR và HGB trên bảng làm đối chứng, PhoBERT fine-tuning trong phụ lục riêng. Loại smoke, sanity và pilot khỏi bảng đủ quy mô.

## Chọn checkpoint trước khi xem kết quả mới

| Encoder | Checkpoint | Tách từ và tokenizer |
|---|---|---|
| PhoBERT | vinai/phobert-base @ ce23bbd954438fd5299906435183a8f9c93d009a | Underthesea và PhobertTokenizer theo V2 |
| ViDeBERTa | Fsoft-AIC/videberta-base @ a27c8175098cc2b2b55585763fe26c60b117804c | PyVi và DebertaV2TokenizerFast theo V2 |
| XLM-R | Ứng viên xlm-roberta-base của FacebookAI | Văn bản tiếng Việt gốc, tokenizer đi kèm |
| mDeBERTa-v3 | Ứng viên mdeberta-v3-base của Microsoft | Văn bản tiếng Việt gốc, tokenizer đi kèm |

Chỉ dùng bản base pretrained đa dụng của nhà phát hành, chưa tinh chỉnh cho tác vụ. Với hai ứng viên mới, khi được phê duyệt, kiểm tra nguồn, giấy phép và khả năng nạp cục bộ. Chốt commit bất biến của bản chính thức tại thời điểm khóa, SHA-256 của trọng số, tokenizer và config, thư viện, chiều ẩn, số tham số và thiết bị trước khi xử lý benchmark. Nếu thiếu tài sản hoặc thay đổi yêu cầu kỹ thuật, dừng và lập phiên bản giao thức mới. Không lựa checkpoint theo điểm số.

## Dữ liệu và biểu diễn

- Dùng DATA_SHA256 trong [protocol.py](protocol.py), 80.000 dòng tổng hợp, 40.148 dương TP.HCM. Lấy nguyên [phân hoạch](runs/final_reconstruction/split_indices.csv) seed 42/43/44 phân tầng địa lý × churn, 48.000/16.000/16.000. Kiểm tra thứ tự, nhãn, số dòng và không giao nhau trong từng seed.
- Dùng release_features để loại cả hai nhãn và khóa định danh. Raw giữ tên, địa chỉ. Full dùng mã nhất quán 128 bit riêng theo trường, băm khóa kèm tên cột rồi loại khóa, nhiễu nhân Gaussian σ = 0,01 theo seed và trường cho balance, monthly_ir, credit_sco, risk_score. Tính lại đặc trưng dẫn xuất. Ánh xạ mã trên benchmark dùng quan hệ bằng nhau và thứ tự xuất hiện, không dùng nhãn.
- Giữ thứ tự 26 giá trị V2, không thêm tên trường. Dùng field_text, số nguyên thập phân, repr cho float, missing khi thiếu, không tách từ các số hoặc mã hex. Mã hóa riêng từng giá trị, tắt tự thêm special token. Một CLS/BOS ở đầu, một SEP/EOS cuối mỗi trường. Ghi ID thật theo tokenizer. So ID với bộ mã hóa tham chiếu, thống kê UNK, độ dài và va chạm. Đệm phải động theo batch, trần 256 kể cả marker. Nếu vượt, dừng trước fit và báo số dòng vượt. Không cắt, bỏ mẫu hoặc đổi ngân sách tùy kiến trúc.

## Trích xuất và học

AutoModel cục bộ, trust_remote_code=False, bỏ head và pooler, đóng băng mọi tham số, eval, inference_mode, FP32 CUDA, batch 16. Từ cùng last_hidden_state lấy First ở vị trí 0 và Mean đều theo subword nội dung, giữ UNK, loại padding và mọi CLS/SEP theo mask. Không chuẩn hóa L2. Lưu FP32 theo row_index, khối 4.000, checksum từng khối. Chỉ dùng lại Raw khi đầu vào và toàn bộ ID có thứ tự giống nhau, cùng backbone và pooling, đã kiểm tra alignment và không fit trên toàn bộ dữ liệu. Tạo Full từng seed.

Mỗi tổ hợp dùng StandardScaler và LR riêng trên train FP64, L2, C=1, lbfgs, intercept, tol=1e-4, max_iter=1000, random_state theo seed, không class_weight hay warm_start. Dừng nếu không hội tụ. Dùng choose_threshold tối đa balanced accuracy validation, thêm 0,5, hòa theo np.isclose rồi ưu tiên gần 0,5 và nhỏ hơn. Khóa cả bốn model hash và ngưỡng trước test. Dự đoán dương nếu p ≥ ngưỡng.

## Chấm điểm và kiểm toán

1. Chính là ROC-AUC test và ΔAUC Full trừ Raw. Báo AP, PR-AUC hình thang, accuracy, precision, recall, F1, BA, TN/FP/FN/TP, Brier, log loss, ngưỡng, SD tổng thể, số xác suất phân biệt, tỷ lệ dự đoán dương. Đối chiếu xác suất hằng bằng tỷ lệ dương train và quy tắc luôn dương. Không dùng F1 đơn lẻ để suy ra khả năng xếp hạng.
2. Mỗi seed và pooling dùng 200 bootstrap ghép cặp phân tầng theo lớp, lấy lại cùng dòng cho Raw và Full, RNG theo seed, phân vị 2,5% và 97,5%. CI điều kiện trên mô hình đã fit. Báo từng seed, trung bình và SD mẫu (ddof=1), số dòng test giao nhau. Không gộp xác suất qua seed, không suy diễn độc lập hay kiểm định kiến trúc bằng CI của ΔAUC.
3. Xác minh checksum trước và sau, vector hữu hạn, phương sai, rank hiệu dụng, RMS đã trừ tâm chia norm trung bình và cosine trên cùng 512 dòng validation. Tính lại 16 dòng đầu mỗi khối, sai số tuyệt đối tối đa < 1e-5. Đối chiếu scaler với train, hội tụ, xác suất, nhãn, ngưỡng, mọi chỉ số và CI từ tệp lưu. Ghi log, thời gian tokenize, forward dùng chung, fit và đỉnh VRAM cấp phát/dự trữ.
4. Khác biệt từ vựng, tách từ, ngôn ngữ tiền huấn luyện, chiều vector, số tham số, độ dài và tỷ trọng subword của từng trường đều có thể tác động. Cùng C chưa bảo đảm mức điều chuẩn tương đương. Seed thay đồng thời phân hoạch, mã và nhiễu. Kết quả chỉ mô tả khả năng suy luận của các probe trên dữ liệu tổng hợp, không xác lập nguyên nhân, bảo đảm riêng tư hay khả năng chống tái định danh.
