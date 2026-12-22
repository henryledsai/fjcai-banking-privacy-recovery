# Phạm vi chính thức của đồ án tốt nghiệp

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

## C5.1 · Cơ sở thiết kế

[Đánh giá điều kiện xác nhận](runs/privacy_readiness_c5_1/reports/C5_1_CONFIRMATION_READINESS_AUDIT.md) chưa tìm thấy mẫu độc lập đủ bằng chứng trong dự án. Ba tập test lịch sử có hợp 38.990 dòng. 41.010 dòng còn lại đều từng tham gia train hoặc validation. Giữ kết quả C4 ở mức khám phá hồi cứu.

## C4 · Đã hoàn thành validation Candidate A

[Candidate A](runs/privacy_candidate_a_c4/reports/C4_CANDIDATE_A_VALIDATION_REPORT.md) là nhánh thử nghiệm riêng gồm 20 trường thay cho 26 của Full C3. Loại đồng thời G1 và G2 theo mục đích churn hồi cứu. [Kiểm toán](runs/privacy_candidate_a_c4/reports/C4_SCIENTIFIC_AUDIT_REPORT.md) ghi 36 kết quả tái sử dụng và 12 fit CPU mới, tách khỏi 126 cấu hình C3 và 360 tổ hợp chính. Giữ nguyên tám mô-đun và V1.

AUC địa lý validation giảm trung bình 0,048571 với LR và 0,050151 với HGB. AUC churn giảm tương ứng 0,000101 và 0,000241. [Thay đổi lỗi và ngưỡng](runs/privacy_candidate_a_c4/reports/C4_PRIVACY_UTILITY_COMPARISON.md) cần được xét cùng AUC. Chưa xác nhận tương đương hay sẵn sàng vận hành. Không triển khai B hoặc C. [Kế hoạch từ C4](runs/privacy_candidate_a_c4/reports/C5_CONFIRMATION_PLAN.md) được giữ để đối chiếu.

## C3 · Chẩn đoán validation đã hoàn thành

[Kiểm toán C3](runs/privacy_diagnostics_c3/reports/C3_SCIENTIFIC_AUDIT.md) xác nhận 126 cấu hình gồm 120 fit mới và 6 lượt dùng lại từ B3.3. Chỉ train và validation, tách khỏi B4. [Bỏ từng nhóm](runs/privacy_diagnostics_c3/reports/C3_GROUP_ABLATION_REPORT.md) cho thấy G2 giảm AUC địa lý trung bình 0,048825 với LR và 0,051091 với HGB, đi cùng giảm AUC churn 0,000323 và 0,000460. Chưa có biên chấp nhận.

[Đề xuất V2](runs/privacy_diagnostics_c3/reports/C3_PIPELINE_V2_PROPOSAL.md) và [kế hoạch C4–C5](runs/privacy_diagnostics_c3/reports/C4_CONTROLLED_EXPERIMENT_PLAN.md) là hồ sơ đề xuất trước C4. Chỉ A được duyệt để chẩn đoán validation. Giữ tám mô-đun, pipeline gốc và kết quả lịch sử.

## C1–C2 · Đã hoàn thành

[C1](runs/privacy_utility_c1_c2/reports/C1_PRIVACY_UTILITY_REPORT.md) đã ghép đúng 24 dòng địa lý và churn hồi cứu của LR/HGB thành sáu điểm. [C2](runs/privacy_utility_c1_c2/reports/C2_PROTECTION_COMPONENT_ANALYSIS.md) đối chiếu chín điều kiện, năm biểu diễn, 60 fit và 108 dòng chỉ số. Đây là phân tích lại bản tái dựng. Không cộng thêm vào ma trận B4. Không ghép churn sang Transformer hoặc schema khác.

AUC churn trung bình thay đổi −0,000204 với LR và +0,000037 với HGB. AUC địa lý thay đổi −0,000264 và −0,000122. Đọc cùng sai số tại ngưỡng đã khóa. Chưa có biên tương đương. [Đề xuất C3 ban đầu](runs/privacy_utility_c1_c2/reports/C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL.md) được giữ làm căn cứ. Giữ nguyên pipeline và kết quả lịch sử.

## B4 · Cơ sở đã kiểm toán

[Đọc báo cáo B4](runs/multi_attribute_b4_final/reports/B4_FINAL_RESEARCH_REPORT.md) và [kiểm toán](runs/multi_attribute_b4_final/reports/B4_SCIENTIFIC_AUDIT_REPORT.md). Giữ nguyên Modular Pipeline tám mô-đun. Đóng phạm vi ở sáu thuộc tính, sáu họ mô hình, mười phương pháp, Raw và Full, seed 42–44. Đã đối chiếu 360 tổ hợp, 180 cặp và 12 đối chứng monthly_ir riêng. Không cộng lại 10 probe phục hồi. ROC-AUC và Macro F1 được báo cáo riêng. Tái dựng khớp 47/122 giá trị in trong bài báo.

[Dữ liệu tổng hợp](runs/multi_attribute_b4_final/dashboard_data/data_dictionary.md) dành cho giai đoạn sau. [Kế hoạch Phase C tại B4](runs/multi_attribute_b4_final/reports/B4_PRIVACY_UTILITY_ANALYSIS_PLAN.md) được lưu để đối chiếu.

**Bài báo FJCAI 2027** — *A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**Tên đồ án dự kiến** — Xây dựng quy trình mô-đun bảo vệ dữ liệu ngân hàng và đánh giá có kiểm soát khả năng suy luận nhiều thuộc tính

Đối chiếu ngày 20/12/2026 với [bản thảo gốc](../../../FINAL_NCKH_FJCAI2027.docx), mục I–VI, Bảng I và IV–VIII. Tên tiếng Việt là đề xuất. Tiêu đề tiếng Anh và kiến trúc theo bản thảo là căn cứ cho các bước tiếp theo trong [lộ trình](THESIS_ROADMAP.md).

## Mở rộng có kiểm soát · Trạng thái sau B4

Trước B3.3 đã có 180 tổ hợp chính thức và 90 cặp Raw–Full gồm 60 địa lý, 24 LR/HGB của [B2](MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT.md) và 96 probe của [B3](MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md) cho giới tính và tuổi. Churn vẫn là tác vụ hữu dụng riêng. [B1](MULTI_ATTRIBUTE_B1_AUDIT.md) ghi nhận rủi ro tra giới tính qua tên hoặc token lặp. [B1.1](MULTI_ATTRIBUTE_B1_1_REPORT.md) loại tên trước khi khóa 14 trường cho B2/B3.

[B3.1](EXTENDED_ATTRIBUTE_FEASIBILITY_REPORT.md) đã kiểm toán ba đích mở rộng. [B3.2](EXTENDED_ATTRIBUTE_B3_2_PILOT_REPORT.md) hoàn tất **36 lượt chính và 12 lượt đối chứng chỉ trên validation**. [B3.3](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md) đã chấm và kiểm toán 36 tổ hợp chính thức trên test, đạt **216/360 tổ hợp chính và 108 cặp Raw–Full**. Theo [giao thức B3.2](EXTENDED_ATTRIBUTE_B3_2_PROTOCOL.md), bên nhận được phép quan sát các trường hợp lệ còn lại, gồm hai ứng viên khác. Đầu vào riêng từng đích giữ đúng thứ tự B3.1.

| Đích đã đánh giá | Định nghĩa | Đầu vào và chỉ số chính |
|---|---|---|
| Encoded Marital Status | Class 0–3, không gán nghĩa nghiệp vụ | 13 trường, Macro F1 |
| Occupation | 10 chuỗi gốc, không gộp lớp | 13 trường, Macro F1 |
| Balance Group | Từ trung vị Raw train từng seed là Class 1 | 12 trường, ROC-AUC. Loại số dư và tỷ số |

[Đối chứng monthly_ir](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md) dùng 11 trường, có 12 lượt test riêng. Không cộng đối chứng hay validation vào ma trận chính. [Giao thức B3.3](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md) khóa 2.000 lần bootstrap phân tầng ghép cặp. CI mô tả riêng từng cặp. [Lượt B3.4 ban đầu](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md) có 134 probe hội tụ. [B3.4.1 V2](EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md) đã phục hồi 10/10 lượt thiếu. [B3.4 hợp nhất](EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md) đạt **144/144** probe, 72 cặp chính và 48 cặp phụ. Toàn dự án đạt **360/360** tổ hợp chính và 180 cặp chính. Giữ riêng 12 ablation. [Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md) đã thực hiện. Phần dưới đây mô tả nền tảng nghiên cứu ban đầu.

## Câu hỏi và giới hạn nghiên cứu

1. Khi chuyển từ Raw sang Full, bên nhận dữ liệu còn suy ra được nơi cư trú đến mức nào?
2. Xóa trường, thay bằng token, băm khóa và thêm nhiễu tác động thế nào đến đầu vào thực tế của mô hình?
3. Khả năng phân loại khách hàng rời bỏ dịch vụ được duy trì đến đâu khi áp dụng cùng chính sách bảo vệ?

Dùng duy nhất bộ dữ liệu ngân hàng tổng hợp 80.000 dòng × 26 cột đã kiểm tra SHA-256. Mỗi seed 42, 43, 44 chia 48.000/16.000/16.000 dòng train/validation/test, phân tầng đồng thời hai nhãn. ID khách hàng tách biệt giữa các tập trong từng seed. Dùng chung [phân hoạch tái dựng](runs/final_reconstruction/split_indices.csv) để so sánh. Các seed có thể trùng mẫu test.

4. Khi đồng thời ẩn giới tính và tuổi, bên nhận còn suy ra được từng thuộc tính đến đâu từ các trường được phát hành?

### Geographic Attribute Inference và mô hình đe dọa

Bên nhận biết chính sách biến đổi, có dữ liệu phụ cùng phân phối với nhãn địa lý để học trên train và chọn ngưỡng trên validation. Với từng bản ghi test đã phát hành, họ dự đoán xác suất `origin_province` là TP.HCM (40.148 mẫu dương trên toàn bộ dữ liệu) so với các địa phương khác. Họ không có bảng ánh xạ token. Chỉ dùng nhãn test khi chấm điểm. AUC địa lý cao hơn cho thấy đối thủ đang xét khai thác được nhiều tín hiệu phân biệt hơn.

### Churn Prediction

Dùng `exit` làm nhãn cho tác vụ hữu dụng riêng (14.400 mẫu dương). LR và HGB được huấn luyện riêng cho tác vụ này. Đây là phân loại hồi cứu vì chưa xác minh thời điểm các đặc trưng xuất hiện so với sự kiện rời bỏ. Không suy rộng thành dự báo tương lai.

## Kiến trúc Modular Pipeline và bảo vệ dữ liệu

Tám mô-đun là tám trách nhiệm xử lý có đầu vào và đầu ra xác định. Sau bước kiểm tra và áp chính sách cột, các phép biến đổi theo trường hội tụ ở bước tạo đặc trưng. [README](README.md) ánh xạ từng bước vào mã hiện có.

| Bước | Xử lý và điểm kiểm soát |
|---|---|
| 1. Tiếp nhận | Kiểm tra cột bắt buộc, nhãn và ID duy nhất, không thiếu. Ghi dấu vân tay CSV. |
| 2. Nhận diện PII | Áp chính sách theo tên cột. Tách cả `origin_province` và `exit`. Mọi điều kiện kể cả Raw đều loại hai nhãn, khóa định danh và giá trị băm khỏi đầu vào học. |
| 3. Token hóa | Raw giữ tên và địa chỉ. Full thay `full_name`, `address` bằng token 128 bit nhất quán theo cột, kiểm tra trùng mã và giữ giá trị thiếu. Quan hệ bằng nhau và tần suất vẫn quan sát được. |
| 4. Băm khóa | Băm SHA-256 với tiền tố tên cột, loại kết quả trước bước 6. Không thể đo khả năng chống liên kết danh tính từ thay đổi AUC này. |
| 5. Nhiễu số | Full áp dụng x′ = x(1 + ε), ε Gaussian trung bình 0, σ = 0,01 cho `balance`, `monthly_ir`, `credit_sco`, `risk_score`. |
| 6. Tạo đặc trưng | Đổi ngày sang số ngày từ mốc epoch, tính lại ba biến dẫn xuất sau biến đổi. Chỉ học tham số tiền xử lý trên train. |
| 7. Đánh giá | Học riêng theo tác vụ và biểu diễn. Tối đa hóa balanced accuracy trên validation, khóa ngưỡng trước khi chấm test. |
| 8. Báo cáo | Lưu cấu hình, phân hoạch, xác suất, ngưỡng, chỉ số và ma trận nhầm lẫn để đối chiếu. Báo cáo tổng hợp không đưa tên, địa chỉ hay bảng ánh xạ token. |

Trong [bản tái dựng LR/HGB](runs/final_reconstruction/FINAL_RECONSTRUCTION.md), chín điều kiện tạo năm đầu vào khác nhau. Raw tương đương hash-only, token-only tương đương no-noise, noise-only tương đương no-token, Full tương đương no-hash. Identifier-deletion loại tên và địa chỉ. Dùng lại dự đoán cho các đầu vào trùng nhau, thu được 60 lượt fit và 108 dòng chỉ số.

## Sáu họ mô hình đánh giá

| Họ mô hình | Vai trò | Tác vụ đã đánh giá |
|---|---|---|
| Logistic Regression (LR) | Đối chứng tuyến tính trên bảng trong bài báo | Địa lý và churn |
| Histogram Gradient Boosting (HGB) | Đối chứng phi tuyến trên bảng trong bài báo | Địa lý và churn |
| [PhoBERT](PHOBERT_FROZEN_PROBE_PROTOCOL.md) | Encoder tiếng Việt | Địa lý Raw/Full |
| [ViDeBERTa](VIDEBERTA_FROZEN_PROBE_PROTOCOL.md) | Encoder tiếng Việt | Địa lý Raw/Full |
| [XLM-R](XLMR_FROZEN_PROBE_PROTOCOL.md) | Encoder đa ngôn ngữ | Địa lý Raw/Full |
| [mDeBERTa-v3](MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md) | Encoder đa ngôn ngữ, giao thức V2 | Địa lý Raw/Full |

### Frozen Encoder + Linear Probing

Tuần tự hóa 26 giá trị đặc trưng V2 theo cùng thứ tự, bỏ tên cột, thêm CLS đầu chuỗi và SEP sau mỗi trường, tối đa 256 token, không cắt chuỗi. Dùng tokenizer tương ứng với từng encoder. Đóng băng trọng số ở chế độ suy luận. Từ tầng cuối, First lấy vị trí đầu, Mean lấy trung bình các token nội dung, loại CLS, SEP và padding.

Với từng cách gộp, fit StandardScaler và LR riêng trên train (L2, C = 1, LBFGS). Trần số vòng là 1.000, riêng mDeBERTa-v3 dùng 5.000 theo V2 để xử lý hội tụ. Chọn ngưỡng trên validation như bước 7. So sánh 2 mô hình bảng và 8 probe, tổng cộng 10 phương pháp × 2 điều kiện × 3 seed = 60 kết quả địa lý, tức 30 cặp. Đây là bảng so sánh riêng với 60 lượt fit của bản tái dựng.

## Privacy–Utility Trade-off

Với cùng mô hình và seed, tính ΔAUC = AUC Full − AUC Raw trên cùng dòng test cho từng tác vụ. Với LR/HGB, đặt ΔAUC địa lý cạnh ΔAUC churn. Giá trị địa lý âm cho thấy khả năng phân biệt giảm, còn giá trị churn âm cho thấy mất hữu dụng về xếp hạng. Đọc cùng AUC tuyệt đối, AP, F1, balanced accuracy và số lỗi tại ngưỡng đã khóa. Trong so sánh này bốn encoder chỉ có kết quả địa lý. B3 có kết quả giới tính và tuổi trên schema khác, chưa có churn tương ứng.

Báo cáo trung bình và độ lệch chuẩn mẫu qua ba seed. Với địa lý, dùng khoảng 95% từ 200 lần bootstrap ghép cặp phân tầng theo lớp cho từng phương pháp và seed. Khoảng có điều kiện trên mô hình đã fit, chưa hiệu chỉnh đa so sánh. Không lấy trung bình hai cận hoặc coi khoảng chứa 0 là bằng chứng tương đương. Thay đổi nhỏ không xác lập bảo đảm riêng tư vi sai, chống tái định danh hay an toàn triển khai thực tế.

## Đóng góp mở rộng và nguồn bằng chứng

- **Bài báo** đề xuất tám mô-đun, mô hình đe dọa và đối chứng LR/HGB. Bốn Transformer thuộc hướng tương lai ở mục VI.
- **Đồ án đã có** bản tái dựng kèm xác suất validation và kiểm toán ngưỡng. Phân biệt số trong [bảng tham chiếu](paper_reference/) với kết quả tái dựng. Cấu hình nhiễu được đối chiếu hậu nghiệm, chưa xác minh trùng lượt chạy gốc.
- **Đồ án đã mở rộng** sang bốn encoder với hai cách gộp và [so sánh đã kiểm toán](runs/transformer_comparison_final/TRANSFORMER_COMPARISON_FINAL_REPORT.md). [Giao thức chung](TRANSFORMER_COMPARISON_PROTOCOL.md) lập sau khi xem PhoBERT và ViDeBERTa. Việc dùng lại test giới hạn kết luận ở mức thăm dò.
- **Dự kiến** tổng hợp đánh đổi, kiểm toán kiến trúc và xây dựng công cụ tra cứu kết quả theo lộ trình. Chỉ ghi nhận đóng góp cá nhân khi có bằng chứng phân công.

## Cách đọc thuật ngữ trong hồ sơ

Mục II và tài liệu [40]–[42] của bản thảo đề cập Multi-Agent trong tổng quan. Tên kho GitHub cũ trong README là nguồn CSV và gắn với phiên bản XGBoost trước đây. Giữ nguyên URL để truy xuất nguồn. `AGENTS.md` là hướng dẫn Codex, kể cả khi được dẫn trong PHOBERT_PILOT.md và THESIS_PROJECT_ASSESSMENT.md. Nhận định về Transformer trong bản đánh giá cũ phản ánh thời điểm viết. Kiến trúc hiện hành không yêu cầu AI Agent, điều phối hay giao tiếp giữa các tác tử.
