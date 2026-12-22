# Hợp đồng dữ liệu C6.1.0

Nguồn ưu tiên là ../runs/final_research_c6 tính từ dashboard. Bản giải nén độc lập dùng evidence khi thư mục gốc không tồn tại. Có nguồn gốc mà thiếu tệp thì dừng. Ghim SHA-256 manifest b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. Kiểm từng byte audit/audit.json, 13 JSON và 13 schema bằng digest manifest. Đọc audit cho phiên bản và PASS_WITH_LIMITATIONS. Ajv Draft 2020-12 kiểm schema, số dòng, enum, phạm vi, kiểu và required. Không resolve mạng. Chấp nhận null được schema cho phép, không thay bằng 0. Reject số không hữu hạn.

| Topic | Cách sử dụng |
|---|---|
| project_overview | title, mốc tái dựng, số tổ hợp đối chiếu |
| dataset_overview | số dòng, số trường, số dòng đủ điều kiện và outer |
| modular_pipeline_architecture | đếm module và trường có trong hai schema A |
| v1_benchmark | khóa đích/phương pháp/condition/seed, kiểm cặp Full−Raw và metric |
| six_attribute_evaluation | điểm Geographic trung bình seed và sample SD, kiểm trung bình từ B4 |
| experiment_provenance | ID bằng chứng duy nhất, protocol, file, hash và số fold. Không xuất registry |
| v1_vs_v2 | outer ghép theo repeat/fold/task/model, CI AUC, nhóm comparability |
| residual_privacy_assessment | primary, balance/HGB/roc_auc/reference none |
| direct_balance_exposure | statistics.retained |
| scientific_limitations | đếm khoảng phụ có cờ |
| transformer_comparison | kiểm schema, không cộng lại vào B4 |
| privacy_utility_analysis | kiểm schema, không gộp C1–C3 với C5.2 |
| operational_cost | kiểm schema, chưa có biểu đồ chi phí D2 |

Kiểm khóa và phép tính riêng tập trung vào các section dùng để hiển thị. Hai series Geographic lấy trực tiếp mean/std của ba seed, Vitest kiểm SD với mẫu số n−1. C5.2 tính số cặp địa lý có delta âm từ outer. Không tính lại xác suất hay CI. Giữ tách biệt Δ V2−V1 và Δ Full−Raw. Tỷ lệ giữ nhóm số dư nhân 100 một lần. Chỉ xếp hạng mô tả theo Raw trong cùng đích.

Dữ liệu đủ cho hai biểu đồ, không cần CSV runtime. Đối chiếu độc lập với C6/data/summary_120.csv, c52_mean_metrics.csv, c53_direct_balance.csv và c53_primary.csv. Khi mở rộng chỉ thêm adapter nếu có bảng tổng hợp kiểm hash và điều kiện so sánh. Không có bản ghi khách hàng, ID dòng, mapping, split chi tiết, model, đường dẫn máy hay mã bí mật trong projection. Bản sao evidence chỉ dành cho build, có tên tệp tham chiếu tương đối và fingerprint tổng hợp nội bộ của C6.
