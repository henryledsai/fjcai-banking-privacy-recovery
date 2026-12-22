# Lộ trình đề nghị sau C6.1.0

Một người phát triển, ngày công 8 giờ, có sẵn máy Windows 11. Các số là dự toán kế hoạch, chưa đo hiệu năng. Môi trường A là CPU 4 lõi, RAM 8 GiB, trống 3 GiB. B là máy build 4–8 lõi, RAM 16 GiB, trống 10 GiB. Không yêu cầu GPU. QA dùng fixture độc lập, không chấm lại nghiên cứu.

| Pha | Phụ thuộc | Ngày công / máy | Đầu ra và cổng nghiệm thu |
|---|---|---|---|
| D1 Architecture Audit and Design | C6 khóa, D1 duyệt | 2–3 A | 14 tài liệu, bốn loại sơ đồ, đối chiếu hash và bảy cờ, ZIP xác minh |
| D2 Backend Foundation and Research Registry | D1 được chấp nhận và duyệt D2 | 4–6 B | FastAPI loopback, phiên, SQLite, 13 cặp hợp lệ, tamper test, OpenAPI phần đọc |
| D3 Modular Pipeline and Protection Services | D2 | 5–7 B | Fixture, worker, V1/A/both, equality cột chung, A không token, cancel và restart an toàn |
| D4 Evaluation and Audit API | D2, schema D3 | 4–5 A | Đủ view, 360/180, cờ và provenance, chặn so sai và inference live |
| E1 Frontend Design System | D1, DTO D2 | 3–4 B | Static export, layout, nhãn nguồn, trạng thái và bàn phím qua Vitest |
| E2 Dashboard and Research Explorer | E1, D4 | 4–6 B | 01–03 và 06 hoạt động, phân trang đủ và đúng scope |
| E3 Interactive Protection Lab | E2, D3 | 4–5 B | 04 với hai nhánh, lỗi, hủy, không rò token hay AUC live |
| E4 Visualization and Scientific Audit | E2, E3, D4 | 5–7 B | 05/07/08, bảng thay thế, interval flags, chi phí và drill-down |
| F1 Integration Testing | D4, E4 | 3–5 B | Pytest + Vitest + Playwright, chạy cả ba kịch bản, fixture lỗi không ảnh hưởng kho |
| F2 Performance and Security Review | F1 | 3–4 A | 20 lần trên máy đích, p95 mở ≤5 s, truy vấn ≤500 ms, both ≤5 s, RSS tổng app ≤2 GiB, không mạng ngoài hoặc rò dữ liệu |
| F3 Packaging and Offline Demo | F2 | 2–4 B và A | Build sạch, kiểm hash, chạy từ đường dẫn có dấu và khoảng trắng, ba lần cold start offline không Node/GPU |
| G1 Graduation Thesis | D1 cho đề cương, F3 cho nghiệm thu | 10–15 A | Đối chiếu yêu cầu trường, truy vết claim, hình thật từ bản chốt, tách đóng góp nghiên cứu và phần mềm |
| G2 Presentation and Defense Preparation | G1, F3 | 3–5 A | Slide, bản sao dự phòng, Q&A về leakage, churn, số dư, tập dượt đủ 3/5/10 phút |

D2–G2 tuần tự 50–73 ngày công, cộng dự phòng khoảng 15% thành 58–84 ngày. Có thể soạn G1 trong khi phát triển, giữ ảnh và kết quả kiểm thử đến F3. Dự toán không gồm thời gian chờ duyệt hoặc nghiên cứu mới. Nếu trễ ưu tiên Explorer và Audit, cắt chi tiết trình chiếu tùy chọn, không bỏ cảnh báo hay kiểm tra nguồn. Không tự chuyển pha.
