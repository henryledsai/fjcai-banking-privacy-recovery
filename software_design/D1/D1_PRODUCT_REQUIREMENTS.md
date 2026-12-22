# PRD · BankPrivacy Lab

Mục tiêu bảo vệ đồ án là giúp hội đồng kiểm tra một nhận định từ đầu vào tổng hợp, qua chính sách bảo vệ, đến bằng chứng có giới hạn. Người trình bày thao tác, hội đồng đọc và truy vấn, người kiểm toán lần về nguồn. Bản cơ bản chạy offline, không dự đoán từng người. Tất cả chức năng dưới đây là yêu cầu tương lai. Route viết sau /api/v1, section và series theo hợp đồng.

## 01 · Overview

- Hội đồng cần nhận diện câu hỏi, phiên bản và mức xác nhận trong 20 giây. Hiện tên đề tài, PASS_WITH_LIMITATIONS, tổng hợp 80.000 dòng, 8 bước, 360 tổ hợp, 180 cặp và lối vào Lab.
- Lọc pha trên bảng inventory gồm phạm vi, cấu hình, fit mới, tái sử dụng. Dòng thời gian phân biệt bài báo, tái dựng, B4, C4 và C5. GET /system, /overview, /dataset/metadata đọc project_overview và dataset_overview.
- Rỗng bộ lọc cho xóa lọc. Đang nạp hiện khung tiêu đề. Sai manifest khóa các số và dẫn tới trạng thái hệ thống.
- Đạt khi nhìn thấy 47/122 kèm chữ tái dựng, 12 ablation riêng, không tổng cộng các pha và mở được 02/08.

## 02 · Dataset Explorer

- Người trình bày giải thích dữ liệu tổng hợp, phân bố địa lý 40.148 dương và churn 14.400 dương. Thanh tỷ lệ lớp với mẫu số 80.000. Sơ đồ loại hợp test còn 41.010 dòng.
- Chọn 1–10 dòng mẫu, lọc nhóm trường tại client. Bảng preview chỉ bốn trường số. GET /dataset/metadata từ dataset_overview, /dataset/preview từ fixture, /pipeline/architecture section release cho danh mục.
- Thiếu fixture giữ metadata và vô hiệu nút chạy. Trong lúc đọc che bảng cũ. Lỗi kiểm tra fixture hiển thị mã và cho trở về Explorer.
- Đạt khi hai nguồn có nhãn riêng, không có ID, digest, địa chỉ, tên hoặc nhãn từng dòng. Chuyển 04 chỉ mang số dòng.

## 03 · Modular Privacy Pipeline

- Hội đồng kỹ thuật xem khác biệt V1/A. Chọn Full, A hoặc đối chiếu, lọc bước và trường. Sơ đồ tám nút mở bảng nguồn, xử lý, cha, trạng thái, lý do.
- GET /pipeline/architecture dùng modules, release, controlled của modular_pipeline_architecture. Phân biệt thiết kế với lịch sử job.
- Không khớp trường hiện xóa lọc. Chờ đủ ba section mới tô trạng thái. Sai số nút hoặc thứ tự khóa sơ đồ.
- Đạt khi A hiển thị không token, loại ID trước băm, 17+3 và chú giải nhánh 18. Không vẽ thêm mô-đun thứ chín.

## 04 · Data Protection Lab

- Người trình bày chọn seed, số dòng, V1, A hoặc cả hai. POST /pipeline/v1, /pipeline/v2 hoặc /protection/demo, GET /jobs/{handle} và POST /jobs/{handle}/cancel. Fixture và worker là nguồn live.
- Bảng theo trường gồm trước, V1, A, lý do. Lọc thay đổi, loại bỏ, dẫn xuất. Thanh nhóm đếm hành động và danh sách tám trạng thái cho từng nhánh. Chỉ hiện số được duyệt, token chỉ ghi “Đã token hóa”.
- Ban đầu chưa chạy. Đang chờ hiển thị hàng đợi và hủy, không tự tạo phần trăm. Khi lỗi hoặc hết hạn xóa kết quả cũ, cho tạo job mới có chủ ý.
- Đạt khi 26/20 cột nội bộ, 20 cột chung khớp, A không gọi tokenizer, bước 7 bỏ qua, không có AUC live. Nút xem nghiên cứu mở 05 kèm thông báo đổi nguồn.

## 05 · Attribute Inference

- Hội đồng khoa học chọn một trong sáu đích, phương pháp, condition và pha. Bảng metric, baseline, số seed/fold và schema. Biểu đồ điểm và CI khi có, bảng lớp cho đa lớp.
- GET /inference/results dùng six_attribute_evaluation, /residual-privacy dùng residual_privacy_assessment và direct_balance_exposure. /audit cho cờ. Hai tab B4 và C5.3 riêng.
- Rỗng báo không có phép so sánh tương thích. Đang tải giữ tên đích, bỏ điểm cũ. Nếu thiếu schema ẩn phép so sánh và nêu lý do.
- Đạt khi occupation, married dùng Macro F1, bốn đích nhị phân dùng ROC AUC. Phân biệt majority, prior, random và 30 điểm địa lý dùng lại. Không gán kết quả vào mẫu vừa chạy.

## 06 · Model Benchmark

- Người phản biện kiểm từng phương pháp. Lọc đích, seed, Raw/Full, pooling, họ. Heatmap điểm cùng metric, biểu đồ cặp Full−Raw và bảng method, seed, score, khoảng, recovery. Bảng forward tách chi phí encoder.
- GET /models/comparison đọc v1_benchmark và transformer_comparison, /inference/results cho số trung bình. Tab ablation tách riêng.
- Không có cặp thì không vẽ Δ. Hiển thị tiến độ nạp trang. Thiếu trang báo chưa đủ dữ liệu và khóa xếp hạng.
- Đạt khi duyệt đủ 360 khóa, 180 cặp, 10 phương pháp thuộc 6 họ, 4 hàng ablation tổng hợp. Không cộng 96 hàng frozen hoặc lấy hiệu hai cực đại khác phương pháp.

## 07 · Privacy–Utility Analysis

- Hội đồng xem giảm suy luận địa lý và churn hồi cứu. Chọn pha, LR/HGB, repeat/fold, chính sách ngưỡng A/B và tỷ lệ FN/FP. Scatter từng fold có trục zero, bảng Δ và CI, bảng FP/FN và chi phí trên 1.000. Ô số dư mở 05.
- GET /privacy-utility dùng privacy_utility_analysis, v1_vs_v2. GET /operational-cost dùng operational_cost, /residual-privacy dùng direct_balance_exposure. Không trộn test, validation và outer.
- Rỗng khi chọn cặp không hợp lệ, giải thích điều kiện. Chờ dữ liệu giữ trục trống. Thiếu comparability thì tắt so sánh.
- Đạt khi C5.2 cho 30/30 cặp địa lý giảm, không kết luận churn tương đương. Tỷ lệ chi phí 1,2,5,10,20 và policy ngưỡng A/B độc lập tên Candidate A.

## 08 · Research and Audit

- Người kiểm toán tra pha, tác vụ, phương pháp, chỉ số, mức hỗ trợ và cảnh báo. Bảng provenance, tiêu đề báo cáo, claim, điều được nói và cần tránh. Timeline lineage và biểu đồ điểm ngoài khoảng có bảng đọc đầy đủ.
- GET /experiments/provenance, /audit, /reports dùng experiment_provenance, scientific_limitations và danh mục manifest.
- Không có khóa duy nhất hiện phạm vi tổng hợp. Đang nạp hiển thị số trang. Sai integrity hiện thông báo khóa, không gán PASS.
- Đạt khi tra được 954 dòng bằng chứng qua phân trang, 21 claim, 12 báo cáo, 6 ECE và 1 Spearman, có nút quay lại đúng bộ lọc, không xuất path/hash.
