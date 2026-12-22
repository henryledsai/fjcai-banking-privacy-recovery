# Lộ trình hoàn thiện đồ án tốt nghiệp

## D6 · BankPrivacy Lab — Interactive Research Dashboard

Quyết định hiện hành ngày 22/12/2026 thay thế kế hoạch backend và live demo trong D1. Chỉ phát triển frontend tĩnh tại [dashboard](dashboard/), đọc dữ liệu tổng hợp C6.1.0 đã kiểm toán. Bảo toàn Research Freeze và tài liệu D1. Không triển khai FastAPI, SQLite, xác thực, upload, pipeline live, suy luận live, huấn luyện, Transformer, GPU, cloud hoặc V3. BankPrivacy Lab v1.0.0 hoàn thiện bảy màn hình. D6 bổ sung [Phương pháp và kiểm toán](software_design/D6/D6_METHODOLOGY_AND_AUDIT_REPORT.md), chỉ mục bằng chứng dùng chung và [gói portable](software_design/BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip). Xem [báo cáo D6](software_design/D6/D6_FINAL_IMPLEMENTATION_REPORT.md). Dừng chờ nghiệm thu tại D6. Chưa chuyển sang Phase E, chưa viết báo cáo tốt nghiệp hoặc tạo slide.

Đọc [phạm vi](software_design/D2/D2_DASHBOARD_SCOPE_REVISION.md) và [hướng dẫn Windows](software_design/D6/D6_WINDOWS_DEPLOYMENT_GUIDE.md). Mở bản offline bằng ` .\dashboard\Start-Dashboard.ps1 `. Các quy trình thực nghiệm phía dưới là lịch sử.

## C6.1.0 · Nghiên cứu thực nghiệm đã khóa

Đọc [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md), [báo cáo tiếng Việt](runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md) và [hồ sơ C6](runs/final_research_c6/READ_ME.md). Giữ Modular Pipeline tám mô-đun. Tách 360 tổ hợp B4 và 12 ablation khỏi validation C4, 120 fit C5.2 và 150 fit mới C5.3. Không cộng lại 30 kết quả địa lý. C5.2–C5.3 là đánh giá nội bộ.

[Đề xuất Phase D](runs/final_research_c6/reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) là hồ sơ lịch sử, đã được D2 thay thế. Ưu tiên xem 13 JSON tổng hợp và kiểm schema. Không tự chạy phần mềm, huấn luyện, chấm lại test hoặc tạo embedding. Các hướng dẫn thí nghiệm phía dưới là tài liệu lịch sử.

Còn lại sau phê duyệt gồm kiểm toán kiến trúc, backend, giao diện, kiểm thử tích hợp, demo, luận văn và bảo vệ.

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

Mốc rà soát 21/12/2026 · [Phạm vi chính thức](PROJECT_SCOPE.md) · [Hướng dẫn dự án](README.md)

Trạng thái dựa trên hồ sơ trong dự án. “Đã có” chỉ phần có bằng chứng lưu sẵn. “Một phần” chỉ phần có đầu vào hoặc chức năng đã triển khai nhưng còn thiếu sản phẩm nghiệm thu. “Chưa xác nhận” nghĩa là chưa tìm thấy bằng chứng hoàn thành trong dự án.

## Nền tảng đã có

| Hạng mục | Bằng chứng | Giới hạn |
|---|---|---|
| Phạm vi | Đã đối chiếu bản thảo và ghi nhận tám mô-đun trong PROJECT_SCOPE.md | Tên tiếng Việt còn dự kiến |
| Tái dựng LR/HGB | [Báo cáo](runs/final_reconstruction/FINAL_RECONSTRUCTION.md) ghi nhận 9 kiểm thử, 60 lượt fit, 108 dòng chỉ số | Còn sai khác ngưỡng và số đếm Full so với bài |
| So sánh địa lý sáu họ | [Kiểm toán đã lưu](runs/transformer_comparison_final/audit_summary.csv) đạt cho 60 AUC và 30 khoảng ghép cặp | Không có kết quả churn cho bốn encoder |

## Nhánh mở rộng đã phê duyệt · Multi-Attribute Inference Evaluation

| Mốc | Trạng thái | Điều kiện tiếp tục |
|---|---|---|
| B1 · Khả thi và rò rỉ | [Đã kiểm toán](MULTI_ATTRIBUTE_B1_AUDIT.md) | Dừng trước pilot cục bộ có tên. Kết quả tra cứu proxy tách khỏi nhánh B1.1–B3. |
| B1.1 · Kiểm soát tên | [Hoàn tất 24 lượt validation](MULTI_ATTRIBUTE_B1_1_REPORT.md) | Bỏ tên và token tên, giữ 14 trường chung. Kết quả tra cứu tên thuộc nhánh A riêng. |
| B2 · LR/HGB chính thức | [Hoàn tất 24/24 tổ hợp](MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT.md) | [Kiểm toán đạt](runs/multi_attribute_b2_official/audit.json) cho 384.000 xác suất mỗi tập, 24 ngưỡng và 12 CI. [Giao thức](MULTI_ATTRIBUTE_B2_PROTOCOL.md) và kết quả test đã khóa. |
| B3 · Transformer | [Hoàn tất 96 probe](MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md) | [Kiểm toán đạt](runs/multi_attribute_b3/audit.json). Đã đưa vào B4. |
| B3.1 · Phương án B | [Đã kiểm toán khả thi](EXTENDED_ATTRIBUTE_FEASIBILITY_REPORT.md) | Đã duyệt nghiên cứu bốn mã không gán ngữ nghĩa, 10 nghề và nhóm số dư tương đối. |
| B3.2 · Pilot | [Hoàn tất 36 chính](EXTENDED_ATTRIBUTE_B3_2_PILOT_REPORT.md) và [12 đối chứng](MONTHLY_IR_ABLATION_PILOT_REPORT.md) | [Kiểm toán đạt](runs/extended_attribute_b3_2/audit.json). Chỉ train và validation, chưa chấm test. |
| B3.3 · LR/HGB | [Hoàn tất 36/36 chính](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md) và [12/12 đối chứng](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md) | [Kiểm toán đạt](runs/extended_attribute_b3_3_official/audit.json) cho 48 pipeline, 768.000 dòng dự đoán, 18 + 12 + 6 cặp và 12 hiệu phụ. |
| B3.4 · Lượt gốc | [134/144 probe](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md), 63 cặp | Giữ hồ sơ của 10 lượt không hội tụ. |
| B3.4.1 · Phục hồi | [B3.4.1 V2](EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md) đã phục hồi 10/10 lượt thiếu. [B3.4 hợp nhất](EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md) đạt **144/144** probe, 72 cặp chính và 48 cặp phụ. Toàn dự án đạt **360/360** tổ hợp chính và 180 cặp chính. Giữ riêng 12 ablation. [Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md) đã thực hiện. | [Kiểm toán hợp nhất](runs/extended_attribute_b3_4_complete/audit.json) |
| B4 · Tổng hợp | Hoàn tất bảy báo cáo, 31 hình và dữ liệu dashboard | [Hồ sơ kiểm toán](runs/multi_attribute_b4_final/audit/audit.json) |

## Các giai đoạn còn lại

| Giai đoạn | Trạng thái | Việc còn lại và điều kiện nghiệm thu |
|---|---|---|
| 1. Privacy–Utility Trade-off Analysis | Hoàn tất C1 và C2 | [Sáu điểm](runs/privacy_utility_c1_c2/data/privacy_utility_6.csv), [96 đối chứng](runs/privacy_utility_c1_c2/data/component_contrasts.csv) và [kiểm toán](runs/privacy_utility_c1_c2/audit/audit.json). C3 đã hoàn tất chẩn đoán validation. |
| 2. Modular Pipeline Architecture Audit | Một phần, đã có sơ đồ và kiểm toán kết quả | Lập ma trận tám bước, hàm thực thi, đầu vào, đầu ra, điều kiện lỗi và bằng chứng kiểm thử. Kiểm tra loại nhãn và khóa, thứ tự dòng, bốn cặp tương đương, tiền xử lý trên train, ngưỡng trên validation và giới hạn dữ liệu xuất. Ghi rõ từng mục đạt, chưa đạt hoặc thiếu bằng chứng. |
| 3. Hoàn thiện backend | Một phần, có CLI và mã báo cáo | Sau bước 1–2, thống nhất cấu trúc dữ liệu trả về cho danh sách lượt chạy, chỉ số, khoảng và nguồn. Đề xuất lớp đọc chỉ đọc trên kết quả có sẵn. Kiểm tra thiếu tệp, trùng khóa và tổ hợp không hỗ trợ. Không trả PII hay kích hoạt huấn luyện khi tra cứu. |
| 4. Giao diện trực quan | Chưa xác nhận hoàn thành | Sau khi chốt dữ liệu backend, thiết kế bộ lọc mô hình, seed, tác vụ và điều kiện. Hiển thị Raw/Full, độ bất định và nguồn số liệu. Ghi rõ thiếu dữ liệu churn của encoder, không điền 0. Đối chiếu từng màn hình với bảng nguồn. |
| 5. Kiểm thử tích hợp | Chưa xác nhận toàn tuyến | Kiểm thử đường đi từ bản sao dữ liệu mẫu qua backend tới giao diện. Bao phủ LR/HGB hai tác vụ, probe địa lý, lỗi thiếu dữ liệu và sai thứ tự dòng. Nghiệm thu khi số hiển thị khớp nguồn theo quy tắc làm tròn, không lộ PII và tệp gốc không đổi. |
| 6. Báo cáo tốt nghiệp | Một phần, có báo cáo thực nghiệm thành phần | Soạn phương pháp từ bước 1–2, bổ sung hệ thống và kiểm thử sau bước 5. Tách số bài báo, tái dựng và mở rộng. Giải thích sai khác Full, lựa chọn hậu nghiệm, test dùng lại và phạm vi đóng góp cá nhân. Kiểm tra nguồn từng bảng, hình và kết luận. |
| 7. Chuẩn bị bảo vệ | Chưa xác nhận hoàn thành | Chuẩn bị slide, kịch bản demo từ kết quả lưu và bản dự phòng ngoại tuyến. Diễn tập giải thích giới hạn suy luận, token giữ quan hệ bằng nhau, CI chứa 0 và churn hồi cứu. Hoàn tất khi demo đối chiếu được một cặp Raw/Full và trả lời được các câu hỏi trên. |

**Dừng sau C5.1.** Chờ đánh giá trước C5.2.
