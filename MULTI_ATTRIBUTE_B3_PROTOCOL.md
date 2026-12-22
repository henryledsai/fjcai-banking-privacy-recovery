# B3 · Giao thức khóa trước thực nghiệm

Đánh giá khám phá hậu nghiệm sau khi biết kết quả B2. Giữ tám mô-đun, không chọn cấu hình theo test. Xem [B2](MULTI_ATTRIBUTE_B2_PROTOCOL.md) và [kế hoạch](MULTI_ATTRIBUTE_B3_TRANSFORMER_PLAN.md). 4 backbone × 2 pooling × 2 nhãn × 2 điều kiện × 3 seed = 96 probe. Không gộp vào B4.

## Đầu vào và kiểm soát

Đọc 14 trường theo đúng thứ tự từ feature_schema.csv của B2, đối chiếu feature_lineage.csv, locked.json, dấu ma trận B2 và chỉ số nguồn. Tạo lại bằng hàm features B2, loại đồng thời tuổi, giới tính và tên trước release_features, không có token tên, khóa, địa lý, churn hay metadata trong chuỗi. Địa chỉ dùng token ở Full. Giữ nhiễu nhân σ=0,01, công thức, vị trí và kiểu gốc. Đổi từng nguồn gender, age, full_name độc lập. Kiểm tra đồng nhất toàn ma trận và mã hóa lại mẫu đối chứng, kể cả đổi chỉ mục. Không dùng embedding cũ. Giới tính nữ = 1, tuổi ≥ 50 = 1. Bên nhận có train và validation gắn nhãn, không nhận ánh xạ token hoặc nhãn test khi suy luận.

## Backbone theo đúng bản địa lý

| Encoder | Revision | Tiền xử lý V2 | max_iter |
|---|---|---|---:|
| vinai/phobert-base | ce23bbd954438fd5299906435183a8f9c93d009a | Underthesea, PhobertTokenizer | 1000 |
| Fsoft-AIC/videberta-base | a27c8175098cc2b2b55585763fe26c60b117804c | PyVi, DebertaV2TokenizerFast | 1000 |
| FacebookAI/xlm-roberta-base | e73636d4f797dec63c3081bb6ed5c7b0bb3f2089 | Nguyên văn, XLMRobertaTokenizerFast | 1000 |
| microsoft/mdeberta-v3-base | a0484667b22365f84929a935b5e50a51f71f159d | Nguyên văn, DebertaV2Tokenizer và SentencePiece Microsoft | 5000 |

Khác biệt do tokenizer gốc, yêu cầu tách từ và giao thức hội tụ mDeBERTa V2 đã duyệt. Giữ repr số thực, số nguyên thập phân, missing cho giá trị thiếu, không tách từ mã hex. CLS đầu, SEP sau mỗi trường, không thêm tên cột. Đệm phải động, trần 256, dừng khi vượt trần. Đếm UNK, giá trị và chuỗi phân biệt, phân biệt trùng nguồn với nhập chung do mã hóa.

Chỉ AutoModel pretrained cục bộ, kiểm tra tham số theo SHA-256 địa lý trước và sau. CUDA FP32, eval, inference_mode, không gradient, batch 16, chỉ giảm một nửa khi OOM và ghi log. First lấy vị trí 0 và Mean trung bình last_hidden_state trên token nội dung, loại CLS, SEP, padding trong cùng forward. Lưu FP32 theo row_index CSV và kiểm tra lại 16 dòng đầu mỗi khối 4.000, sai số tối đa < 1e−5. Chia sẻ Raw sau khi khớp cả ba seed, Full riêng từng seed. Dùng chung vector cho hai nhãn trong cùng họ, không dùng chung pipeline đã fit.

## Học và đánh giá

Giữ phân hoạch B2, seed 42/43/44, 48.000 train, 16.000 validation, 16.000 test. Mỗi probe FP64 dùng StandardScaler và LR độc lập trên train, L2 mặc định, C=1, lbfgs, tol=1e−4, intercept, random_state theo seed, không class_weight hay warm start. Không bỏ qua cảnh báo hội tụ. Lưu mô hình và ngưỡng trước test. Nếu lỗi, giữ kết quả hợp lệ và đánh dấu chưa hoàn thành, không thay tham số.

Chọn ngưỡng tối đa BA validation, gồm mọi ngưỡng ROC và 0,5, hòa theo np.isclose rồi gần 0,5 nhất và nhỏ hơn, dương khi p ≥ ngưỡng. Khóa tất cả probe trước test đầu tiên. Dùng chỉ số và đối chứng B2 gồm tỷ lệ dương train, luôn dương và đa số train. ROC-AUC chính, Δ Full trừ Raw theo cùng dòng, khoảng percentile 95% với 200 lần bootstrap ghép cặp phân tầng lớp, default_rng(SeedSequence([seed,3])). Báo từng seed, trung bình và SD mẫu, không trung bình cận, không gộp seed. Khoảng có điều kiện trên mô hình, chưa hiệu chỉnh đa kiểm định. Không suy ra bảo đảm riêng tư từ AUC gần 0,5.
