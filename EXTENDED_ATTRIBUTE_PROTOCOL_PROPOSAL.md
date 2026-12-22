# B3.1 · Đề xuất giao thức mở rộng, chưa khóa thực nghiệm

## 1. Đối thủ và chính sách phát hành

Bên nhận biết chính sách, có dữ liệu phụ cùng phân phối và nhãn cho train và validation, không có bảng ánh xạ token. Khi suy luận chỉ nhận trường được phép phát hành. Hai điều kiện Raw và Full dùng cùng schema, cùng mẫu và thứ tự cho từng đích. Địa chỉ Raw ở dạng gốc, Full token hóa nhất quán. Giữ vị trí nhiễu, chỉ dẫn xuất từ trường hợp lệ. Không đưa chỉ số dòng, đường dẫn, nhãn hay metadata vào chuỗi.

| Tiêu chí | Chung | Riêng từng đích |
|---|---|---|
| Câu hỏi | Khi đồng thời ẩn cả ba cột, còn tín hiệu nào? | Khi chỉ giữ kín đích trong ba ứng viên, hai cột khác tiết lộ gì? |
| Hiệu lực | Đúng với phát hành tối thiểu | Đúng với phát hành từng phần, cần nêu rõ hai cột khác được biết |
| Công bằng | Cùng đầu vào giữa đích, vẫn khác loại nhãn | Giữ so sánh ghép cặp trong từng đích. Không so trực tiếp độ khó giữa đích |
| Thông tin | Mất tín hiệu quan sát hợp lệ nếu bên nhận thực sự thấy nghề hoặc số dư | Giữ thông tin bổ sung, tăng rủi ro phụ thuộc bộ sinh chưa biết |
| Tái lập | Một schema, 32 ma trận có thể dùng chung | Ba schema, 96 ma trận, kiểm tra riêng từng schema |
| Thời gian và đĩa trống | Khoảng 2,8–6,3 giờ và 16–28 GiB | Khoảng 5,9–11,6 giờ và 33–48 GiB |

**Khuyến nghị phương án riêng** với giả định công bố từng phần nêu trên. Trên train, V giữa nghề và nhóm số dư khoảng 0,596. Ẩn nghề trong thí nghiệm số dư sẽ loại một kênh suy luận thực sự quan sát được theo giả định này. Ưu tiên phương án chung nếu mục tiêu công bố thay đổi sang ẩn đồng thời. Không chạy cả hai rồi chọn theo AUC.

[Thứ tự cột](runs/extended_attribute_b3_1/proposed_feature_sets.csv) kế thừa trực tiếp từ B2. Bộ chung có 10 trường gồm credit_sco, monthly_ir, address, tenure_ye, nums_card, nums_service, active_member, last_active_date, last_transaction_month, created_date. Phương án riêng giữ thứ tự gốc và bổ sung vào đúng vị trí như sau.

| Đích | Trường giữ thêm so với bộ chung | Tổng |
|---|---|---:|
| married | occupation, balance, balance_income_ratio | 13 |
| occupation | balance, married, balance_income_ratio | 13 |
| balance | occupation, married | 12 |

Ở đích số dư, bỏ cả số dư gốc, số dư biến đổi, tỷ số và nguồn không xác minh. Đây là suy luận nhóm số dư từ thuộc tính còn lại. **Không đo trực tiếp nhiễu Gaussian trên balance** và không triển khai khôi phục số dư gốc. Xem [kiểm toán](EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md).

## 2. Định nghĩa nhãn và chỉ số

**Hôn nhân.** Ưu tiên 4 lớp danh nghĩa 0, 1, 2, 3 sau khi xác nhận từ điển hoặc được duyệt nghiên cứu mã ẩn danh. Chỉ chuyển sang nhị phân nếu có tài liệu xác nhận ý nghĩa cả bốn mã, quy tắc ánh xạ đầy đủ và câu hỏi nhị phân được phê duyệt trước pilot. Không dùng ép kiểu Boolean.

**Nghề nghiệp.** Khóa từ điển 10 chuỗi đúng như [kiểm kê](EXTENDED_ATTRIBUTE_FEASIBILITY_REPORT.md) với chỉ số theo thứ tự Unicode tăng dần của chuỗi NFC, giữ ánh xạ hai chiều. Khớp danh sách giữa ba train. Không gộp nghề, không bỏ lớp. Nếu thiếu lớp trong train hoặc có nhãn thật chưa biết ở tập sau, dừng nhánh để xác minh, không tự gán nhóm khác. Danh mục đầu vào lạ được xử lý bởi encoder, khác với nhãn đích lạ.

**Số dư.** Tách nhãn từ cột gốc trước mọi biến đổi. Chọn trung vị train theo seed cho pilot vì mục tiêu là vị trí tương đối trong benchmark lệch phải và chưa có căn cứ tiền tệ. Quy ước lớp dương khi x ≥ median. Khóa số thực đủ độ chính xác rồi áp chung cho validation, test, Raw, Full và mọi mô hình cùng seed. Các seed có thể gán nhãn khác nhau cho cùng một dòng gần ngưỡng. Ghi rõ sự thay đổi này khi báo cáo SD.

| Lựa chọn | Điểm mạnh | Hạn chế và quyết định |
|---|---|---|
| Ngưỡng số cố định trước nghiên cứu | Cùng nghĩa qua seed | Thiếu căn cứ chọn mức có ý nghĩa. Không tự đặt con số |
| Trung vị train | 24.000 mỗi lớp trên ba train, ít nhạy với đuôi | Ngưỡng theo seed. Đề xuất chính |
| Ba nhóm theo phân vị train | Phân biệt thấp, trung bình, cao. Ba train đều có 16.000 mỗi nhóm | Mất thông tin trong nhóm, tăng chi phí đa lớp. Chỉ là lựa chọn thay thế |
| Ngưỡng nghiệp vụ | Diễn giải được nếu xác nhận loại số dư, kỳ, đơn vị và quy tắc | Không có chứng cứ trong dự án. Chưa sử dụng |

Nếu chọn ba nhóm trong giao thức riêng, lấy q1/3 và q2/3 nội suy tuyến tính trên train, Low ≤ q1/3, Medium > q1/3 và ≤ q2/3, High > q2/3. Không tách các giá trị bằng nhau để ép cân bằng. Dừng nếu hai mốc trùng hoặc phát sinh lớp rỗng. Mốc minh họa theo seed trong [bảng phân vị](runs/extended_attribute_b3_1/balance_train.csv). Không dùng AUC để chọn định nghĩa.

### Nhị phân

Primary metric là ROC-AUC. Secondary gồm AP, PR-AUC hình thang, balanced accuracy, precision, recall, F1, accuracy, log loss, Brier và ma trận nhầm lẫn. Ngưỡng xác suất khác ngưỡng tạo nhãn. Chọn ngưỡng xác suất bằng tối đa BA trên validation theo evaluation.choose_threshold, giữ quy tắc hòa gần 0,5 rồi nhỏ hơn. Khóa trước test. Đối chứng xác suất hằng theo tỷ lệ train, đa số và luôn dương.

### Đa lớp

Primary metric là **Macro F1** để mỗi lớp có trọng số bằng nhau. Secondary gồm Weighted F1, Macro Precision, Macro Recall, balanced accuracy (trùng macro recall khi đủ lớp), accuracy, ROC-AUC OvR macro, log loss, từng precision/recall/F1 theo lớp, hỗ trợ từng lớp và ma trận K × K dạng đếm lẫn tỷ lệ theo hàng. Không diễn giải trực tiếp AUC nhị phân và OvR như cùng độ khó. Nếu so sánh cần mô tả riêng mức cải thiện so với đối chứng cùng tác vụ.

Khóa thứ tự lớp toàn cục. Kiểm tra classes_, xác suất hữu hạn, K cột, tổng hàng bằng 1 trong dung sai 10⁻⁶. Dùng argmax, hòa chọn chỉ số nhỏ hơn. Không dùng ngưỡng nhị phân. Với lớp thật có mặt nhưng không được dự đoán, đặt precision và F1 bằng 0 và ghi cảnh báo. Dùng vector tần suất train cho đối chứng xác suất, argmax cho đa số và thêm đối chứng rút lớp theo phân phối train bằng RNG cố định theo seed. Đối chứng dùng chung giữa các điều kiện.

## 3. Tương thích kỹ thuật

- LR và HGB trong [evaluation.py](evaluation.py) hỗ trợ nhãn đa lớp, LR dùng lbfgs với mất mát multinomial và HGB dùng log loss đa lớp. Giữ tiền xử lý train-only, LR 1.000 vòng, HGB 150 vòng, 15 lá, learning rate 0,08, L2=1, không early stopping. Khi married là đầu vào nên giữ kiểu mã số của B2 để so sánh và công khai giả định khoảng cách mã ở LR. Không ngầm chuyển sang one-hot giữa Raw và Full.
- Tái sử dụng StandardScaler và LR riêng cho từng probe. Đóng băng backbone, eval, inference_mode, FP32, First Token và Masked Mean bỏ CLS/SEP/pad trong cùng forward. Không dùng đầu phân loại ngẫu nhiên. Chi tiết theo [giao thức B3](MULTI_ATTRIBUTE_B3_PROTOCOL.md).

| Checkpoint | Revision | Tokenizer | max_iter probe |
|---|---|---|---:|
| vinai/phobert-base | ce23bbd954438fd5299906435183a8f9c93d009a | Underthesea + PhobertTokenizer | 1.000 |
| Fsoft-AIC/videberta-base | a27c8175098cc2b2b55585763fe26c60b117804c | PyVi + DebertaV2TokenizerFast | 1.000 |
| FacebookAI/xlm-roberta-base | e73636d4f797dec63c3081bb6ed5c7b0bb3f2089 | XLMRobertaTokenizerFast | 1.000 |
| microsoft/mdeberta-v3-base | a0484667b22365f84929a935b5e50a51f71f159d | DebertaV2Tokenizer, SentencePiece Microsoft | 5.000 V2 |

Các runner cũ cố định 14 trường, 2 nhãn, 14 SEP, dự đoán cột 1 và TN/FP/FN/TP. Phải tách adapter theo schema, kiểm tra marker, dtype, hash và nhãn, viết nhánh xác suất K cột, metric, bootstrap và kiểm thử mới. Không dùng nguyên b3_probe.py hoặc evaluation.measure cho đa lớp. Giữ trần 256, dừng nếu quá dài, kiểm tra UNK, va chạm, hội tụ và sai lệch theo nhóm. Không dùng embedding địa lý hoặc B3 vì chứa trực tiếp đích mới. B3.1 chỉ kiểm tra mã và dữ liệu, chưa kiểm chứng bằng fit.

## 4. Ghép cặp và suy luận thống kê

Dùng đúng split nguồn và thứ tự dòng cho Raw/Full. Kiểm tra phân phối lớp ngoài train chỉ trong giai đoạn được phép sau khi khóa. Pilot tương lai chỉ validation. Khóa toàn bộ cấu hình, từ điển, ngưỡng, pipeline và phương pháp trước lần chấm test đầu tiên. Không chọn pooling theo test.

Hiệu chính là Full trừ Raw của chỉ số chính tương ứng. Với đa lớp, mỗi lần rút có hoàn lại trong từng lớp thật đúng số mẫu lớp đó, ghép cùng chỉ số cả hai điều kiện, tính Macro F1 với danh sách lớp cố định rồi lấy hiệu. Với nhị phân, áp dụng tương tự cho AUC. RNG cố định theo seed và đích, dùng cùng dãy cho các phương pháp. Nếu tập gốc thiếu lớp, không báo CI đủ K hoặc OvR macro. Ghi NA, dừng kết luận đầy đủ và điều tra. Nếu lần rút thiếu lớp khi gốc đủ lớp, coi là lỗi triển khai, không bỏ lần rút để chọn kết quả.

200 lần và phân vị 2,5–97,5% để tương thích mô tả. Hai đuôi chỉ khoảng 5 mẫu mỗi bên. Báo từng seed, hướng thay đổi, trung bình và SD mẫu. Không trung bình cận, không gộp dòng trùng. Test 42–43, 42–44, 43–44 có 3.205, 3.202, 3.218 dòng chung theo báo cáo B2. Không coi ba seed độc lập. CI có điều kiện trên mô hình đã fit. Với tối đa 90 cặp mới, ưu tiên mô tả và ghi rõ chưa hiệu chỉnh. Nếu cần kiểm định, đăng ký trước họ 90 giả thuyết chính, dùng kiểm định hoán vị ghép cặp phù hợp giả định trao đổi với đủ lượt (ví dụ 50.000), hiệu chỉnh Holm ở mức 0,05, tách chỉ số phụ thăm dò. Không dùng 200 bootstrap để tuyên bố ý nghĩa sau hiệu chỉnh. Cần dữ liệu độc lập cho kết luận xác nhận.
