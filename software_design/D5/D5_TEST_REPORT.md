# Kiểm thử D5 · 22/12/2026

Test-Dashboard.ps1 chạy thành công trên Windows. Nhật ký đã thay đường dẫn tuyệt đối bằng đường dẫn tương đối ở dashboard/output/d5-tests.log. Ảnh thực tế ở dashboard/output/d5.

| Phạm vi | Kết quả |
|---|---|
| Import | 13 bộ JSON và schema, hash nguồn đạt |
| TypeScript strict và ESLint | Đạt |
| Vitest | 21/21 bài trong 4 tệp |
| Next.js production và static export | Đạt, cả hai route có trong out |
| Playwright D2–D3 | Đạt, 23 ảnh trong regression |
| Playwright D4 | Đạt, 6 thuộc tính và 18 tổ hợp seed riêng lẻ, 13 ảnh trong inference |
| Playwright D5 | Đạt, 21 ảnh trong explore |
| Offline | Duyệt qua máy chủ tĩnh loopback, chặn và ghi nhận mọi yêu cầu ngoài origin. Không có yêu cầu ngoài, lỗi HTTP hoặc lỗi JavaScript được phát hiện |
| Phiên cổng 4173 | HTTP 200, Chrome hiển thị đồ thị Privacy–Utility, tổng quan rủi ro và liên kết trực tiếp kiểm soát số dư |

Đã thử sáng, tối, trình chiếu, 1920 × 1080, 1366 × 768, 1280 × 720 và 390 × 844. Ảnh toàn trang có thể cao hơn viewport. Đã sửa vị trí nhãn tỷ lệ giữ nhóm sát nhau trên mobile, nhãn trục churn và độ rộng thanh proxy. Không phát hiện tràn ngang toàn trang trong các xử lý được kiểm tra. Bảng rộng cuộn trong vùng riêng.

Kiểm tra Enter chuyển mục, Escape thoát trình chiếu, lọc LR và HGB, 15 dòng sau lọc LR, đổi miền trục, zoom, nhãn, tooltip điểm LR lần 1 fold 1, G1–G6, 20 lựa chọn chi phí, URL khi tải lại, 6 đích proxy và liên kết giữa màn hình. Đối chiếu dữ liệu độc lập nằm trong D5_SCIENTIFIC_DATA_AUDIT.md.

Chỉ dùng Chrome qua Playwright và kích thước giả lập. Không thử máy chiếu, điện thoại thật, trình đọc màn hình, trình duyệt khác hoặc ngắt mạng vật lý. Kiểm tra bàn phím có phạm vi, chưa đánh giá toàn bộ WCAG. Không chạy lại thí nghiệm.
