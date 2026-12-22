# Nạp bằng chứng C6.1.0

## Biên bản chỉ đọc ngày 22/12/2026

- runs/final_research_c6/audit/audit.json ghi PASS_WITH_LIMITATIONS. So khớp byte bằng SHA-256 cho 6.631/6.631 mục trong audit/historical_hashes.json và 112/112 mục manifest.json. Năm hướng dẫn gốc cùng RESEARCH_FREEZE.md khớp audit.json, giữ nguyên dù câu chờ duyệt D là trạng thái lịch sử.
- SHA-256 chỉ mục lịch sử là 9dfef0af4db98c4f059044a6b7987e89ac55592146bbf779f6a6dc74aca1b6a5. Manifest C6 là b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. ZIP C6 khớp sidecar 398bb546af8c66c81c3347b5964b14de9b3d7e4997bba146264c72dbc0524cc4. DOCX chỉ kiểm hash, khớp b632aac86e3cea69751fab739295a679ea7ee12e999e3e0d4971f1ece8958029.
- 13/13 JSON qua kiểm tra đệ quy với schema tương ứng. Kiểm const, type kể cả nullable, enum, required, tập khóa chính xác, min/max, items và số hàng. Dùng bộ kiểm độc lập theo các từ khóa thực có, không xác nhận bằng thư viện Draft 2020-12 đầy đủ. Không tính lại metric.

## Quy trình tích hợp

D2 ghim digest manifest trong bản phát hành tin cậy. Kiểm phiên bản, manifest, từng cặp dashboard/{topic}.json và dashboard/{topic}.schema.json bằng byte gốc trước khi parse. Cấm tham chiếu mạng, khóa lặp và số không hữu hạn. Dùng validator Draft 2020-12 cục bộ, kiểm cả schema, đối chiếu topic và scope, khóa tự nhiên và số dòng dưới đây. Schema có minItems = maxItems nên kiểm nguyên tài liệu trước lọc. Chỉ công bố snapshot bất biến sau khi toàn bộ hợp lệ. Mismatch chặn toàn bộ query nghiên cứu, báo mã chi tiết nội bộ, không fallback phiên bản cũ.

| Topic | Section và số hàng | Nơi dùng và bẫy |
|---|---|---|
| project_overview | overview 1, inventory 19 | 01, không cộng fit qua pha |
| dataset_overview | dataset 1 | 02, 80.000 × 26, loại hợp test 38.990 còn 41.010 |
| modular_pipeline_architecture | modules 8, release 31, controlled 20 | 03/04, release là danh mục trường, không phải 31 đầu ra |
| v1_benchmark | results 360, pairs 180, ablation 4 | 06, 4 tổng hợp × 3 seed = 12 ablation riêng |
| six_attribute_evaluation | scores 120, paired 60, schemas 92 | 05/06, trung bình ba seed, không nhân lần nữa |
| transformer_comparison | scores 96, contrasts 132, forward 4 | 06, First/Mean, thời gian lịch sử |
| privacy_utility_analysis | test 6, components 32, diagnostic 42 | 07, tách C1–2 khỏi C3 |
| v1_vs_v2 | validation 8, outer 60, ci 24, transitions 12, pareto 2, comparability 26 | 07, C4 có 48 cấu hình gốc, C5.2 có 120 fit |
| residual_privacy_assessment | primary 30, secondary 30, classes 110, proxy 160 | 05, C5.3 có 150 fit mới và 30 địa lý dùng lại |
| direct_balance_exposure | folds 15, distance 90, statistics 18 | 05/07, right null là mở, CI Spearman bị loại |
| operational_cost | cost 20 | 07, mô phỏng FP=1, FN theo ratio, không tiền thật |
| experiment_provenance | registry 954, inventory 19, splits 15 | 08, chỉ mục kết quả, không phát hash hoặc file |
| scientific_limitations | claims 21, flagged_intervals 7 | 08 và cờ tại điểm liên quan |

## Ràng buộc truy vết

Từ view giữ topic, section, khóa nghiệp vụ và scope. Ánh xạ nội bộ theo phase, task/target chuẩn hóa bằng bảng duyệt, method, condition, population, seed hoặc repeat/fold, metric và protocol. Dùng result_key, origin và origin_line nội bộ xác định tái sử dụng, không đếm alias. Không ghép theo số điểm bằng nhau. Tổng hợp nhiều nguồn mở danh sách đã lọc, nếu không duy nhất chỉ dẫn đến báo cáo pha. Bản báo cáo tra từ danh mục 12 tiêu đề C6 đã duyệt. Không cần phục vụ Markdown, đường dẫn hoặc toàn bộ registry thô.

D2 kiểm khóa B4 (target, method, condition, seed), cặp bỏ condition. Xác nhận 6 × 10 × 2 × 3 và 180 cặp, không cộng pilot, fine-tuning hay 10 probe phục hồi như fit mới. Dùng 47/122 khi trình bày tái dựng, không gán mã gốc. Chỉ địa lý có đối chiếu trực tiếp V1–A trong sáu đích. Churn là tác vụ hồi cứu riêng. Không suy ra Δ từ B4 và C5.3.

## Danh mục tài liệu đối chiếu

Tên tệp báo cáo tính từ runs/final_research_c6/reports. Số byte giúp nhận diện bản đọc tại D1. Các hướng dẫn tái dựng cũ không được thực thi.

| Tài liệu | Byte | Tiêu đề nguồn |
|---|---:|---|
| AGENTS.md | 3395 | Thesis guidance for Codex |
| RESEARCH_FREEZE.md | 3642 | RESEARCH FREEZE · C6.1.0 |
| CODEX_START.md | 1691 | Bắt đầu phiên làm việc với Codex |
| README.md | 16788 | A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation |
| PROJECT_SCOPE.md | 18964 | Phạm vi chính thức của đồ án tốt nghiệp |
| THESIS_ROADMAP.md | 13829 | Lộ trình hoàn thiện đồ án tốt nghiệp |
| C6_FINAL_RESEARCH_REPORT.md | 16231 | Đánh giá khả năng suy luận thuộc tính trên dữ liệu ngân hàng tổng hợp |
| C6_LIMITATIONS_AND_FUTURE_WORK.md | 2023 | Giới hạn và câu hỏi còn mở |
| C6_PAPER_VS_THESIS_COMPARISON.md | 3940 | Bản thảo, bản tái dựng và phần mở rộng |
| C6_PIPELINE_V2_SYNTHESIS.md | 4393 | Từ chẩn đoán thành phần đến Candidate A |
| C6_PRIVACY_UTILITY_FINAL_REPORT.md | 4691 | Đánh đổi giữa suy luận địa lý và churn hồi cứu |
| C6_REPRODUCIBILITY_REPORT.md | 3420 | Phạm vi tái lập và cách kiểm tra hồ sơ |
| C6_RESEARCH_EVIDENCE_REGISTRY.md | 4403 | Sổ bằng chứng nghiên cứu |
| C6_RESIDUAL_PRIVACY_FINAL_REPORT.md | 6509 | Rủi ro còn lại và điều kiện so sánh |
| C6_SCIENTIFIC_CLAIMS_AUDIT.md | 5161 | Kiểm toán lập luận khoa học |
| C6_THESIS_CONTRIBUTIONS.md | 2116 | Đóng góp và mức độ phù hợp với đồ án |
| C6_V1_BENCHMARK_SYNTHESIS.md | 4837 | V1 · Suy luận theo thuộc tính và biểu diễn |
| PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md | 4831 | Phase D · Đề xuất phần mềm chạy cục bộ |
