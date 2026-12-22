# B3.1 · Dự toán tài nguyên, chưa khởi chạy

## Mốc thực đo

Windows 11, Python 3.12.0, RAM vật lý khoảng 15,63 GiB. [B3](runs/multi_attribute_b3/environment.txt) ghi RTX 3050 Laptop 4 GiB, PyTorch 2.8.0+cu126 và Transformers 4.57.3. Khi kiểm tra B3.1 còn khoảng 55,8 GiB đĩa D và 4,5 GiB RAM trống. RAM có thể thay đổi theo ứng dụng đang mở. Không nạp CUDA trong lần kiểm toán này.

- B2 có 24 tổ hợp nhị phân. Từ [tạo cấu hình](runs/multi_attribute_b2_official/locked.json) đến [kiểm toán](runs/multi_attribute_b2_official/audit.json) khoảng 93 giây, gồm cả thời gian chờ giữa các bước. Không có đỉnh RAM riêng cho B2.
- B3 có 96 probe nhị phân. Theo [chi phí](runs/multi_attribute_b3/computational_cost.csv), mã hóa 633 giây, forward và pooling 6.878 giây, fit LR 874 giây. Cộng phần tạo biểu diễn khoảng 2,09 giờ. [Nhật ký](runs/multi_attribute_b3/run.json) ghi khoảng 2 giờ 27 phút từ lần khởi động hợp lệ tới kiểm toán. Đỉnh VRAM cấp phát 1.246 MiB, dự trữ 1.418 MiB, đỉnh RAM tiến trình encoder 5.348 MiB, fit LR 988 MiB. Batch 16. Thư mục B3 khoảng 7,43 GiB gồm 7,32 GiB vector. Đây là đối chứng nhị phân, chưa có thời gian đo đa lớp.

## Kịch bản tối đa nếu cả ba đích được duyệt

Giả định 4 lớp mã hôn nhân, 10 lớp nghề, 2 lớp số dư, ba seed, hai điều kiện. Dùng checkpoint đã có, chạy tuần tự từng backbone. Các khoảng dưới là ngân sách lập kế hoạch, không phải giới hạn bảo đảm.

| Công việc | Thời gian dự kiến | GPU | RAM trống nên có | Đĩa trống dự trù |
|---|---:|---|---|---|
| 36 LR/HGB | 6–30 phút | CPU | 4–6 GiB | 1–3 GiB |
| 144 probe, bộ chung | 2,66–5,80 giờ | Một GPU, 3–4 GiB VRAM trống | 7–10 GiB | 15–25 GiB |
| 144 probe, bộ riêng | 5,79–11,01 giờ | Một GPU, 3–4 GiB VRAM trống | 7–10 GiB | 32–45 GiB |
| **180 tổ hợp, bộ chung** | **2,8–6,3 giờ** | Tuần tự | 7–10 GiB | **16–28 GiB** |
| **180 tổ hợp, bộ riêng** | **5,9–11,6 giờ** | Tuần tự | 7–10 GiB | **33–48 GiB** |

[Bảng ước lượng](runs/extended_attribute_b3_1/resource_estimate.csv) lưu số chưa làm tròn. Không cộng hai phương án. Nếu chỉ hai đích GO được phê duyệt, phạm vi đó có 24 LR/HGB và 96 probe mới. Không tính nhánh thứ ba vào kết quả khi chưa đủ điều kiện.

## Phương pháp ngoại suy

- LR/HGB lấy 93 giây × 36/24 làm mốc rồi dự trù khoảng 2,6–13 lần để phản ánh HGB nhiều cây mỗi vòng, tối ưu đa lớp, ghi bảng xác suất và kiểm toán. Đây là giả định kế hoạch, chưa kiểm tra bằng chạy mô hình.
- Biểu diễn lấy 0,75–1,25 lần 2,09 giờ mỗi schema. Không giả định tốc độ tỷ lệ tuyến tính với số trường. Fit lấy chi phí 48 probe nhị phân cũ (874/2 giây) nhân tổng hệ số 1 cho nhị phân, 2–5 cho 4 lớp, 4–12 cho 10 lớp. Cộng 0,25–1 giờ cho I/O, bootstrap, kiểm toán và báo cáo. Hội tụ, tải máy và bảng nhiều lớp có thể đẩy thời gian vượt dự toán.
- Mỗi ma trận 80.000 × 768 × 4 byte = 234,375 MiB. Mỗi schema tạo 4 họ × (Raw chung + 3 Full) = 16 lượt biểu diễn, mỗi lượt 2 pooling. Bộ chung là 32 ma trận, 7,32 GiB. Bộ riêng là 96 ma trận, 21,97 GiB. Nếu không chứng minh được Raw giống nhau giữa seed thì tăng lên 48 hoặc 144 ma trận, tương ứng 10,99 hoặc 32,96 GiB. Phải dự trù thêm đĩa trước khi dùng kịch bản đó.
- Mỗi tập validation hoặc test có 180 × 16.000 = 2.880.000 bản ghi dự đoán. Nếu lưu đủ mọi cột lớp, 60 × 16.000 × (4+10+2) = 15.360.000 xác suất mỗi tập. Lưu số thực FP64 trong bảng riêng theo đích, tránh lặp metadata theo lớp.

## Điều kiện vận hành và tiếp tục sau gián đoạn

Đĩa hiện đủ cho phương án riêng với giả định trên. RAM trống lúc rà soát thấp hơn mức dự trù cho encoder. Trước lượt được duyệt cần kiểm tra lại RAM, VRAM, tải GPU và đĩa. Không xóa cache hoặc kết quả cũ. Nếu áp lực RAM, ưu tiên đọc theo khối và chỉ giữ một backbone trong bộ nhớ, tách bước GPU khỏi probe CPU. Khi OOM chỉ giảm batch theo giao thức được duyệt, ghi thay đổi.

Có thể kế thừa khóa tiến trình, PID, progress, log, checksum và khối 4.000 dòng của B3 sau khi điều chỉnh adapter. Mỗi khối mới cần khóa theo schema, hash giá trị, thứ tự row_index, tokenizer, revision, precision, pooling, điều kiện và seed khi liên quan. Chỉ tiếp tục khối chưa đạt kiểm tra. Không chia sẻ vector giữa backbone hoặc schema khác nhau. Không dùng embedding cũ. Dự toán và thiết kế chưa phải runner đã triển khai.
