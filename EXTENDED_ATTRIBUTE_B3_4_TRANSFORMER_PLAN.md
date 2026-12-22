# B3.4 · Kế hoạch Frozen Encoder + Linear Probing

**Chờ duyệt.** B3.3 hoàn tất 216/360 tổ hợp chính tính cả lịch sử. Đề xuất tiếp tục cả ba đích để tránh chọn theo điểm test. Không bổ sung nhánh monthly_ir vào 144 probe. B3.3 chưa chạy Transformer hoặc tạo embedding.

## Phạm vi và điều kiện triển khai

1. Khóa revision, tokenizer và cấu hình theo [B3](MULTI_ATTRIBUTE_B3_PROTOCOL.md) sau khi xác minh checkpoint. PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3 × First/Mean × 3 đích × Raw/Full × 3 seed = 144 probe, 72 cặp. Chỉ khi hoàn tất mới đạt 360/360 và 180 cặp chính.
2. Kiểm tra lại SHA-256 CSV, split, nhãn và thứ tự [13/13/12 trường](runs/extended_attribute_b3_2/feature_sets.csv). Tách đích trước xử lý, kiểm tra đổi nguồn không đổi văn bản, ID token, mask hoặc vector. Giữ vị trí nhiễu và token địa chỉ từ train. Không dùng embedding cũ có chứa đích. Không chia sẻ giữa các đích. Chỉ chia sẻ Raw giữa seed khi thứ tự dòng, nội dung, tokenizer và cấu hình khớp hash.
3. Kiểm tra đúng số SEP và giới hạn 256 token không cắt chuỗi. FP32, eval, đóng băng encoder. First lấy vị trí đầu, Mean chỉ gộp token nội dung. Lưu từng khối với checksum và row_index, kiểm tra hữu hạn, kích thước và khả năng tiếp tục trước khi chạy toàn bộ.
4. StandardScaler và LR riêng từng lượt, fit train, C=1, LBFGS, tối đa 1.000 vòng hoặc 5.000 theo V2 của mDeBERTa-v3. Dừng nhánh nếu không hội tụ hoặc sai kiểm tra. Khóa lại giao thức trước khi chấm. Giữ mã 0–3 và 10 nghề, Macro F1 argmax, OvR phụ. Nhóm số dư dùng mốc Raw train B3.2, ROC-AUC chính, chọn ngưỡng riêng của probe trên validation. Không chuyển ngưỡng LR/HGB bảng sang vector.
5. Đề xuất cùng thủ tục ghép 2.000 lượt như [B3.3](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md) và kiểm toán độc lập 72 cặp. Lưu xác suất, ma trận, đối chứng và chỉ số từng lớp. Đã xem test của mô hình bảng nên không dùng kết quả này để lựa chọn probe. Ghi rõ giới hạn của việc dùng chung benchmark.

## Ngân sách dự kiến trên máy hiện tại

| Hạng mục | Dự toán nối tiếp khi dùng chung Raw |
|---|---|
| 48 lượt forward toàn bảng, 2 pooling | 4,69–7,82 giờ |
| Fit 144 probe | 0,85–2,18 giờ |
| I/O, kiểm tra ngoài bootstrap và báo cáo | 0,25–1 giờ |
| Bootstrap và kiểm toán có dự phòng | 0,1–0,5 giờ |
| Tổng làm tròn | 5,9–11,5 giờ |
| RAM trống / VRAM trống | 7–10 GiB / 3–4 GiB |
| 96 ma trận FP32 80.000 × 768 | 21,97 GiB |
| Đĩa trống gồm tệp trung gian, đã có checkpoint | 32–45 GiB |

Kế thừa [đo B3 và hệ số dự toán](EXTENDED_ATTRIBUTE_B3_3_PROPOSAL.md). B3.3 dùng 41,76 giây lấy mẫu và 22,81 giây kiểm toán. Nhân bốn theo 72/18 cặp chính cho khoảng 258 giây, đã bao gồm cả phần đối chứng trong chi phí cơ sở. Khoảng 0,1–0,5 giờ có dự phòng đọc ghi và kiểm tra. Nếu quay về cách tính từng mẫu của pilot, dự trù 8,3–13,5 giờ. Đây là ngoại suy, chưa đo trên probe mới.

Nếu Raw không khớp, cần 72 lượt forward và 144 ma trận khoảng 32,96 GiB. Dự phòng thêm 11 GiB đĩa và 2,35–3,91 giờ. Ổ D còn khoảng 55,7 GiB lúc lập kế hoạch, sát mức dự phòng cao trong tình huống này. Kiểm tra lại đĩa, RAM, VRAM, checkpoint và thời gian một khối sau khi được duyệt. Chưa xác nhận tài nguyên GPU đang rảnh.
