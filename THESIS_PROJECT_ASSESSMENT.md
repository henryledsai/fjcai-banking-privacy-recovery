# Đánh giá dự án tái dựng pipeline bảo vệ quyền riêng tư dữ liệu ngân hàng

**Nhận định chung.** Dự án là nền tảng tốt cho đồ án thực nghiệm về **đánh giá khả năng suy luận thuộc tính sau biến đổi dữ liệu**. Điểm mạnh là có thể lần từ một kết quả trung bình về xác suất, ngưỡng và dòng dữ liệu của từng lần huấn luyện. Điểm cần bảo vệ trước hội đồng là vì sao AUC gần số bài báo nhưng quyết định phân lớp có thể khác nhiều. Kết quả hiện tại chưa chứng minh dữ liệu đã được ẩn danh an toàn. [Bài báo, mục III.A và V.E][paper] · [Báo cáo cuối, Kiểm tra lượt chạy và Giới hạn diễn giải][final].

**Phạm vi và nguồn.** “Bài báo” trong tài liệu này là bản thảo FJCAI 2027 *A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*, tệp [FINAL_NCKH_FJCAI2027.docx][paper] do người dùng cung cấp. Tên bản đính kèm khác hậu tố (2) trong [README.md, phần mở đầu][readme]. Số đối chiếu lấy từ đúng Bảng IV–VIII của bản đính kèm, có [bảng trích từ DOCX][docx]. “Bản dựng” luôn chỉ [runs/final_reconstruction/][run]. Các nhận định về độ phù hợp làm đồ án là đánh giá chuyên môn dựa trên phạm vi này.

## 1. Tóm tắt dự án

Một bản ghi đã bỏ khóa định danh vẫn có thể tiết lộ nơi cư trú thông qua tương quan giữa những trường còn lại. Dự án đặt người đánh giá vào vai bên nhận dữ liệu biết quy tắc biến đổi, có dữ liệu phụ trợ gắn nhãn từ cùng benchmark, nhưng không được dùng bảng ánh xạ token hay nhãn test để học và chọn ngưỡng. Đích riêng tư là phân biệt TP. Hồ Chí Minh với các địa phương khác. Đích hữu dụng là phân loại khách hàng rời bỏ dịch vụ trên hồ sơ đã quan sát. [Bài báo, I, III.A, Bảng I và V.D][paper] · [AGENTS.md, phạm vi nghiên cứu][agents].

| Câu hỏi nghiên cứu đề xuất | Đại lượng và đối chứng | Kết luận có thể kiểm tra |
|---|---|---|
| Q1. Full làm thay đổi khả năng suy luận địa lý bao nhiêu? | ΔAUC = AUC Full − AUC Raw trên cùng dòng test theo mô hình và seed, cùng khoảng bootstrap ghép cặp | Mức thay đổi và độ bất định trong phạm vi hai mô hình |
| Q2. Thành phần nào làm thay đổi đầu vào hoặc dự đoán? | Raw với xóa định danh, Raw với token, Raw với nhiễu, token với Full, nhiễu với Full. Đối chiếu các cặp đầu vào trùng nhau | Tách tác động của việc xóa trường, giữ quan hệ bằng nhau và thêm nhiễu |
| Q3. Khả năng phân loại churn hồi cứu được giữ lại đến đâu? | So Raw và Full theo ROC-AUC, AP, F1 trên tác vụ churn riêng | Phân biệt chất lượng xếp hạng với quyết định tại ngưỡng đã chọn |

Mục tiêu của đồ án có thể là tái dựng phương pháp, kiểm toán khả năng lặp lại và giải thích sai khác. Thiết kế tám mô-đun, mô hình đe dọa và đối chứng xuất phát từ bài báo. Phần việc có thể chứng minh ở dự án là triển khai lại, lưu thêm xác suất validation, kiểm tra ngưỡng và công khai điều chưa phục hồi. Cần xác định riêng phần việc cá nhân trước khi nhận đây là đóng góp của sinh viên. [Bài báo, cuối mục I và III.B.8][paper] · [main.py, run][main] · [audit.py, audit_validation][audit] · [RECOVERY.md, Bằng chứng đã có][recovery].

## 2. Pipeline đã triển khai

**Luồng dữ liệu.** CSV → kiểm tra và tách hai nhãn → tạo chỉ số dòng theo seed → tạo biểu diễn theo điều kiện → fit tiền xử lý và mô hình trên train → chọn ngưỡng bằng validation → chấm test với ngưỡng cố định → tổng hợp và kiểm toán. Các chỉ số dòng dùng chung cho mọi điều kiện. Mô-đun là trách nhiệm xử lý, không đòi hỏi tám chương trình độc lập. [Bài báo, Hình 1–2][paper] · [README.md, Giao thức và vị trí mã][readme] · [main.py, run][main].

| Mô-đun theo III.B | Thao tác và điểm kiểm soát | Mã nguồn |
|---|---|---|
| 1. Tiếp nhận | Xác minh SHA-256 của CSV ghim, cột bắt buộc, tính duy nhất và đầy đủ của ID, tính hợp lệ của nhãn | [protocol.py, fetch_data và load_data][protocol] |
| 2. Nhận diện thông tin cá nhân | Dùng danh sách cột. Tách origin_province và exit khỏi cả hai tác vụ. Tên và địa chỉ là định danh trực tiếp có trong CSV | [protocol.py, DIRECT, LABELS và release_features][protocol] |
| 3. Token hóa | Mỗi giá trị khác nhau nhận token ngẫu nhiên 128 bit riêng theo cột, kiểm tra va chạm, bảo toàn trùng lặp và giá trị thiếu | [protocol.py, tokenize][protocol] |
| 4. Băm và loại khóa | Băm khóa bằng SHA-256 có tiền tố cột khi điều kiện yêu cầu, loại khóa và digest trước khi học trong mọi điều kiện | [protocol.py, IDENTITY và release_features][protocol] |
| 5. Nhiễu số | Với balance, monthly_ir, credit_sco, risk_score, tính x′ = x(1 + ε), ε Gaussian độc lập có trung bình 0 và σ = 0,01. Từng trường dùng bộ sinh riêng, không cắt giá trị | [Bài báo, III.B.5, công thức (1), Bảng III][paper] · [protocol.py, NOISE][protocol] |
| 6. Tạo đặc trưng | Ngày sang số ngày từ epoch. Tính balance/(monthly_ir + 1), 0,4 × engagement_score + 0,4 × credit_sco + 0,2 × tenure_ye và risk_score/(credit_sco + 1) sau biến đổi. Fit tiền xử lý trên train | [protocol.py, release_features][protocol] · [evaluation.py, make_model][eval] |
| 7. Đánh giá | Huấn luyện riêng cho từng tác vụ, mô hình và biểu diễn. Tối đa hóa balanced accuracy trên validation, ưu tiên ngưỡng gần 0,5 khi hòa. Dùng nhãn test sau khi khóa ngưỡng | [main.py, run][main] · [evaluation.py, choose_threshold và measure][eval] |
| 8. Báo cáo | Lưu cấu hình, chỉ số dòng, xác suất, số đếm, chỉ số, khoảng tin cậy và hình. Đọc bảng công bố để so sánh sau đánh giá | [report.py, compare và plot][report] · [audit.py, audit][audit] |

**Hai họ mô hình.** Hồi quy logistic (LR) dùng one-hot, C = 1, LBFGS, tối đa 1.000 vòng. Histogram Gradient Boosting (HGB) dùng mã thứ tự và khai báo đặc trưng danh mục gốc, 150 vòng, tốc độ học 0,08, tối đa 15 lá, L2 = 1, tắt dừng sớm. Cả hai điền trung vị và chuẩn hóa biến số, điền giá trị phổ biến nhất cho danh mục, ngưỡng tần suất 20 và tối đa 128 nhóm. Cấu hình cố định giúp so sánh mô hình tuyến tính với mô hình cây trong cùng giao thức. [Bài báo, IV.D][paper] · [evaluation.py, make_model][eval].

## 3. Thiết kế và kết quả thực nghiệm

### 3.1. Dữ liệu và đơn vị so sánh

[Bộ dữ liệu tổng hợp](data/vietnam_bank_churn_2025.csv) có 80.000 dòng và 26 cột, 5.100 tên, 16 địa chỉ khác nhau, không có ô thiếu hay dòng trùng hoàn toàn. Nhãn địa lý có 40.148 dương tính (50,185%), churn có 14.400 (18%). Tỷ lệ này là mốc tham khảo khi đọc precision, đặc biệt với churn. [Bài báo, IV.A, Bảng II và IV.E][paper] · [Giao thức, phần 1][rp] · [run.json, dataset_sha256][config].

Mỗi seed 42, 43, 44 có 48.000/16.000/16.000 dòng train/validation/test, ID không giao nhau trong một seed. Ba seed có thể dùng lại khách hàng. [split_indices.csv][split] có 240.000 dòng phân bổ, không phải 240.000 khách hàng. Có 5 × 2 × 2 × 3 = **60 lượt fit** và 9 × 2 × 2 × 3 = **108 dòng chỉ số**. Mỗi tệp [validation][val] và [test][test] có 960.000 dòng, tương ứng 60 × 16.000. Khóa ghép là task, model, seed, fit_condition và row_index. [Bài báo, IV.B–C][paper] · [metrics.csv][metrics] · [Báo cáo cuối, Kiểm tra lượt chạy][final].

### 3.2. Chín điều kiện và các đối chứng

ROC-AUC test trung bình ba seed dưới đây được làm tròn đến sáu chữ số. Raw vẫn loại nhãn và khóa ID. Các dòng ghi “dùng lại” có đầu vào được kiểm tra bằng nhau trước khi dùng chung dự đoán. [protocol.py, CONDITIONS][protocol] · [main.py, run][main] · [summary.csv, roc_auc_mean][summary] · [Hình 5 tái dựng](runs/final_reconstruction/figures/geography_ablations.png).

| Điều kiện | Ý nghĩa | Địa lý LR | Địa lý HGB | Churn LR | Churn HGB |
|---|---|---:|---:|---:|---:|
| raw | Giữ tên, địa chỉ | 0,580110 | 0,586771 | 0,855032 | 0,853359 |
| identifier-deletion | Xóa tên, địa chỉ | 0,580366 | 0,585349 | 0,855325 | 0,853796 |
| token-only | Thay tên, địa chỉ bằng token | 0,580110 | 0,586771 | 0,855028 | 0,853359 |
| hash-only | Dùng lại raw | 0,580110 | 0,586771 | 0,855032 | 0,853359 |
| noise-only | Nhiễu bốn trường | 0,579846 | 0,586649 | 0,854829 | 0,853396 |
| full | Token, băm, nhiễu | 0,579846 | 0,586649 | 0,854829 | 0,853396 |
| no-token | Dùng lại noise-only | 0,579846 | 0,586649 | 0,854829 | 0,853396 |
| no-hash | Dùng lại full | 0,579846 | 0,586649 | 0,854829 | 0,853396 |
| no-noise | Dùng lại token-only | 0,580110 | 0,586771 | 0,855028 | 0,853359 |

Hai số cùng hiển thị sau làm tròn chưa đủ chứng minh hai bộ xác suất giống nhau. Ví dụ LR địa lý có cùng AUC hiển thị cho raw và token-only nhưng hai biểu diễn được fit riêng. Ngược lại, hash-only và raw cùng đầu vào do digest bị loại, nên việc trùng chỉ số đã được quyết định bởi thiết kế. [Bài báo, IV.C và V.C][paper] · [tests/test_protocol.py, test_release_equivalences_and_derived_features][tests].

### 3.3. Kết quả chính và cách đọc

ROC-AUC đo khả năng xếp hạng. AP là average precision, khác diện tích hình thang dưới đường precision–recall (PR-AUC). Precision, recall, F1 và BA phụ thuộc ngưỡng. BA là trung bình độ nhạy và độ đặc hiệu. Báo cáo lấy trung bình theo seed và SD mẫu, không gộp ba tập test thành một tập độc lập. [Bài báo, IV.E][paper] · [evaluation.py, measure][eval] · [Hình 3 ROC](runs/final_reconstruction/figures/geography_roc.png) và [Hình 4 PR](runs/final_reconstruction/figures/geography_pr.png) chỉ minh họa seed 42.

| Tác vụ và mô hình | Bài báo Raw → Full | Bản dựng Raw → Full | ΔAUC bản dựng | Full dựng trừ Full in trong bài |
|---|---:|---:|---:|---:|
| Địa lý LR | 0,5801 → 0,5795 | 0,580110 → 0,579846 | −0,000264 | +0,000346 |
| Địa lý HGB | 0,5868 → 0,5863 | 0,586771 → 0,586649 | −0,000122 | +0,000349 |
| Churn LR | 0,8550 → 0,8550 | 0,855032 → 0,854829 | −0,000204 | −0,000171 |
| Churn HGB | 0,8534 → 0,8531 | 0,853359 → 0,853396 | +0,000037 | +0,000296 |

Nguồn là [Bảng IV và VIII][paper], [summary.csv][summary], [paper_comparison.csv, roc_auc_mean][compare] và [Hình 6 churn](runs/final_reconstruction/figures/churn_utility.png). Tính hiệu trước khi làm tròn. Cột cuối dùng giá trị bài báo đã in, không có AUC gốc ở độ chính xác đầy đủ.

**Trả lời Q1 và Q3.** Full chỉ làm giảm nhẹ AUC địa lý trung bình, còn AUC churn thay đổi dưới 0,00021 về trị tuyệt đối ở cả hai mô hình trong bản dựng. HGB churn thậm chí đổi chiều so với bài dù độ lớn rất nhỏ. Vì vậy, nhận định phù hợp là khả năng xếp hạng churn quan sát được ít thay đổi. Không đủ căn cứ để khẳng định mọi chỉ số hữu dụng đều được bảo toàn. [Bảng VIII][paper] · [Đối chiếu sau huấn luyện][final].

## 4. Trạng thái dự án và độ mạnh của bằng chứng

| Trạng thái | Bằng chứng và cách diễn giải |
|---|---|
| **Đã có bằng chứng thực thi** | [Báo cáo cuối, Kiểm tra lượt chạy][final] ghi nhận 9/9 kiểm thử, 60 fit, 108 dòng chỉ số, 36 dòng tổng hợp và 6 khoảng bootstrap. [tests/test_protocol.py][tests] kiểm tra loại nhãn, phân hoạch, token, danh mục chưa gặp, chỉ số và trường hợp dự đoán trùng. [desktop.py](desktop.py) điều phối các bước dòng lệnh. Lượt cuối gọi từng bước để đặt tên thư mục. |
| **Có thể kiểm toán lại** | [audit.py, audit và audit_validation][audit] kiểm tra khóa fit, thứ tự dòng, tính lại ngưỡng và chỉ số. [validation_threshold_diagnostics.csv][vd] tóm tắt 24 tổ hợp Raw/Full của hai tác vụ. [threshold_diagnostics.csv][td] kiểm tra 12 tổ hợp địa lý. Đây là bằng chứng nhất quán nội bộ. |
| **Được mô tả hoặc đề xuất** | [Bài báo, VI][paper] và [AGENTS.md][agents] xếp PhoBERT, ViDeBERTa, XLM-R, mDeBERTa-v3 và khảo sát cường độ nhiễu vào hướng sau. Hồ sơ hiện tại không có kết quả chạy các mô hình đó. XGBoost thuộc phiên bản cũ theo [RECOVERY.md, Bằng chứng đã có][recovery]. |
| **Chưa kiểm chứng** | Không có mã, chỉ số phân hoạch hay xác suất gốc để xác minh từng dòng. Việc khớp dấu vân tay CSV của gói chỉ xác nhận dữ liệu dùng trong bản dựng. Chưa đánh giá liên kết danh tính, dữ liệu ngân hàng thật, vận hành sản xuất hay hiệu quả dự báo churn tương lai. [Giao thức, phần 2–3][rp] · [Bài báo, III.C và V.E][paper]. |

**Quy tắc xử lý nguồn khác nhau.** [README.md, Kết quả phục hồi mới nhất][readme] ghi cả sáu ngưỡng Raw khớp. Với lượt cuối, [Bảng VII trong paper_comparison.csv][compare] và [chẩn đoán test][td] chỉ xác nhận 5/6. Vì vậy phải gắn số liệu với thư mục chạy khi làm luận văn. Mục V.A của bài ghi 8 kiểm thử, còn bản dựng có 9. Số lượng khác nhau không cho biết hai bộ kiểm thử tương đương về nội dung.

## 5. Mức độ bám sát bài báo

### 5.1. Điều gì đã xác nhận được?

| Nội dung | Bài nêu trực tiếp | Quyết định trong mã và độ chắc chắn về bản gốc |
|---|---|---|
| Dữ liệu và môi trường | IV.A–B nêu tên CSV, Python 3.12.14, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, SciPy 1.17.0, hai luồng | [run.json][config] khớp thư viện và số luồng, dùng Windows với Python 3.12.0. Bài không in SHA-256. **Cao** về các thông số có thể đối chiếu, chưa biết tác động của khác biệt môi trường. |
| Chia tập | IV.B nêu seed, cỡ mẫu và phân tầng đồng thời tỉnh × churn | [protocol.py, make_split][protocol] dùng nhãn địa lý nhị phân × churn, chia 60/40 rồi chia đôi phần 40% với cùng seed. [strata.csv](runs/reconstruction_check_080615/paper_audit/strata.csv) cho 8.030 dương tính địa lý test cả ba seed như Bảng VII. Cách dùng 9 tỉnh cùng thủ tục cho 8.029 ở seed 42. **Trung bình** cho cách mã hóa tầng, **thấp** cho thứ tự dòng gốc. |
| Token và nhiễu | III.B.3–5 nêu độ dài, tính nhất quán, bốn trường, σ và bộ sinh riêng từng trường | [protocol.py, release_features][protocol] dùng SeedSequence([seed, 1, position]) cho token, 16 byte hex theo thứ tự xuất hiện đầu trên toàn cột. Với nhiễu, **default_rng([seed, position]) là giả thuyết phù hợp**, mã truyền SeedSequence tương ứng với vị trí 0–3 theo thứ tự phần 2. **Thấp** về công thức gốc. |
| Học và chuẩn bị dữ liệu | III.B.6 và IV.D nêu ba biến dẫn xuất, ngày theo epoch, cách điền thiếu, encoding và tham số LR/HGB | Cấu hình nêu ở phần 2 khớp, **cao**. Định dạng ngày/tháng/năm, giữ last_transaction_month dạng số, xử lý nhóm mới bằng infrequent_if_exist hoặc NaN là lựa chọn triển khai, **thấp** về chi tiết gốc. [evaluation.py, make_model][eval]. |
| Ngưỡng và khoảng | IV.D–E nêu tối đa BA validation, ưu tiên gần 0,5, bootstrap ghép cặp phân tầng theo lớp 200 lần | [evaluation.py, threshold_candidates, choose_threshold và paired_auc_interval][eval] dùng ROC đầy đủ cộng 0,5, p ≥ t, isclose với rtol=1e-5 và atol=1e-8, rồi ưu tiên ngưỡng thấp hơn nếu vẫn hòa. Bootstrap dùng SeedSequence([seed, 3]). **Thấp** về dung sai, ứng viên và seed con gốc. |

**Rủi ro đánh giá hậu nghiệm.** [RECOVERY.md, Hai giả thuyết được kiểm tra trong lần phục hồi này][recovery] ghi đã so sánh năm công thức RNG với ΔAUC địa lý công bố và dùng kết quả để chọn cấu hình ở giai đoạn trước. Quy tắc hòa cũng từng được đối chiếu với bảng ngưỡng. Lượt cuối giữ nguyên cấu hình và không chọn lại theo test. Điều này cho thấy khả năng lặp lại của bản dựng, nhưng độ gần số công bố không phải bằng chứng độc lập về RNG gốc. [Giao thức, phần 3][rp] · [FINAL_RECONSTRUCTION.md, Những giả định được giữ cố định trước khi đánh giá][final].

### 5.2. Sai lệch Full và các chỉ số tại ngưỡng

[Đối chiếu 122 giá trị][compare] cho 47 giá trị khớp ở độ chính xác in và 75 lệch. Bảng IV khớp 8/16, V khớp 8/16, VI khớp 1/18, VII khớp 25/60, VIII khớp 5/12. Các số đếm, tỷ lệ và cận khoảng phụ thuộc nhau. Không dùng tỷ lệ 47/122 làm điểm chất lượng mô hình. [report.py, compare][report] · [Bản trích DOCX][docx].

Mỗi ô sau ghi **bài báo → bản dựng** ở điều kiện Full. Dấu gạch ngang là chỉ số không đưa vào bảng so sánh của tác vụ đó. Nguồn là [Bảng IV, V, VIII][paper] và [paper_comparison.csv, condition=full][compare].

| Tác vụ và mô hình | Precision | Recall | F1 | AP | PR-AUC | BA |
|---|---|---|---|---|---|---|
| Địa lý LR | 0,5778 → 0,5732 | 0,4064 → 0,4539 | 0,4769 → 0,5061 | 0,5866 → 0,5869 | 0,5865 → 0,5868 | 0,5535 → 0,5564 |
| Địa lý HGB | 0,6124 → 0,6087 | 0,3170 → 0,3333 | 0,4166 → 0,4302 | 0,5966 → 0,5982 | 0,5964 → 0,5981 | 0,5570 → 0,5585 |
| Churn LR | — | — | 0,5254 → 0,5195 | 0,5333 → 0,5337 | — | — |
| Churn HGB | — | — | 0,5277 → 0,5298 | 0,5269 → 0,5284 | — | — |

SD mẫu AUC Full địa lý cũng lệch, LR 0,0076 → 0,0073 và HGB 0,0038 → 0,0041. Ngoài Full, F1 churn Raw LR là 0,5204 so với 0,5206 trong bài. [Bảng V và VIII, các hàng tương ứng][compare].

### 5.3. Ngưỡng và khoảng bootstrap theo seed

Các cột ngưỡng và ΔAUC ghi **bài → dựng**. Khoảng cuối là CI 95% của ΔAUC địa lý trong bản dựng, làm tròn sáu chữ số. [Bài báo, Bảng VI–VII][paper] · [Chẩn đoán validation][vd] · [paired_auc_intervals.csv][ci].

| Mô hình | Seed | Ngưỡng Full | ΔAUC địa lý | CI 95% dựng |
|---|---:|---|---|---|
| LR | 42 | 0,52672 → 0,51952 | −0,00108 → −0,000312 | [−0,001323, +0,000684] |
| LR | 43 | 0,53222 → 0,51321 | −0,00060 → −0,000481 | [−0,001521, +0,000564] |
| LR | 44 | 0,52723 → 0,52738 | −0,00017 → +0,000001 | [−0,001109, +0,000994] |
| HGB | 42 | 0,54325 → 0,53560 | −0,00257 → −0,002574 | [−0,006396, +0,001408] |
| HGB | 43 | 0,52007 → 0,52212 | +0,00021 → +0,000636 | [−0,003894, +0,004568] |
| HGB | 44 | 0,52949 → 0,52162 | +0,00089 → +0,001573 | [−0,001625, +0,004870] |

- **Ví dụ LR Full seed 43.** Áp ngưỡng in thay cho ngưỡng đã chọn trên cùng xác suất validation làm 1.579/16.000 dự đoán đổi lớp. Trên test, TN/FP/FN/TP trong bài là 5.776/2.194/4.937/3.093, bản dựng là 5.013/2.957/4.111/3.919. Thay đổi trên validation và chênh lệch trên test là hai phép so sánh khác nhau. [Bảng VII][paper] · [validation_threshold_diagnostics.csv, changed_predictions][vd] · [metrics.csv, geography/LR/43/full][metrics].
- **Không chỉ do làm tròn.** [Kiểm tra khoảng ±0,000005](runs/reconstruction_check_080615/paper_audit/rounding.csv) trên xác suất validation trùng với lượt cuối cho 5/6 Raw và 0/6 Full tương thích BA tối đa trong dung sai hiện tại. Trên test, không có ngưỡng đơn lẻ nào tái tạo đủ bốn số đếm của từng hàng Full từ xác suất đã lưu. Raw LR seed 42 chọn 0,52775 thay vì 0,52772, mỗi ô lệch một mẫu và vẫn có ngưỡng tương thích. [threshold_diagnostics.csv, same_counts_possible_with_a_cutoff][td] · [Báo cáo cuối, Giới hạn diễn giải][final].
- **Khác biệt về bất định.** Bài có CI LR seed 42 là [−0,00194, −0,00011], không chứa 0 trước điều chỉnh nhiều so sánh. Cả sáu CI dựng lại chứa 0. Các khoảng dùng phân vị 2,5% và 97,5% với mô hình đã fit cố định. Chúng không bao gồm đầy đủ biến thiên do huấn luyện lại, chọn cấu hình hay chuyển quần thể. [Bài báo, IV.E, V.C và V.E][paper] · [paired_auc_intervals.csv][ci].

## 6. Giá trị nghiên cứu và giới hạn

### 6.1. Giá trị của đối chứng và ablation

**Trả lời Q2.** Khi xóa tên và địa chỉ, AUC địa lý trung bình của LR tăng khoảng 0,00026, trong khi HGB giảm khoảng 0,00142 so với Raw. Dấu khác nhau cho thấy không nên kết luận xóa trường luôn giảm khả năng suy luận. Token ổn định giữ tần suất và quan hệ bằng nhau. Do đó thay chuỗi có thể không làm mất tín hiệu nhóm. Phép băm không đi vào mô hình nên đối chứng hash-only chỉ kiểm tra tính đúng của việc loại khóa. [Bài báo, III.C và V.C][paper] · [summary.csv, geography][summary] · [protocol.py, CONDITIONS][protocol].

Để tách thay đổi xác suất khỏi việc chọn lại ngưỡng, [validation_pairs.csv, changed_at_fixed_raw_threshold](runs/reconstruction_check_080615/validation_pairs.csv) dùng ngưỡng Raw của từng tổ hợp trên cùng dòng validation. Cộng hai tác vụ và ba seed, mỗi mô hình có 96.000 lượt dự đoán. Raw sang token-only đổi 8 lượt ở LR và 0 ở HGB. Raw sang noise-only đổi 1.619 ở LR và 5.308 ở HGB. Đây là phân tích phụ trên lượt trước có cùng xác suất với lượt cuối theo [Báo cáo cuối, Kiểm tra lượt chạy][final]. Các con số đếm lượt đổi lớp, không đếm lỗi, số cá nhân hay mức riêng tư. Không suy ra RNG là nguyên nhân duy nhất của sai lệch.

Hai nguyên tắc nên giữ khi viết chương thực nghiệm là so sánh **trên cùng dòng dữ liệu** và **chỉ thay một thành phần khi diễn giải tác động riêng**. Chuỗi token-only sang noise-only vừa bỏ token vừa thêm nhiễu. So token-only với Full để xét nhiễu khi đã token hóa, hoặc noise-only với Full để xét token khi đã nhiễu. Digest luôn bị loại nên không gây thêm khác biệt ở đầu vào học. [Bài báo, IV.C và Hình 5][paper] · [main.py, kiểm tra assert_frame_equal][main].

### 6.2. Ranh giới kết luận

| Dữ liệu hỗ trợ | Chưa thể khẳng định | Căn cứ |
|---|---|---|
| LR và HGB vẫn xếp hạng địa lý cao hơn mốc AUC 0,5 trong trung bình quan sát. Full chỉ thay đổi nhỏ so với Raw | Bảo vệ mạnh, ẩn danh, chống tái định danh, hoặc có ngân sách riêng tư vi sai | [Bài báo, III.B.4–5 và V.E][paper] · [summary.csv, roc_auc_mean][summary] |
| Hiệu ứng địa lý thay đổi theo seed. Chưa có bằng chứng nhất quán về giảm mạnh | Hai phương án tương đương thống kê hoặc không hề có hiệu ứng. Chưa đặt biên tương đương và các seed có dữ liệu chồng lấn | [Bài báo, IV.B, IV.E][paper] · [CI ghép cặp][ci] |
| AUC churn hồi cứu gần nhau giữa Raw và Full trên benchmark này | Hiệu quả giữ chân khách hàng ngoài thực tế, hiệu quả dự báo tương lai hoặc không rò rỉ thời gian. Thời điểm có điểm tương tác, rủi ro và biến dẫn xuất chưa rõ | [Bài báo, V.D–E][paper] · [Hình 6](runs/final_reconstruction/figures/churn_utility.png) |
| Có thể kiểm tra lại chỉ số từ xác suất của bản dựng | Đã xác định chính xác mã tác giả, khả năng khái quát sang ngân hàng thật hoặc giới hạn trên của mọi bên suy luận | [RECOVERY.md, Bằng chứng đã có][recovery] · [Bài báo, V.E và VI][paper] |

## 7. Khả năng phát triển thành đồ án tốt nghiệp

**Tên đề tài gợi ý**

 “Đánh giá khả năng suy luận thuộc tính địa lý và tiện ích phân loại churn sau biến đổi dữ liệu ngân hàng tổng hợp”.

| Khía cạnh | Đánh giá chuyên môn | Điều kiện để bảo vệ lập luận |
|---|---|---|
| Phạm vi | Khả thi nếu giới hạn ở hai mô hình, hai tác vụ và một benchmark. Đích nhị phân rõ, có đối chứng | Nêu rõ ai suy luận, biết gì và giới hạn của nhãn địa lý theo [Bảng I][paper] |
| Triển khai | Nền tảng tốt. Có mã chia tập, biến đổi, đánh giá, kiểm thử và đầu ra truy vết được | Minh họa một lần đi từ xác suất đến ngưỡng và số đếm bằng [audit.py][audit], không chỉ trình bày hình |
| Thực nghiệm | Đủ chất liệu cho chương phương pháp và kết quả. Có các trường hợp bất đồng đáng phân tích | Trình bày cả kết quả trái kỳ vọng ở [Bảng VI–VII][compare] và ảnh hưởng của lựa chọn hậu nghiệm |
| Học thuật | Có giá trị nếu trọng tâm là kiểm chứng và giải thích giới hạn tái dựng | Phân định thiết kế kế thừa, công việc cá nhân và bằng chứng mới. Đối chiếu với nghiên cứu liên quan trong [mục II][paper] và đọc trực tiếp công trình được trích trước khi khẳng định tính mới |

Đánh giá này không xác nhận đáp ứng quy định tốt nghiệp của VKU. Hồ sơ được xem xét không có rubric chính thức, yêu cầu về đóng góp cá nhân, thủ tục sử dụng lại bài đồng tác giả hay tiêu chí chấm sản phẩm. Cần đối chiếu các nội dung đó với khoa và giảng viên hướng dẫn.

## 8. Các bước cần hoàn tất

### Ưu tiên 1. Bắt buộc để bảo đảm tính đúng đắn của luận văn

Các việc dưới đây phục vụ tính đúng đắn khoa học, không được diễn giải thành quy định của VKU.

1. **Chốt phạm vi và nguồn.** Ghi rõ ba câu hỏi ở phần 1, phiên bản bản thảo, nguồn dữ liệu, hash, seed, phiên bản thư viện và thư mục chạy. Phân biệt tuyên bố trong [README.md][readme] với kết quả cuối. Hoàn tất khi mọi số trong luận văn tra được về một hàng CSV hoặc bảng bài báo.
2. **Công khai lựa chọn hậu nghiệm.** Đưa [RECOVERY.md, Hai giả thuyết][recovery] và [giao thức phần 3][rp] vào phụ lục. Phân biệt lựa chọn RNG trước đây với lượt chạy cố định. Không chọn lại từ AUC, số đếm hoặc CI test. Nếu muốn tuyên bố xác nhận độc lập, cần đánh giá đã đăng ký trước trên dữ liệu chưa được dùng để lựa chọn.
3. **Khóa gói tái lập.** Lưu phiên bản mã, [requirements.txt](requirements.txt), lệnh tạo môi trường, lệnh chạy vào thư mục trống, nhật ký kiểm thử và bảng hash đầu ra. Kiểm tra trên môi trường sạch khi bàn giao. Dùng [desktop.py](desktop.py) hoặc chuỗi bước ở [Kiểm tra lượt chạy][final]. Không dùng tên thư mục kết quả đã tồn tại.
4. **Hoàn thiện chương kết quả.** Dùng bảng ghép cặp theo seed, phân biệt AP với PR-AUC, SD với CI, BA validation với BA test. Minh họa lại LR Full seed 43 và LR Raw seed 42 bằng [metrics.csv][metrics], [chẩn đoán validation][vd] và [chẩn đoán test][td]. Ghi rõ sự khác nhau giữa số lần đổi dự đoán và số lỗi.
5. **Giới hạn tuyên bố và xác định đóng góp.** Gắn từng kết luận với Q1–Q3, ghi điều kiện của bootstrap, dữ liệu tổng hợp, rủi ro thời gian và phạm vi hai mô hình. Tách phần bài báo, phần nhóm và phần sinh viên. Kiểm tra quyền sử dụng dữ liệu, hình và quy định trích dẫn trước khi công bố hoặc nộp. [Bài báo, V.E–VI][paper] · [AGENTS.md][agents].

### Ưu tiên 2. Hoàn thiện hồ sơ bảo vệ

Chuẩn bị sơ đồ tám mô-đun, bảng ánh xạ chín điều kiện về năm fit, một ví dụ tái tính từ xác suất đã lưu và phụ lục sai lệch. Lập bảng đối chiếu với tiêu chí chính thức khi nhận được từ đơn vị đào tạo. Chuẩn bị trả lời vì sao cùng AUC không bảo đảm cùng ngưỡng và vì sao loại ID không đủ để loại tín hiệu địa lý. [README.md, Sơ đồ phương pháp][readme] · [Bài báo, Hình 1–2 và Bảng VII][paper].

### Ưu tiên 3. Mở rộng sau khi đóng băng kết quả cơ sở

- Khảo sát độ nhạy theo σ bằng giả thuyết và kế hoạch phân tích định trước, báo validation trước, lưu từng cấu hình riêng. Không tối ưu độ gần số bài báo.
- Nếu có dữ liệu theo thời gian, xác định mốc dự báo và thời điểm tạo đặc trưng trước khi chuyển churn hồi cứu thành dự báo. Với benchmark khác, kiểm tra lại mô hình đe dọa trước khi suy rộng.
- Chỉ bổ sung mô hình khác khi có giao thức so sánh công bằng và ngân sách điều chỉnh tương đương. Phân tích liên kết danh tính hoặc bảo đảm riêng tư hình thức cần câu hỏi và cơ chế đánh giá riêng. [Bài báo, VI][paper] · [AGENTS.md][agents].

## Kết luận về mức sẵn sàng

**Phù hợp cao làm tiền đề cho đồ án tái dựng và kiểm toán thực nghiệm có phạm vi hẹp.** Mã và bằng chứng đủ để viết phần phương pháp, trình diễn quy trình và phân tích sai lệch. Trước khi coi là hồ sơ đồ án hoàn chỉnh, cần chốt đóng góp cá nhân, công khai quyết định hậu nghiệm, đóng gói bằng chứng tái lập, hoàn thiện lập luận học thuật và đối chiếu tiêu chí chính thức. Nếu mục tiêu chuyển sang chứng minh an toàn dữ liệu ngân hàng thực tế, phạm vi hiện tại chưa đủ. [Báo cáo cuối, Giới hạn diễn giải][final] · [Bài báo, V.E–VI][paper].

[paper]: ../../../FINAL_NCKH_FJCAI2027.docx
[agents]: AGENTS.md
[readme]: README.md
[recovery]: RECOVERY.md
[rp]: runs/reconstruction_check_080615/paper_audit/reconstruction_protocol.md
[docx]: runs/reconstruction_check_080615/paper_audit/docx_comparison.csv
[run]: runs/final_reconstruction/
[final]: runs/final_reconstruction/FINAL_RECONSTRUCTION.md
[config]: runs/final_reconstruction/run.json
[split]: runs/final_reconstruction/split_indices.csv
[val]: runs/final_reconstruction/validation_probabilities.csv.gz
[test]: runs/final_reconstruction/test_probabilities.csv.gz
[summary]: runs/final_reconstruction/summary.csv
[metrics]: runs/final_reconstruction/metrics.csv
[compare]: runs/final_reconstruction/paper_comparison.csv
[ci]: runs/final_reconstruction/paired_auc_intervals.csv
[vd]: runs/final_reconstruction/validation_threshold_diagnostics.csv
[td]: runs/final_reconstruction/threshold_diagnostics.csv
[protocol]: protocol.py
[main]: main.py
[eval]: evaluation.py
[report]: report.py
[audit]: audit.py
[tests]: tests/test_protocol.py
