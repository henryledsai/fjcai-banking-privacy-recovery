# Biên bản kiểm thử D2 · 22/12/2026

Windows PowerShell, Node 26.13.0, npm 11.20.0, Chrome qua Playwright 1.66.1. Kiểm thử bằng Test-Dashboard.ps1 tại dashboard.

| Phép kiểm | Kết quả thực tế |
|---|---|
| Kiểm hash | 6.631/6.631 mục lịch sử, 112/112 tệp manifest C6, freeze và 14 tài liệu D1 khớp. Năm hướng dẫn gốc được cập nhật có chủ đích |
| Import | 13 JSON và 13 schema qua digest và Ajv 2020, đúng C6.1.0 |
| TypeScript strict, ESLint | Qua tsc --noEmit và eslint src scripts tests |
| Vitest 4.1.12 | 6/6 qua. KPI, lỗi khóa/schema/số, SD mẫu, miền trục, 18/20 trường và định dạng tiếng Việt |
| Đối chiếu độc lập | 20 mean và SD Geographic so summary_120. AUC LR/HGB cả hai đích và pipeline so c52_mean_metrics. Trung bình 15 retained và HGB balance so c53_direct_balance và c53_primary. Dung sai 10⁻¹² |
| Build Next 16.5.3 | Production webpack thành công, static export đủ bảy route nghiệp vụ |
| Playwright | Chrome mở trực tiếp bảy route, click từ menu và quay lại, toggle Raw/LR, hover HGB, bảng 10 phương pháp, theme, sidebar, trình chiếu và Escape. Không HTTP lỗi hay yêu cầu ra ngoài loopback trong phiên thử |
| Responsive | 2 SVG mỗi màn hình, bề rộng trang không vượt viewport, không phát hiện text SVG ngoài vùng plot. Kiểm tra trực quan ảnh sau chỉnh sửa |
| PowerShell | Start và Stop chạy ở Offline cổng 4173 và Development cổng 4195 với -NoBrowser. Kiểm tra build và server tĩnh riêng |

## Ảnh Chrome thật trong dashboard/output/playwright

light.png và dark.png 1920×1080, laptop.png 1366×768, collapsed.png và presentation.png 1536×864, tablet.png 820×1180, mobile.png chụp toàn trang ở viewport 390×844. full.png bổ sung toàn trang desktop.

## Lỗi đã xử lý và giới hạn

Sửa import Fontsource sang index.css. Lần smoke đầu phát hiện sáu lỗi prefetch 404 của Next export trên Windows. Thêm bước tạo alias và xác nhận lại qua chuyển route thật. Giảm khoảng trống màn hình thấp, chỉnh mật độ tick mobile và độ dài nhãn KPI. Đã rà out cho dấu vết đường dẫn máy và trường riêng tư đã biết.

Kiểm tra offline bằng chặn request ngoài origin trong trình duyệt, không ngắt mạng hệ điều hành. Không kiểm thử trên máy chiếu vật lý, Safari hay thiết bị di động thật. Setup sử dụng npm ci, phiên xây dựng dùng npm install khóa chính xác. npm cảnh báo ESLint 9 đã hết hỗ trợ, đây là phụ thuộc kiểm thử, cần rà nâng cấp tương thích trong lần bảo trì. Không kiểm thử mô hình hoặc chạy lại thực nghiệm.
