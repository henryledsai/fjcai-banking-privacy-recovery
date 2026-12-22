# A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation

## D6 · BankPrivacy Lab — Interactive Research Dashboard

Quyết định hiện hành ngày 22/12/2026 thay thế kế hoạch backend và live demo trong D1. Chỉ phát triển frontend tĩnh tại [dashboard](dashboard/), đọc dữ liệu tổng hợp C6.1.0 đã kiểm toán. Bảo toàn Research Freeze và tài liệu D1. Không triển khai FastAPI, SQLite, xác thực, upload, pipeline live, suy luận live, huấn luyện, Transformer, GPU, cloud hoặc V3. BankPrivacy Lab v1.0.0 hoàn thiện bảy màn hình. D6 bổ sung [Phương pháp và kiểm toán](software_design/D6/D6_METHODOLOGY_AND_AUDIT_REPORT.md), chỉ mục bằng chứng dùng chung và [gói portable](software_design/BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip). Xem [báo cáo D6](software_design/D6/D6_FINAL_IMPLEMENTATION_REPORT.md). Dừng chờ nghiệm thu tại D6. Chưa chuyển sang Phase E, chưa viết báo cáo tốt nghiệp hoặc tạo slide.

Đọc [phạm vi](software_design/D2/D2_DASHBOARD_SCOPE_REVISION.md) và [hướng dẫn Windows](software_design/D6/D6_WINDOWS_DEPLOYMENT_GUIDE.md). Mở bản offline bằng ` .\dashboard\Start-Dashboard.ps1 `. Các quy trình thực nghiệm phía dưới là lịch sử.

## C6.1.0 · Nghiên cứu thực nghiệm đã khóa

Đọc [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md), [báo cáo tiếng Việt](runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md) và [hồ sơ C6](runs/final_research_c6/READ_ME.md). Giữ Modular Pipeline tám mô-đun. Tách 360 tổ hợp B4 và 12 ablation khỏi validation C4, 120 fit C5.2 và 150 fit mới C5.3. Không cộng lại 30 kết quả địa lý. C5.2–C5.3 là đánh giá nội bộ.

[Đề xuất Phase D](runs/final_research_c6/reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) là hồ sơ lịch sử, đã được D2 thay thế. Ưu tiên xem 13 JSON tổng hợp và kiểm schema. Không tự chạy phần mềm, huấn luyện, chấm lại test hoặc tạo embedding. Các hướng dẫn thí nghiệm phía dưới là tài liệu lịch sử.

## C5.3 · Hoàn tất đánh giá rủi ro trên sáu thuộc tính

[Báo cáo](runs/privacy_residual_c5_3/reports/C5_3_RESIDUAL_PRIVACY_REPORT.md) và [kiểm toán](runs/privacy_residual_c5_3/reports/C5_3_STATISTICAL_AUDIT.md) ghi 150 fit mới, dùng lại 30 kết quả địa lý V2 của C5.2. Không cộng vào B4. Giữ Modular Pipeline tám mô-đun và Candidate A nguyên trạng.

A giữ nhóm số dư ở 99,746% lượt đánh giá. Khi chặn nguồn và tỷ số, AUC nhóm số dư vẫn đạt 0,931–0,935 trên 18 cột. Không ghép với churn 20 cột. Còn tín hiệu tuổi, nghề và địa lý. Giới có AUC gần 0,5. Mã hôn nhân chịu ảnh hưởng lớp đa số. Chỉ địa lý có đối chứng V1–V2 ghép cặp trong C5.2. Đây là nghiên cứu nội bộ.

Giữ nguyên các kết quả cũ, không tự huấn luyện lại. [Hồ sơ C5.3](runs/privacy_residual_c5_3/READ_ME.md).

## C5.2 · Hoàn tất đánh giá độ bền nội bộ

[Báo cáo C5.2](runs/privacy_robustness_c5_2/reports/C5_2_INTERNAL_ROBUSTNESS_REPORT.md) so sánh V1 Full 26 trường và Candidate A 20 trường. Giữ tám mô-đun. Đã loại hợp 38.990 dòng test lịch sử, dùng 41.010 dòng trong 3 × 5 fold, 120 fit LR/HGB riêng, 60 cặp. [Kiểm toán](runs/privacy_robustness_c5_2/reports/C5_2_STATISTICAL_AUDIT.md) gồm 2.000 bootstrap theo dòng. Không cộng vào 360 tổ hợp chính hay 12 ablation.

AUC địa lý giảm ở cả 30 cặp. CI 95% của Δ AUC churn hồi cứu chứa 0 cho cả hai mô hình. Chưa chứng minh tương đương. Chi phí phụ thuộc ngưỡng và tỷ lệ FN/FP. Đây là đánh giá nội bộ trên dữ liệu từng dùng để phát triển. Chưa có xác nhận độc lập.

Không tự chạy lại thực nghiệm, thay đổi V1 hoặc Candidate A. Xem [hướng dẫn hồ sơ](runs/privacy_robustness_c5_2/READ_ME.md).

## C1–C2 · Đã hoàn thành

[C1](runs/privacy_utility_c1_c2/reports/C1_PRIVACY_UTILITY_REPORT.md) đã ghép đúng 24 dòng địa lý và churn hồi cứu của LR/HGB thành sáu điểm. [C2](runs/privacy_utility_c1_c2/reports/C2_PROTECTION_COMPONENT_ANALYSIS.md) đối chiếu chín điều kiện, năm biểu diễn, 60 fit và 108 dòng chỉ số. Đây là phân tích lại bản tái dựng. Không cộng thêm vào ma trận B4. Không ghép churn sang Transformer hoặc schema khác.

AUC churn trung bình thay đổi −0,000204 với LR và +0,000037 với HGB. AUC địa lý thay đổi −0,000264 và −0,000122. Đọc cùng sai số tại ngưỡng đã khóa. Chưa có biên tương đương. [C3](runs/privacy_utility_c1_c2/reports/C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL.md) chỉ là đề xuất, chưa được triển khai. Giữ nguyên pipeline và kết quả lịch sử.

## B4 · Cơ sở đã kiểm toán

[Đọc báo cáo B4](runs/multi_attribute_b4_final/reports/B4_FINAL_RESEARCH_REPORT.md) và [kiểm toán](runs/multi_attribute_b4_final/reports/B4_SCIENTIFIC_AUDIT_REPORT.md). Giữ nguyên Modular Pipeline tám mô-đun. Đóng phạm vi ở sáu thuộc tính, sáu họ mô hình, mười phương pháp, Raw và Full, seed 42–44. Đã đối chiếu 360 tổ hợp, 180 cặp và 12 đối chứng monthly_ir riêng. Không cộng lại 10 probe phục hồi. ROC-AUC và Macro F1 được báo cáo riêng. Tái dựng khớp 47/122 giá trị in trong bài báo.

[Dữ liệu tổng hợp](runs/multi_attribute_b4_final/dashboard_data/data_dictionary.md) dành cho giai đoạn sau. [Kế hoạch Phase C tại B4](runs/multi_attribute_b4_final/reports/B4_PRIVACY_UTILITY_ANALYSIS_PLAN.md) được lưu để đối chiếu.

Đồ án theo [bản thảo FJCAI 2027](../../../FINAL_NCKH_FJCAI2027.docx) và kiến trúc Modular Pipeline tám mô-đun. Đồ án đo suy luận sáu thuộc tính trên dữ liệu tổng hợp và phân tích hữu dụng qua churn hồi cứu.

Đọc [phạm vi chính thức](PROJECT_SCOPE.md), [lộ trình hoàn thiện](THESIS_ROADMAP.md) và [hướng dẫn Codex](AGENTS.md). Khi mở phiên mới, xem [CODEX_START.md](CODEX_START.md).

- **Bài báo và bản tái dựng** dùng LR/HGB cho cả hai tác vụ. [Báo cáo tái dựng](runs/final_reconstruction/FINAL_RECONSTRUCTION.md) phân biệt kết quả chạy lại với số trong bản thảo.
- **Mở rộng của đồ án** đã [so sánh sáu họ mô hình](runs/transformer_comparison_final/TRANSFORMER_COMPARISON_FINAL_REPORT.md) cho địa lý. PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3 dùng Frozen Encoder + Linear Probing với First và Mean. Chỉ LR/HGB có đủ hai tác vụ để phân tích đánh đổi trực tiếp.
- **Nguồn lịch sử** gồm kho XGBoost được dẫn ở dưới và [hồ sơ phục hồi](RECOVERY.md). Cụm Multi-Agent trong tên kho cũ chỉ thuộc đường dẫn nguồn dữ liệu. Giữ nguyên liên kết để kiểm tra xuất xứ.

## Tái dựng LR/HGB trên Windows khi có yêu cầu riêng

Để đọc kết quả đã kiểm toán, mở hai báo cáo ở trên. Các lệnh dưới đây tạo lượt chạy mới. Chỉ dùng khi cần tái dựng riêng trong thư mục chứa main.py.

Chạy trong PowerShell tại thư mục dự án, với Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desktop.py
```

`desktop.py` tự tạo thư mục đầu ra dưới `runs/`. Có thể gọi trực tiếp `main.py run --seeds 42 --bootstrap 20` để chạy thử. Lệnh mặc định dùng seeds 42, 43, 44, hai luồng và 200 bootstrap ghép cặp cho mỗi tổ hợp mô hình và seed.

`fetch-data` lấy CSV công khai ở [commit được ghim](https://github.com/ducdung131/banking-privacy-ai-multi-agent/tree/a2d095894718cc05ca904c00a4947a8eeb282774) và kiểm tra SHA-256. Nếu GitHub không truy cập được trên máy, đặt CSV đã tải thủ công vào `data/vietnam_bank_churn_2025.csv`. Dữ liệu kiểm chứng có 80.000 × 26, 40.148 mẫu TP.HCM, 14.400 mẫu churn, 5.100 tên phân biệt, 16 địa chỉ phân biệt, 0 ô thiếu và 0 hàng trùng hoàn toàn.

## Giao thức và vị trí mã

| Mô-đun trong bài | Mã | Vai trò |
|---|---|---|
| 1. Input | `protocol.load_data` | Kiểm tra nhãn, ID và tính SHA-256 của CSV |
| 2. PII detection | `protocol.release_features` | Áp chính sách theo tên cột, tách nhãn và loại khóa định danh |
| 3. Tokenization | `protocol.tokenize` | Token 128 bit theo cột, giữ quan hệ bằng nhau và giá trị thiếu |
| 4. Hashing | `protocol.release_features` | SHA-256 với tiền tố tên cột, loại digest khỏi đầu vào mô hình |
| 5. Perturbation | `protocol.release_features` | Nhiễu nhân Gaussian với σ = 0,01 trên bốn biến chỉ định |
| 6. Feature engineering | `protocol.release_features`, `evaluation.make_model` | Ngày sang epoch days, ba biến dẫn xuất, fit bộ tiền xử lý trên train |
| 7. Evaluation | `evaluation.py`, `main.run` | Hai tác vụ, LR/HGB, ngưỡng từ validation, chấm trên test |
| 8. Reporting | `main.run`, `report.py` | Lưu dự đoán, cấu hình, chỉ số, bảng đối chiếu và biểu đồ |

Hai tác vụ dự đoán TP.HCM so với các tỉnh khác và phân loại churn hồi cứu. Cả hai dùng 48.000/16.000/16.000 dòng mỗi seed, cùng phân hoạch và cùng quy tắc loại `origin_province`, `exit`, các khóa định danh. Mỗi mô hình được fit riêng cho từng tác vụ. So sánh matched raw/full dùng cùng các dòng test theo đúng thứ tự.

| Điều kiện trên CLI và trong CSV | Biểu diễn đầu vào được fit |
|---|---|
| raw, hash-only | raw |
| identifier-deletion | identifier-deletion |
| token-only, no-noise | token-only |
| noise-only, no-token | noise-only |
| full, no-hash | full |

Một lượt chạy đầy đủ tạo 5 biểu diễn × 2 mô hình × 2 tác vụ × 3 seed = 60 lượt fit và 108 dòng chỉ số. Mã kiểm tra bằng so sánh DataFrame trước khi tái sử dụng kết quả. AP là average precision, PR-AUC là diện tích hình thang dưới đường precision–recall.

## Đọc kết quả

| Tệp trong thư mục chạy | Nội dung |
|---|---|
| `run.json` | Fingerprint, môi trường, tham số và số lượt fit |
| `split_indices.csv` | Chỉ số dòng gốc, đánh số từ 0, theo seed và partition |
| `validation_probabilities.csv.gz` | Mỗi dòng validation của từng lượt fit có task, model, seed, fit_condition, row_index, label, probability và threshold. Ngưỡng được chọn trước khi chấm test. |
| `validation_threshold_diagnostics.csv` | `audit.py` kiểm tra lại ngưỡng của mọi lượt fit và báo cáo raw/full cho hai tác vụ. `optimal_thresholds` liệt kê ứng viên ROC và 0,5 đạt BA tối đa (sai số số học 1e-15). `tied_thresholds` gồm các ứng viên hòa theo quy tắc của dự án. |
| `test_probabilities.csv.gz` | Xác suất test và nhãn của 60 lượt fit. Ghép với `metrics.csv` theo `task, model, seed, fit_condition` để lấy kết quả cho điều kiện tương đương |
| `metrics.csv` | Ngưỡng, confusion counts, ROC-AUC, AP, PR-AUC, precision, recall, F1, balanced accuracy |
| `summary.csv` | Trung bình và độ lệch chuẩn mẫu giữa các seed |
| `paired_auc_intervals.csv` | Hiệu AUC full − raw và khoảng percentile bootstrap theo seed/mô hình cho tác vụ địa lý |
| `paper_comparison.csv` | Bảng IV–VIII đối chiếu ở độ chính xác hiển thị, với chênh lệch có dấu |
| `threshold_diagnostics.csv` | Kiểm tra sau chạy về tính tương thích với ngưỡng và confusion counts đã công bố |
| `figures/` | ROC, PR, ablation và churn utility. Bốn hình tương ứng Fig. 3–6 |

`verified_run/` chứa một lượt chạy đầy đủ trên CSV đã kiểm tra fingerprint, bằng Python 3.12.16 trên Linux. Bản thảo ghi Python 3.12.14. Các bảng `paper_reference/` giữ số đã công bố với mục đích đối chiếu. Lệnh chạy tính mọi kết quả từ dữ liệu và cấu hình, còn `report.py` đọc bảng tham chiếu sau khi đánh giá xong.

Trong báo cáo validation, `selected_ba` là balanced accuracy tại ngưỡng đã chọn. Với địa lý, `published_threshold_ba` dùng trực tiếp ngưỡng in ở Bảng VII trong `paper_reference/confusion.csv` trên validation mới. `ba_loss_vs_max` là BA tối đa trừ BA tại ngưỡng in. `changed_predictions` đếm dự đoán validation đổi lớp so với ngưỡng đã chọn. Bảng VII không có ngưỡng churn. Việc đối chiếu diễn ra sau huấn luyện.

## Các quyết định triển khai cần ghi trong đồ án

- Phân tầng theo cặp nhãn nhị phân địa lý × churn. Tách 60/40 rồi chia phần 40% thành validation/test bằng cùng seed.
- Dùng luồng NumPy SeedSequence riêng theo mục đích và theo cột. Token được cấp theo lần xuất hiện đầu tiên, với ánh xạ theo cột trong bộ nhớ và phạm vi cả benchmark. Mặc định, seed nhiễu được dẫn xuất từ `[seed, vị trí cột]` theo thứ tự balance, monthly_ir, credit_sco, risk_score. `paper_reference/noise_hypotheses.csv` lưu phép so sánh năm cấu hình RNG. Đây là giả thuyết tái dựng chọn sau đối chiếu số công bố. Có thể chạy `--noise-scheme first-build` để dùng công thức RNG cũ.
- Theo danh sách cột ở mục III.B.5 và công thức (1) cho nhiễu. Ngày trong CSV dùng định dạng ngày/tháng/năm. `last_transaction_month` là số trong CSV và được giữ dưới dạng số.
- Ngưỡng ứng viên lấy từ ROC validation và 0,5. Xem là hòa theo `numpy.isclose` (rtol=1e-5, atol=1e-8), rồi ưu tiên gần 0,5 và ưu tiên ngưỡng nhỏ hơn khi còn hòa. Quy tắc sai số là giả thuyết kiểm chứng từ bảng ngưỡng raw.
- Bộ mã hóa xử lý nhóm hiếm theo scikit-learn. Với HGB, danh mục chưa thấy trở thành giá trị thiếu. Thứ tự danh mục và nhóm hiếm có thể thay đổi khi gán token ngẫu nhiên.
- Bootstrap lấy mẫu có hoàn lại theo lớp trên cùng các dòng raw/full. Khoảng tin cậy điều kiện trên mô hình đã fit.

CSV và cấu hình hiện có giúp kiểm chứng lại phương pháp. Muốn xác minh chính xác số công bố cần split indices, cấu hình tạo số ngẫu nhiên, xác suất hoặc mã chạy gốc. Chỉ số dòng và nhãn test trong gói phục vụ benchmark tổng hợp.

## Sử dụng trong đồ án

Dùng sơ đồ tám mô-đun và bảng điều kiện để trình bày phương pháp. Dùng kết quả đã kiểm toán cùng fingerprint, môi trường và cấu hình tương ứng cho chương thực nghiệm. AUC địa lý raw/full chỉ dịch chuyển nhỏ trên benchmark này. Token ổn định giữ lại quan hệ bằng nhau. Phép nhiễu chưa được hiệu chuẩn cho differential privacy và phần thực nghiệm không đo khả năng đối sánh định danh. Churn là đánh giá hồi cứu vì chưa xác minh thời điểm sẵn có của đặc trưng. PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3 xuất hiện ở hướng phát triển của bản thảo.

### Sơ đồ phương pháp

```mermaid
flowchart TD
    A["Input và fingerprint"] --> B["Kiểm tra chính sách cột"]
    B --> C["Tokenization"]
    B --> D["Hashing"]
    B --> E["Gaussian noise"]
    C --> F["Feature engineering"]
    D --> F
    E --> F
    B -->|"Raw và các cột còn lại"| F
    F --> G["Đánh giá LR và HGB"]
    G --> H["Lưu dự đoán và báo cáo"]
```

```mermaid
flowchart TD
    A["Một phân hoạch cho mỗi seed"] --> B["Tập train"]
    A --> C["Tập validation"]
    A --> D["Tập test"]
    B --> E["Fit tiền xử lý và mô hình cho raw và full"]
    E --> F["Xác suất validation"]
    C --> F
    F --> G["Chọn và cố định ngưỡng"]
    E --> H["Xác suất test"]
    D --> H
    G --> I["Chấm test và tính khoảng bootstrap ghép cặp"]
    H --> I
```

### Kết quả tái dựng LR/HGB

| Tác vụ | Mô hình | AUC raw → full trong bài | AUC raw → full chạy lại |
|---|---|---|---|
| Địa lý | LR | 0,5801 → 0,5795 | 0,5801 → 0,5798 |
| Địa lý | HGB | 0,5868 → 0,5863 | 0,5868 → 0,5866 |
| Churn | LR | 0,8550 → 0,8550 | 0,8550 → 0,8548 |
| Churn | HGB | 0,8534 → 0,8531 | 0,8534 → 0,8534 |

Chín kiểm thử đạt. `audit.py` tính lại đủ 108 dòng chỉ số từ 60 bộ xác suất đã lưu. B4 đối chiếu [Bảng VII](runs/multi_attribute_b4_final/audit/paper_cells_122.csv) và xác nhận 5/6 cấu hình Raw khớp cả ngưỡng và TN/FP/FN/TP. LR seed 42 có ngưỡng 0,52775 thay vì 0,52772 và bốn số đếm lệch mỗi ô một đơn vị. Trong điều kiện full, ROC-AUC trung bình lệch dưới 0,0004 cho cả bốn dòng trên, nhưng ngưỡng và confusion counts vẫn khác. Sáu CI địa lý trong lượt tái dựng đều chứa 0; Bảng VI có một CI của LR seed 42 không chứa 0 trước hiệu chỉnh đa so sánh. Sai khác này cần giữ nguyên trong báo cáo đối chiếu.

Gói mã được kiểm thử từ trình chạy `desktop.py` trên Linux. Tác vụ VS Code và lệnh PowerShell được cấu hình cho Windows.
