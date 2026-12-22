# Chỉ mục bằng chứng

Chọn số gạch chân chấm hoặc nút Bằng chứng trong thanh trên. Gõ các từ khóa phân cách bằng khoảng trắng, chọn bản ghi, đọc phạm vi, giao thức, mẫu, giá trị, cận và hash. Thử geographic logistic raw 42 results, balance HGB, spearman. Chỉ mục mảng JSON bắt đầu từ 0. Nút Escape đóng hộp thoại.

| Tệp trong dashboard/evidence/dashboard | Vai trò | Bản ghi chỉ mục |
|---|---|---:|
| dataset_overview | Quy mô và phân hoạch | 4 |
| project_overview | Tổng hợp và khớp bản thảo | 5 |
| modular_pipeline_architecture | Tám trách nhiệm | 8 |
| v1_benchmark | 3 phép đếm, 360 điểm và 180 hiệu ghép | 543 |
| six_attribute_evaluation | Trung bình theo đích, phương pháp, điều kiện | 120 |
| v1_vs_v2 | 4 đối chiếu × V1, V2 và hiệu | 12 |
| operational_cost | 20 kịch bản × 3 giá trị | 60 |
| direct_balance_exposure | Điểm trực tiếp có CI chính tắc trong JSON | 18 |
| residual_privacy_assessment | 6 đích × 5 phương pháp | 30 |
| scientific_limitations | Cảnh báo ECE và Spearman | 7 |
| experiment_provenance | Registry và fingerprint, chỉ dùng làm nguồn đối chiếu | 0 |
| privacy_utility_analysis | Thành phần và nhóm trong màn hình 05 | 0 |
| transformer_comparison | Đối chiếu encoder | 0 |

Tổng 807 mục. Các tệp có đuôi .json và .schema.json. Hộp thoại hiển thị SHA-256 của JSON nguồn đã kiểm lúc dựng, không băm lại tệp mỗi lần nhấp. Manifest phát hành bao phủ tệp trong ZIP. Manifest C6 nằm trong evidence và còn tham chiếu nhiều tệp không phân phối. history-index.json chỉ chứa hash 5 CSV lịch sử của điểm B4. Dòng nguồn trong hộp thoại trỏ tới tệp lịch sử, không coi chúng là tệp được đóng gói.

Bảng phụ trong evidence/data gồm c1_2_representation_mapping, c3_feature_groups, c3_token_linkability_summary, c52_mean_metrics. baselines.csv là bảng đối chứng tổng hợp. Không có dữ liệu khách hàng, split indices, fitted model hoặc embedding.
