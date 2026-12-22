# Đề xuất B3.3 · Thực nghiệm chính thức LR/HGB

**Chưa triển khai.** Đề nghị duyệt 36 tổ hợp chính từ [B3.2](EXTENDED_ATTRIBUTE_B3_2_PILOT_REPORT.md). Chưa mở test. Giữ tám mô-đun. Nhánh thăm dò bỏ monthly_ir kết thúc ở validation, không cộng vào 36 lượt chính hay trần 360 tổ hợp.

| Đích | Quyết định đề xuất | Điều kiện diễn giải |
|---|---|---|
| Encoded Marital Status | GO cho suy luận mã | Giữ nguyên Class 0–3 và Macro F1. Báo cáo cả lớp không được dự đoán. Không gán nghĩa hôn nhân thực. Không loại đích vì điểm thấp. |
| Occupation | GO | Khóa 10 chuỗi và thứ tự cột. Báo Macro F1, ma trận nhầm lẫn và từng lớp, kể cả nhóm có recall thấp. |
| Balance Group | GO cho nhóm tương đối | Giữ monthly_ir và ngưỡng Raw train từng seed. Công khai proxy cục bộ, giới hạn nguồn sinh và không suy diễn tác dụng nhiễu trực tiếp trên số dư. |

Kết luận GO chỉ đánh giá mức sẵn sàng. Không đủ căn cứ cho diễn giải pháp lý các mã, ngưỡng tiền tệ nghiệp vụ hoặc kết luận an toàn trên ngân hàng thật.

## Điều kiện trước khi chấm chính thức

1. Chủ nhiệm phê duyệt riêng. Khóa lại mã, môi trường, kế hoạch thống kê, ba schema, nhãn và ngưỡng. Dùng [manifest validation](runs/extended_attribute_b3_2/validation_manifest.csv) lọc branch=primary, không đưa 12 pipeline phụ vào vòng chấm.
2. Kiểm tra hash mô hình, sklearn, lớp, thứ tự trường, token, nguồn RNG, median và phân hoạch theo từng seed. B3.2 dùng ánh xạ địa chỉ học trên train theo thứ tự CSV và giữ vị trí sinh nhiễu bằng dòng đệm. Khi mở rộng phải tái tạo đúng ánh xạ train, không cấp token mới theo thứ tự toàn bảng. Không dùng nhãn để biến đổi. Dừng nếu gặp địa chỉ chưa ánh xạ, nhãn chưa biết, thiếu lớp hoặc đầu vào không tương thích.
3. Xác minh lại từng xác suất validation và ngưỡng trước khi tái sử dụng. Không đưa validation vào tập fit. Nếu không thể chứng minh tương đương, dừng xem xét hoặc fit lại cùng cấu hình đã duyệt trước khi mở test. Không tăng max_iter, đổi solver, class weight hoặc hiệu chỉnh theo kết quả test. Tách mọi khảo sát cân bằng lớp thành đề xuất mới.
4. Khóa toàn bộ 36 mô hình, 12 ngưỡng xác suất nhị phân và ba trung vị tạo nhãn. Chỉ chấm test sau khi khóa. Lưu 576.000 dòng dự đoán và 3.072.000 xác suất lớp cho mỗi phần 16.000 mẫu × 36 lượt. Tính lại độc lập đủ chỉ số, 18 cặp chính và 18 khoảng theo [kế hoạch thống kê](EXTENDED_ATTRIBUTE_STATISTICAL_PLAN.md). Có thêm ΔOvR cho đa lớp, không tính thành cặp chính mới.
5. Báo cáo riêng từng đích và so sánh với prior, đa số, ngẫu nhiên theo train. Không tái sử dụng B1/B2/B3 làm đối chứng số học khi schema khác. Lưu xác suất chính thức trong thư mục mới. Ghi nhận kết quả mở rộng có nguồn gốc khám phá.

## Tài nguyên cập nhật

**B3.3.** Trong B3.2, 36 fit chính dùng tổng khoảng 64,1 giây CPU theo thời gian tường của các lệnh fit. Cả quy trình 48 lượt đến khi lưu xong mất khoảng 133 giây, chưa tính kiểm toán độc lập. Bootstrap chính thức tốn nhiều thời gian hơn fit. Với 2.000 lần và tính lại độc lập, 18 cặp mất khoảng 37 phút theo đo thử giả lập. Nên dự trù 40–65 phút cho chấm, kiểm toán và lưu, tăng khi cần fit lại. Không cần GPU cho hai mô hình bảng.

**B3.4 chỉ là dự toán, chưa phê duyệt.** 4 encoder × 2 pooling × 3 đích × 2 điều kiện × 3 seed = 144 probe. Ba schema khác nhau nên không chia sẻ embedding giữa các đích. Không dùng vector B3 có chứa các đích mới. Nếu Raw khớp giữa ba seed, mỗi schema và mỗi họ chỉ cần một Raw và ba Full. Có 48 lượt forward toàn bộ 80.000 dòng, sinh 96 ma trận FP32 kích thước 80.000 × 768 cần 21,97 GiB. Nếu không thể chia sẻ Raw thì 144 ma trận cần 32,96 GiB.

| Thành phần | Dự toán |
|---|---:|
| Mã hóa, forward và pooling | 4,69–7,82 giờ |
| LR đa lớp và nhị phân | 0,85–2,18 giờ |
| I/O, kiểm tra ngoài bootstrap, báo cáo | 0,25–1 giờ |
| Bootstrap 72 cặp × 2.000 và tính lại một lần | khoảng 2,46 giờ |
| **Tổng B3.4 nối tiếp với Raw dùng chung** | **khoảng 8,3–13,5 giờ** |
| Phương án 5.000 lần, cũng kiểm toán lại | khoảng 11,9–17,2 giờ |
| VRAM / RAM trống nên có | 3–4 GiB / 7–10 GiB |
| Đĩa trống nên có khi đủ checkpoint | 32–45 GiB |

Nguồn là [đo B3](runs/multi_attribute_b3/computational_cost.csv), [dự toán B3.1](EXTENDED_ATTRIBUTE_RESOURCE_ESTIMATE.md) và [đo bootstrap giả lập](runs/extended_attribute_b3_2/bootstrap_synthetic_benchmark.csv). Lấy 2,09 giờ biểu diễn B3 × 3 schema × 0,75–1,25. Fit probe dùng hệ số kế hoạch 1, 2–5, 4–12 cho 2/4/10 lớp nhân chi phí 48 probe nhị phân khoảng 437 giây. Thời gian LR bảng ở B3.2 cho nghề cao hơn mã hôn nhân, nhưng không thể thay trực tiếp chi phí LR trên vector 768 chiều. Đỉnh VRAM dự trữ B3 là 1.418 MiB và RAM tiến trình khoảng 5,35 GiB. Ổ D còn khoảng 55,8 GiB khi kiểm tra. Phải kiểm tra lại tài nguyên trước lần chạy được duyệt. Số liệu chưa phải benchmark B3.4 và không bao gồm kiểm định hoán vị tùy chọn.

Giữ revision, tokenizer, FP32, hai pooling và max_iter 1.000/5.000 theo [B3](MULTI_ATTRIBUTE_B3_PROTOCOL.md) nếu kiểm tra kỹ thuật đạt. Cần adapter theo schema 13/13/12, sửa kiểm tra số SEP và ma trận K lớp trong mã mới, kiểm tra vector cùng row_index, resume theo checksum. Dừng tại B3.2 để đánh giá.
