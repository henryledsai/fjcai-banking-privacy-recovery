# Kiểm thử phát hành D6 · BankPrivacy Lab 1.0.0

Chạy Test-Dashboard.ps1 trên Windows. Nhật ký dashboard/output/d6-tests.log đã rút gọn đường dẫn máy. Ảnh trong dashboard/output/d6 gồm 23 ảnh regression, 13 inference, 21 explore và 34 final. Tổng 91 PNG.

| Phép thử thực hiện | Kết quả quan sát |
|---|---|
| TypeScript strict, ESLint | Không có lỗi |
| Vitest | 25/25 trong 5 tệp. Kiểm toàn bộ 807 khóa và dữ liệu chỉ mục |
| Next production build, static export | Thành công, bảy route ứng dụng |
| Hồi quy D2–D5 | Đạt điều hướng, lọc và đặt lại, URL, thao tác biểu đồ, bảng, CSV, 18 tổ hợp thuộc tính và seed, 20 kịch bản chi phí |
| Playwright D6 | Bảy trang có hộp thoại bằng chứng theo KPI. Thử mở bằng Enter, tìm kiếm rỗng và có kết quả, kiểm hash, đóng bằng Escape, tải lại từng trang, Back/Forward ở trang phương pháp |
| Giao diện | Sáng 1920 × 1080, tối 1366 × 768, trình chiếu 1920 × 1080, 1366 × 768, 1280 × 720 và mobile 390 × 844. Không phát hiện tràn toàn trang hoặc nhãn SVG vượt biên trong các trạng thái đo |
| Liên kết và offline | 39 URL/neo thu thập được qua các trạng thái duyệt. Không có lỗi liên kết trong tập đó. Chặn yêu cầu ngoài origin. Không ghi nhận lỗi console, lỗi trang hoặc HTTP thất bại trong lượt D6 |
| axe-core 4.14.1 | Không có violation theo bốn nhóm quy tắc WCAG 2 A/AA và 2.1 A/AA trên 7 trang mặc định sáng, tối và hộp thoại di động được kiểm tra. Kết quả final/axe.json |
| Thử triển khai | Bản thử giải nén trong thư mục có dấu và khoảng trắng, Start-Dashboard.ps1 -NoBrowser, kiểm 7 trang và hộp thoại bằng Chrome, Stop-Dashboard.ps1 và kiểm cổng đóng |

Đã rà soát thủ công ảnh và logic nhãn, thứ tự điều hướng, focus và thao tác Escape. Đã xử lý phát hiện ban đầu về độ tương phản, tên truy cập nút thuộc tính, bảng cuộn thiếu focus và Escape khi ô tìm kiếm có nội dung. Thử trình duyệt bằng Playwright trên Chrome, không dùng thiết bị vật lý, không đánh giá toàn diện bằng công nghệ hỗ trợ. Offline kiểm ở mức yêu cầu trình duyệt, không ngắt mạng hệ điều hành. Không kiểm thử tự bật cửa sổ trình duyệt mặc định của Windows. Không tuyên bố kiểm thử mọi tổ hợp bộ lọc hoặc mọi liên kết động.
