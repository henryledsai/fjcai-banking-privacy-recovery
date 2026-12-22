# Phạm vi tái lập và cách kiểm tra hồ sơ

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

## Nguồn đã kiểm tra

- Dataset SHA-256 a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40 và split lịch sử 65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab. Đã đếm trực tiếp số hàng, cột, ID, ô thiếu, dòng trùng và tỷ lệ nhãn. Đọc chỉ mục phân hoạch để đối chiếu, không đưa chỉ mục vào gói.
- Bản thảo SHA-256 b632aac86e3cea69751fab739295a679ea7ee12e999e3e0d4971f1ece8958029, đối chiếu trực tiếp 122 ô IV–VIII bằng chỉ số lưu sẵn. Seed 42–44, phân tầng theo 2 × địa lý + churn, chia 60/40 rồi chia đôi phần còn lại. Đây là cách tái dựng thứ tự chứ chưa biết ID gốc của tác giả.
- Token tái dựng cấp theo thứ tự xuất hiện đầu trong cột, dùng SeedSequence theo seed, 1 và vị trí. C5.2 dùng thứ tự CSV của train, tách luồng ứng dụng cho tên mới. Giả định seed-and-field của nhiễu đã có lịch sử chọn hậu nghiệm từ giai đoạn phục hồi. Không chọn lại ở C6. Ngưỡng ROC đầy đủ và 0,5, hòa isclose rtol 1e−5, atol 1e−8, gần 0,5 rồi nhỏ hơn.
- Môi trường tái dựng 3.12.0, {'numpy': '2.3.5', 'pandas': '2.2.3', 'scipy': '1.17.0', 'scikit-learn': '1.8.0', 'threadpoolctl': '3.6.0'}. Không dùng phiên bản đó để suy đoán môi trường encoder. [Phiên bản theo kết quả](../data/v1_360.csv).
- C6 kiểm 6,631 hash tệp trong dự án trước và sau, kiểm các manifest B4–C5.3, đối chiếu 360 điểm theo file và số dòng nguồn, 180 cặp cùng CI, 12 ablation, trung bình C3/C4, ghép lại 60 cặp C5.2, số đếm chi phí, trung bình C5.3 và phơi lộ. Dung sai tuyệt đối 10⁻¹² cho điểm, thêm rtol 10⁻¹⁵ cho số dư gốc lớn. Sai khác khoảng 9,31 × 10⁻¹⁰ tại phân vị 99% khoảng 4,69 triệu do thứ tự cộng số thực, không ảnh hưởng chữ số báo cáo.
- Hash chỉ chứng minh tính toàn vẹn so với mốc đã có. Không nạp lại estimator hoặc tạo dự đoán ở C6. Việc tái tạo xác suất là bằng chứng lưu từ C5.2 và C5.3. Không tuyên bố phục hồi mã gốc hoặc đã chạy lại toàn bộ.

## Đọc và xác minh

Mở manifest.json trong gói. Mỗi đường dẫn dùng gốc thư mục giải nén. So SHA-256 của từng tệp với files, sau đó kiểm SHA của ZIP bằng Get-FileHash với tệp .sha256 bên cạnh. Manifest không tự băm chính nó. Bảng evidence_registry dùng dòng có tiêu đề tính là 1. Các đường dẫn nguồn lịch sử tính từ thư mục có AGENTS.md.

Bộ 13 JSON khớp 13 schema Draft 2020-12. Kiểm cục bộ các ràng buộc được phát sinh gồm kiểu, trường bắt buộc, cấm trường lạ, hằng, tập giá trị, giới hạn và số hàng. Không tuyên bố đã kiểm toàn bộ đặc tả Draft. null là thiếu hoặc không áp dụng, trừ right trong khoảng cuối khoảng cách là cận trên mở. [Danh mục 37 phần](../data/dashboard_catalog.csv). Dữ liệu tổng hợp không cần tệp mô hình để xem.
