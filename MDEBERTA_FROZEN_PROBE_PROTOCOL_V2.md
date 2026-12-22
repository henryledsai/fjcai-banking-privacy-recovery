# mDeBERTa-v3 Base đóng băng • Giao thức V2 cho 42, 43, 44

**Sửa đổi được phê duyệt trước dự đoán validation và test mDeBERTa.** Lượt First Raw seed 42 dừng vì lbfgs hết 1.000 vòng theo [bản ban đầu](MDEBERTA_FROZEN_PROBE_PROTOCOL.md). Chỉ tăng giới hạn lên 5.000 cho cả 12 probe mDeBERTa, không warm start, không thay tol, C hay các điều kiện khác. Ba encoder cũ giữ giới hạn 1.000. Đây là ngoại lệ có ghi nhận khi so sánh. Giữ toàn bộ embedding seed 42 sau xác minh checksum và alignment. Dùng config_v2.json, manifest_v2.json, locked_v2.json của prepare và locked.json của từng seed.

Giao thức chung [so sánh encoder](TRANSFORMER_COMPARISON_PROTOCOL.md) có nguồn gốc khám phá hậu nghiệm sau PhoBERT và ViDeBERTa, bổ sung mDeBERTa sau khi xem kết quả XLM-R. Khóa phiên bản mDeBERTa-v3 trước khi fit và quan sát test mDeBERTa-v3. Không điều chỉnh theo test, kể cả khi điểm thấp. Chỉ chạy khi tokenization cả ba seed và smoke inference đạt. Không triển khai thêm encoder.

## Đầu vào

Dùng DATA_SHA256 trong protocol.py, nhãn địa lý TP.HCM, 80.000 dòng tổng hợp theo row_index, loại cả hai nhãn và mọi khóa định danh. Giữ nguyên 26 trường của release_features, mã 128 bit nhất quán theo trường, băm rồi loại khóa, nhiễu nhân Gaussian σ=0,01 theo seed và trường, tính lại đặc trưng. Dùng đúng thứ tự 48.000/16.000/16.000 dòng train/validation/test của từng seed trong runs/final_reconstruction/split_indices.csv. Không học biến đổi từ validation hoặc test.

Dùng [microsoft/mdeberta-v3-base](https://huggingface.co/microsoft/mdeberta-v3-base/tree/a0484667b22365f84929a935b5e50a51f71f159d), revision a0484667b22365f84929a935b5e50a51f71f159d, pytorch_model.bin (weights_only=True) và spm.model cùng revision, không mã từ xa. AutoTokenizer use_fast=False, DebertaV2Tokenizer với SentencePiece gốc, không đổi chữ hoa/thường, không tách dấu câu, V2 field_text, văn bản nguyên bản không tách từ, repr cho float, số nguyên thập phân, missing cho ô thiếu, không thêm tên trường. Một CLS đầu chuỗi và một SEP sau mỗi giá trị mã hóa riêng. Không thêm marker tự động. Đối chiếu SentencePiece gốc, số giá trị phân biệt, UNK và trần 256, không cắt. Nếu có va chạm, UNK hoặc vượt trần, dừng để đánh giá.

## Encoder và đầu phân loại

AutoModel không pooler hay head, kiểm tra trọng số gốc và SHA-256 trước/sau. Đóng băng, eval, inference_mode FP32 CUDA, batch 16, padding phải động. Chỉ giảm batch nếu OOM trước chấm test, ghi rõ thay đổi. Cùng last_hidden_state lấy First ở vị trí 0 và Mean trung bình đều subword còn lại theo mask loại CLS, mọi SEP và padding. Không chuẩn hóa L2. Lưu FP32, khối 4.000 theo row_index gốc, SHA-256 từng khối. Chỉ dùng lại Raw nếu giá trị, ID, offset, cấu hình, checkpoint và mapping khớp. Full riêng mỗi seed. Thống kê phân tán không tham gia fit.

Mỗi seed bốn pipeline StandardScaler và LogisticRegression FP64 trên train riêng, L2 C=1, lbfgs, max_iter=5000, tol=1e−4, intercept, random_state theo seed, không class_weight, không warm start. Dừng nếu không hội tụ. Chọn ngưỡng tối đa BA validation bằng evaluation.choose_threshold, thêm 0,5, hòa theo np.isclose thì gần 0,5 rồi nhỏ hơn. Khóa hash và ngưỡng cả bốn trước dự đoán test. Dương khi p ≥ ngưỡng.

## Đo lường và kiểm toán

Chính là ROC-AUC và ΔAUC Full trừ Raw. Báo accuracy, precision, recall, F1, BA, AP, PR-AUC hình thang, ma trận nhầm lẫn, Brier, log loss, SD tổng thể, số xác suất phân biệt và tỷ lệ dương. So với p bằng tỷ lệ train và p=1 ở ngưỡng 0,5. Khảo sát độ nhạy trên validation ở 101 ngưỡng cách đều 0–1, không thay ngưỡng đã khóa. Đánh giá RMS đã trừ tâm chia norm trung bình, rank hiệu dụng, cosine và phân tán trên 512 mẫu validation đầu. Kiểm tra hữu hạn, vector phân biệt, checksum, alignment 16 dòng đầu mỗi khối (sai lệch tuyệt đối <1e−5), scaler, vòng lặp, nhãn, dự báo, ngưỡng, chỉ số và CI.

Bootstrap phân tầng theo lớp, lấy lại ghép cặp trên cùng test mỗi seed và pooling, RNG theo seed, 200 lần, phân vị 2,5% và 97,5%. So sánh mô tả LR, HGB và hai pooling cho PhoBERT, ViDeBERTa, XLM-R, mDeBERTa-v3. Báo từng seed, mean và SD mẫu ddof=1. Không gộp các dự đoán trùng, không coi seed độc lập, không chọn mô hình theo test. Không đưa fine-tuning và smoke vào bảng chính.

## Biên bản trước fit

Kiểm tra ban đầu trên mọi phần tử hidden state FP32 vượt dung sai khi đổi kích thước batch. Trước fit, kiểm tra bổ sung xác nhận mask bất biến khi đổi nội dung vùng đệm, sai số đối chứng FP64 <1e−7, sai số L2 tương đối FP32 <1e−4, hai vector pooled đạt atol và rtol 1e−4. Chấp nhận cho tác vụ dùng hai vector này. Không thay đổi tiêu chí alignment khi chạy cùng batch, precision, padding hay pooling.
