# Kịch bản bảo vệ offline

Đây là kịch bản sau F3, chưa phải demo chạy được ở D1. Chuẩn bị trước giờ bằng bản phát hành đã kiểm hash, tắt mạng, nguồn điện ổn định, mở localhost, xác nhận snapshot và fixture sẵn sàng, zoom phù hợp máy chiếu. Không có GPU, checkpoint hoặc thao tác fit. Chọn ba hàng đầu fixture và seed 42. Mốc dưới đây là thời lượng tính bằng giây cho từng đoạn.

| Đoạn và màn hình | 3 phút | 5 phút | 10 phút | Lời dẫn và thao tác |
|---|---:|---:|---:|---|
| 1 · 01 | 15 | 25 | 45 | Nếu bỏ định danh, còn đoán được thuộc tính nào? Nêu tên đề tài, dữ liệu tổng hợp và phạm vi nội bộ |
| 2 · 02 | 15 | 20 | 50 | Mở bốn trường số. Phân biệt 80.000 dòng và 41.010 dòng đủ điều kiện đánh giá nội bộ |
| 3 · 03 | 15 | 30 | 60 | Đi dọc tám bước, dừng ở policy và loại khóa, giải thích hai bước cuối thuộc nghiên cứu |
| 4 · 04 | 15 | 25 | 50 | Chạy V1 Full. Chỉ vào trường token hóa, balance nhiễu và dấu đã loại ID |
| 5 · 04 | 15 | 25 | 50 | Chạy A cùng seed và mẫu, chỉ G1/G2 vắng mặt, không token, 17 nguồn |
| 6 · 04 | 15 | 25 | 55 | Đặt hai kết quả cùng tham số cạnh nhau, xem balance_income_ratio và 20 cột chung. Không đọc tên hoặc token |
| 7 · 05/06 | 20 | 35 | 80 | Chuyển nguồn sang lịch sử. B4 HGB địa lý Raw 0,586771, Full 0,586649 trung bình ba seed. Bản dài mở một cặp cùng seed và bảng frozen |
| 8 · 07 | 25 | 45 | 85 | C5.2 LR địa lý Δ −0,046247, churn +0,000235 với CI chứa 0. Bản dài đổi ratio 1→5, giải thích chi phí giả định và ngưỡng |
| 9 · 05 | 25 | 35 | 65 | A 20 trường giữ nhóm số dư 99,7456% lượt. Chặn balance và tỷ số còn 18, HGB AUC 0,934991. Nêu khác biệt phơi lộ trực tiếp và suy luận nhóm |
| 10 · 08 | 20 | 35 | 60 | Mở bảy cảnh báo, nêu không tương đương churn, chưa xác nhận độc lập, không DP. Bản dài truy claim và đối chiếu 47/122 ô |
| Tổng | 180 | 300 | 600 | Dừng tại giới hạn và mời phản biện |

~~~mermaid
flowchart LR
 O[01 Vấn đề] --> D[02 Mẫu] --> P[03 Tám bước]
 P --> C{Fixture hợp lệ?}
 C -->|Có| V[04 V1 rồi A] --> B[So sánh]
 C -->|Không| M[Minh họa có nhãn]
 M --> H[05 Kết quả lịch sử]
 B --> H --> K[06 Benchmark] --> U[07 Đánh đổi] --> R[05 Số dư] --> A[08 Giới hạn]
~~~

Bản 3 phút dùng một lệnh both cho đoạn 4–5 và giải thích từng nhánh theo thứ tự. Bản 5 phút chạy riêng, bản 10 phút mở thêm schema và cờ phục hồi. Khi quá 10 giây không có kết quả, hủy và dùng bảng tĩnh ghi rõ “Ví dụ minh họa”, không giả thành công. Thiếu fixture bỏ live, nói rõ phần chưa thực hiện. Nếu snapshot lỗi dừng trình bày số từ app, chỉ dùng báo cáo dự phòng đã kiểm độc lập và nêu nguồn. Không tự phục hồi bằng chạy lại thí nghiệm.
