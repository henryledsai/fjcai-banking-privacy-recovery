# Bắt đầu phiên làm việc với Codex

## D6 · BankPrivacy Lab — Interactive Research Dashboard

Quyết định hiện hành ngày 22/12/2026 thay thế kế hoạch backend và live demo trong D1. Chỉ phát triển frontend tĩnh tại [dashboard](dashboard/), đọc dữ liệu tổng hợp C6.1.0 đã kiểm toán. Bảo toàn Research Freeze và tài liệu D1. Không triển khai FastAPI, SQLite, xác thực, upload, pipeline live, suy luận live, huấn luyện, Transformer, GPU, cloud hoặc V3. BankPrivacy Lab v1.0.0 hoàn thiện bảy màn hình. D6 bổ sung [Phương pháp và kiểm toán](software_design/D6/D6_METHODOLOGY_AND_AUDIT_REPORT.md), chỉ mục bằng chứng dùng chung và [gói portable](software_design/BANKPRIVACY_LAB_v1.0.0_PORTABLE.zip). Xem [báo cáo D6](software_design/D6/D6_FINAL_IMPLEMENTATION_REPORT.md). Dừng chờ nghiệm thu tại D6. Chưa chuyển sang Phase E, chưa viết báo cáo tốt nghiệp hoặc tạo slide.

Đọc [phạm vi](software_design/D2/D2_DASHBOARD_SCOPE_REVISION.md) và [hướng dẫn Windows](software_design/D6/D6_WINDOWS_DEPLOYMENT_GUIDE.md). Mở bản offline bằng ` .\dashboard\Start-Dashboard.ps1 `. Các quy trình thực nghiệm phía dưới là lịch sử.

## C6.1.0 · Nghiên cứu thực nghiệm đã khóa

Đọc [RESEARCH_FREEZE.md](RESEARCH_FREEZE.md), [báo cáo tiếng Việt](runs/final_research_c6/reports/C6_FINAL_RESEARCH_REPORT.md) và [hồ sơ C6](runs/final_research_c6/READ_ME.md). Giữ Modular Pipeline tám mô-đun. Tách 360 tổ hợp B4 và 12 ablation khỏi validation C4, 120 fit C5.2 và 150 fit mới C5.3. Không cộng lại 30 kết quả địa lý. C5.2–C5.3 là đánh giá nội bộ.

[Đề xuất Phase D](runs/final_research_c6/reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) là hồ sơ lịch sử, đã được D2 thay thế. Ưu tiên xem 13 JSON tổng hợp và kiểm schema. Không tự chạy phần mềm, huấn luyện, chấm lại test hoặc tạo embedding. Các hướng dẫn thí nghiệm phía dưới là tài liệu lịch sử.

Mở thư mục chứa `main.py` và `AGENTS.md` trong VS Code. Có thể dùng lời nhắc sau.

> Đọc AGENTS.md, PROJECT_SCOPE.md, THESIS_ROADMAP.md và README.md. Xác định giai đoạn liên quan đến yêu cầu hiện tại. Giữ kiến trúc Modular Pipeline tám mô-đun. Phân biệt kết quả LR/HGB trong bài báo, bản tái dựng và phần mở rộng bốn Transformer cho địa lý. Dùng báo cáo và bảng đã kiểm toán để đối chiếu. Chỉ thực hiện phần việc được giao, ghi rõ nguồn và giới hạn.

Các lệnh trong README phục vụ tái dựng khi có yêu cầu riêng. RECOVERY.md là hồ sơ phục hồi trước đây. Không tự tìm lịch sử máy, cài môi trường, chạy huấn luyện hay ghi đè kết quả khi mở dự án.
