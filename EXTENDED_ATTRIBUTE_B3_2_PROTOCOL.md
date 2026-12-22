# B3.2 · Giao thức pilot suy luận có kiểm soát

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

Giao thức dùng cho validation, khóa bằng SHA-256 cùng cấu hình và mã trước khi fit. Giữ tám mô-đun. Bên nhận biết chính sách, quan sát các trường hợp lệ còn lại, kể cả hai ứng viên khác, và có train gắn nhãn cùng phân phối. Đích đang xét được giữ kín. Không cấp cho mô hình bảng token, chỉ số dòng, nhãn hay metadata. Không dùng test, không chạy Transformer. Các điểm pilot không thuộc 180 kết quả chính thức.

## Dữ liệu và nhãn

Chỉ CSV tổng hợp đã ghim SHA-256 và split_indices.csv của bản tái dựng. Lọc theo train và validation của từng seed 42, 43, 44 (48.000 và 16.000). Không chia lại. Kiểm tra ID và chỉ số tách biệt. Không đọc giá trị các dòng ngoài hai phần này trong xử lý từng seed. Hash tệp chỉ dùng kiểm tra toàn vẹn. Không gộp dự báo giữa seed.

- married giữ mã 0–3 dưới nhãn Class 0, Class 1, Class 2, Class 3. Không có xác nhận nghĩa nghiệp vụ hay thứ tự mức.
- occupation giữ đúng 10 chuỗi NFC, mã hóa theo thứ tự Unicode tăng dần trên train, đối chiếu từ điển B3.1. Không gộp hoặc loại lớp.
- balance dùng trung vị Raw train từng seed. Class 0 dưới trung vị, Class 1 từ trung vị trở lên. Cố định cùng nhãn cho cả hai điều kiện và cả hai nhánh. Không gán đơn vị tiền tệ.

## Đầu vào và kiểm soát

Đọc các dòng specific theo position từ [B3.1](runs/extended_attribute_b3_1/proposed_feature_sets.csv), đối chiếu [lineage](runs/extended_attribute_b3_1/feature_lineage.csv) và thứ tự B2. Giữ 13 trường cho married, 13 cho occupation, 12 cho balance. Nhánh phụ chỉ bỏ thêm monthly_ir, còn 11 trường. Cả hai nhánh balance bỏ số dư gốc, số dư nhiễu và balance_income_ratio. Không đo khả năng khôi phục số dư hoặc tác dụng nhiễu trực tiếp lên số dư.

Tách đích trước release_features. Với nguồn số bắt buộc đã loại, dùng hằng 0 kỹ thuật, không xuất cột đệm hoặc tỷ số. Giữ nguyên chỉ số trong DIRECT, NOISE, nhiễu nhân σ=0,01 và thứ tự CSV. Dành chỗ trống cho vị trí ngoài phạm vi để giữ dãy RNG, không đưa dòng đệm vào tiền xử lý hay mô hình. Full cấp token 128 bit cho address từ train theo thứ tự CSV, dùng lại cho validation. Dừng nếu địa chỉ chưa có trong ánh xạ. Raw để nguyên địa chỉ. Kiểm tra thay đổi từng nguồn nhãn, tỷ số, tính bất biến của các cột chung và hash văn bản giá trị V2 trước tokenizer. Không dùng token tên hay embedding.

## Mô hình, chỉ số và đối chứng

36 lượt chính và 12 lượt phụ = 4 thiết kế × 2 mô hình × Raw/Full × 3 seed. Sử dụng nguyên evaluation.make_model. Chỉ fit train. Điền trung vị, StandardScaler cho số, mode cho danh mục, min_frequency=20, max_categories=128. LR one-hot, LBFGS, C=1, L2 mặc định, tol=1e−4, tối đa 1.000 vòng. HGB ordinal với danh mục lạ thành NaN, danh mục native, 150 vòng, 15 lá, learning rate=0,08, L2=1, không early stopping. random_state theo seed, không trọng số lớp, một luồng. Khi là đầu vào, married vẫn là số theo B2.

Đa lớp dùng xác suất K cột theo classes_, argmax, hòa chọn mã nhỏ nhất, không ngưỡng. Chính là Macro F1 trên toàn bộ K lớp. Phụ gồm accuracy, BA, macro precision/recall, weighted F1, ROC-AUC OvR macro, log loss, ma trận nhầm lẫn, precision/recall/F1 từng lớp và support. Quy ước zero_division=0. Không tự bỏ lớp không được dự đoán.

Nhị phân dùng ROC-AUC chính. Phụ gồm accuracy, BA, precision, recall, F1, AP, PR-AUC hình thang, Brier, log loss, ma trận nhầm lẫn và SD xác suất lớp dương (ddof=0). Chọn ngưỡng riêng cho từng lượt trên validation theo evaluation.choose_threshold của B2, tối đa BA trên ngưỡng ROC và 0,5, hòa theo np.isclose, chọn gần 0,5 rồi nhỏ hơn. Dương khi p ≥ ngưỡng. Các điểm phụ thuộc ngưỡng là chẩn đoán nội bộ.

Đối chứng theo train dùng lớp đa số, vector tỷ lệ train và rút ngẫu nhiên theo tỷ lệ train với default_rng(SeedSequence([seed, thứ tự đích 0/1/2])). Đa số hòa chọn mã nhỏ nhất. Đối chứng cứng xuất one-hot, prior dùng argmax đa lớp hoặc ≥0,5 nhị phân. Dùng chung theo seed và đích. Chỉ diễn giải log loss xác suất cho prior và mô hình.

Tính trung bình, SD mẫu (ddof=1) của ba seed. Hiệu chính Full − Raw theo cùng dòng. Đối chứng thăm dò balance dùng AUC có monthly_ir trừ AUC bỏ monthly_ir, ghép cùng seed, mô hình, điều kiện. Không gộp vào ma trận chính. Không suy diễn nhân quả. Kiểm thử bootstrap trên dữ liệu giả lập nhỏ, không tính CI kết quả pilot hoặc test.

## Dừng và kiểm toán

Dừng nhánh liên quan nếu phát hiện rò rỉ trực tiếp, bằng chứng monthly_ir được tính từ balance gây lộ đích, sai schema, lệch dòng hoặc nhãn, lớp thiếu/lạ, lỗi bộ giải, ConvergenceWarning, xác suất không hữu hạn, ngoài [0,1] hoặc sai tổng hàng trên 10⁻⁶. Dừng toàn bộ nếu sai dấu vân tay nguồn. Không đổi solver, giới hạn vòng, tham số, lớp hoặc ngưỡng nhãn sau khi xem validation. Lưu pipeline, hash, xác suất và tính lại chỉ số, ngưỡng, thứ tự lớp và kiểm tra độc lập. Chỉ xem xét tái sử dụng sau kiểm tra nguồn và phê duyệt mới.
