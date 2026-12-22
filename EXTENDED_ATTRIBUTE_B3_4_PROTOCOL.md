# B3.4 · Giao thức chính thức trước fit probe

A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation

Giữ tám mô-đun. Dùng ba schema và phân hoạch [B3.3](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md), tokenizer và cấu hình [B3](MULTI_ATTRIBUTE_B3_PROTOCOL.md) cùng [ngoại lệ V2](MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md). Thiết kế thăm dò sau khi đã xem điểm bảng. Không chọn cấu hình theo test.

## Ma trận và dữ liệu

144 probe = 3 đích × 4 họ × First/Mean × 42/43/44 × Raw/Full. Không thêm ablation. CSV gốc 80.000 × 26, row_index gốc, 48.000 train, 16.000 validation, 16.000 test mỗi seed. Khóa hash nguồn, trường theo vị trí, ánh xạ lớp và vector nhãn trong [hồ sơ máy đọc](runs/extended_attribute_b3_4/locked_protocol.json). Bên nhận thấy hai ứng viên khác. Giữ [thứ tự B3.2](runs/extended_attribute_b3_2/feature_sets.csv) nhánh primary. Kiểm chứng hai lần dựng train + validation và train + test khớp từng giá trị trước khi mã hóa. Đối chiếu nhãn B3.3 độc lập với smoke. Bỏ tên, tuổi, giới tính, khóa, địa lý, churn và đích trước tạo đặc trưng. Địa chỉ Full cấp token trên train, giữ vị trí nhiễu nhân σ=0,01. Đổi nguồn đích không đổi ma trận. Không cung cấp metadata, số dòng, tên cột cho encoder.

- married dùng 13 trường, mã danh nghĩa 0–3 không diễn giải.
- occupation dùng 13 trường, 10 chuỗi NFC tăng dần Unicode theo train. Không gộp.
- balance dùng 12 trường, loại balance và balance_income_ratio, giữ monthly_ir. Dương khi số dư gốc ≥ trung vị Raw train đã khóa 30.984.223 / 30.902.758 / 30.760.456,5. Thứ tự 0, 1.

## Mã hóa đóng băng

| Checkpoint | Revision | Tiền xử lý |
|---|---|---|
| vinai/phobert-base | ce23bbd954438fd5299906435183a8f9c93d009a | Underthesea, PhobertTokenizer |
| Fsoft-AIC/videberta-base | a27c8175098cc2b2b55585763fe26c60b117804c | PyVi, DebertaV2TokenizerFast, giữ regex B3, so ID tokenizer.json |
| FacebookAI/xlm-roberta-base | e73636d4f797dec63c3081bb6ed5c7b0bb3f2089 | Nguyên văn, XLMRobertaTokenizerFast, kiểm tra metadata và ID trực tiếp |
| microsoft/mdeberta-v3-base | a0484667b22365f84929a935b5e50a51f71f159d | Nguyên văn, DebertaV2Tokenizer chậm, đối chiếu SentencePiece |

V2 field_text, repr số thực, số nguyên thập phân, missing, không tách mã hex. CLS đầu, một SEP sau mỗi trường, không thêm marker tự động. Đệm phải động, giới hạn 256 không cắt. Ghi chiều dài, UNK, nhập chung. mDeBERTa dừng khi UNK hoặc va chạm. Raw dùng chung trong một họ và đích khi cùng schema, giá trị, hash serialization, row_index, adapter tất định, tokenizer, checkpoint và cùng một luồng ID. Full riêng theo seed. Không tái dùng vector cũ.

CUDA FP32, AutoModel cục bộ bỏ head và pooler, eval, không gradient, inference_mode, SHA-256 trước/sau. Batch 16, chỉ chia đôi khi OOM và ghi nhận. Cùng last_hidden_state dùng vị trí 0 và trung bình subword theo attention mask bỏ CLS, SEP, padding, giữ UNK. Không chuẩn hóa L2. Mỗi ma trận 80.000 × 768 FP32, 20 khối 4.000. Lặp 16 dòng đầu mỗi khối sai lệch tuyệt đối <10⁻⁵. Smoke từng schema Raw/Full seed 42 trên 256 dòng train, 192 fit thử và 64 kiểm tra hình dạng. So pooled có và không đệm với atol và rtol 10⁻⁴, XLM-R kiểm tra cả hidden. mDeBERTa giữ điều kiện L2 tương đối <10⁻⁴, thay nội dung đệm không đổi vị trí thật, kiểm chứng CPU FP64 <10⁻⁷. Không dùng smoke làm kết quả.

## Probe và đánh giá

Từng pipeline FP64 độc lập, StandardScaler trừ trung bình và chia SD, LogisticRegression L2, lbfgs C=1 tol=10⁻⁴, intercept, random_state theo seed, không class_weight hoặc warm_start. 1.000 vòng, riêng mDeBERTa 5.000. Bốn luồng. Chỉ fit train. Dừng riêng lượt không hội tụ, lưu chứng cứ. Kiểm tra lại validation và khóa hash pipeline, thứ tự lớp và ngưỡng trước test. Không thay cấu hình giữa backbone.

Đa lớp dùng argmax, hòa mã đầu, Macro F1 đủ lớp, chia 0 trả 0. Phụ gồm weighted F1, accuracy, BA, macro precision/recall, OvR AUC macro, log loss. Nhị phân ROC-AUC chính, dương khi p1 ≥ ngưỡng tối đa BA validation theo evaluation.choose_threshold (ROC và 0,5, hòa isclose chọn gần 0,5 rồi nhỏ hơn). Phụ gồm accuracy, BA, precision, recall, F1, AP, PR-AUC hình thang, Brier, log loss, tỷ lệ dương và phân phối xác suất. Lưu ma trận, precision/recall/F1/AUC từng lớp, support, tỷ lệ dự đoán và phương sai. Cờ collapse khi chỉ chọn một lớp, không loại theo điểm. Ba baseline train theo B3.3 gồm đa số, prior và random prior với default_rng([seed, thứ tự đích 0/1/2]).

72 hiệu Full − Raw theo chỉ số chính, thêm 48 hiệu OvR macro. Theo [kế hoạch](EXTENDED_ATTRIBUTE_STATISTICAL_PLAN.md) và B3.3, dùng 2.000 lần bootstrap phân tầng nhãn thật, default_rng(SeedSequence([seed,3])), rút có hoàn lại đủ từng lớp theo mã tăng, cùng chỉ số cho hai vế. Không fit lại hay đổi ngưỡng. Phân vị tuyến tính 2,5% và 97,5%. Kiểm tra độc lập bằng thứ hạng và cộng dồn trọng số, sai số chỉ số và CI ≤10⁻¹², xác suất trong miền, tổng sai ≤10⁻⁶. Trung bình và SD mẫu qua ba seed có giao nhau, không gộp dòng hoặc trung bình cận. CI mô tả có điều kiện trên mô hình đã fit, không hiệu chỉnh đa so sánh, không kiểm định xác nhận, không suy ra tương đương hay bảo đảm riêng tư.

## Vận hành

Chạy tuần tự từng họ trong tiến trình riêng. Theo dõi tài nguyên, ngừng nếu đĩa dưới 4 GiB, tạm chờ khi RAM dưới 0,45 GiB, VRAM dưới 128 MiB hoặc GPU từ 86°C ở biên khối, dừng nếu kéo dài. Không sửa nguồn điện hoặc bảo vệ máy. Khóa độc quyền, ghi nguyên tử, tiếp tục khối đã xác minh SHA-256. Sai nguồn, sai nhãn, rò rỉ, checkpoint, token, mask, kích thước, hội tụ hoặc xác suất không hợp lệ phải được lưu và dừng phần liên quan. Không tự thay đổi giao thức. Không công nhận lượt lỗi. B4 cần phê duyệt riêng.
