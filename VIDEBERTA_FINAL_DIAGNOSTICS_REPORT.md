# ViDeBERTa · Kết thúc chẩn đoán fine-tuning trên 16 dòng train

**Seed 42, 19/12/2026. Không đề xuất chạy medium pilot hoặc fine-tuning chính thức.** Đã chạy đúng bốn lượt G/H, mỗi lượt đủ 120 cập nhật. Cả bốn đều không đạt tiêu chí ghi nhớ đã khóa. Tăng riêng learning rate của head làm tăng độ lớn bước cập nhật ở head nhưng không cải thiện độ chính xác cuối so với B trên cả hai điều kiện.

## 1. Đối chứng và kiểm toán

Giữ [giao thức stability](VIDEBERTA_STABILITY_PROTOCOL.md), [16 chỉ số train](runs/videberta_sanity_42/split_indices.csv), 8 dương TP.HCM và 8 âm, cùng hash ID ViDeBERTa V2, thứ tự shuffle và cùng khởi tạo. [Manifest](runs/videberta_final_diagnostics_42/manifest.json) đối chiếu seed, revision, mã pilot và hash khởi tạo với đợt trước. Mỗi lượt nạp mới Fsoft-AIC/videberta-base revision a27c8175098cc2b2b55585763fe26c60b117804c, không chuyển trọng số giữa các lượt. Chỉ đọc lại [kết quả B](runs/videberta_stability_42/summary.csv). Không dùng validation hay test trong nhánh này.

| Nhánh | LR backbone | LR head | Khác biệt so với B |
|---|---:|---:|---|
| B | 1e−5 | 1e−5 | Một nhóm AdamW, dữ liệu đã lưu |
| G | 1e−5 | 1e−4 | Tăng LR head 10 lần |
| H | 5e−6 | 1e−4 | Tăng LR head 10 lần và giảm LR backbone một nửa |

Hai nhóm G/H gồm 183.754.752 tham số backbone (embeddings và encoder) cùng 592.130 tham số head (pooler và classifier). [Danh sách tham số G](runs/videberta_final_diagnostics_42/G_raw_1/groups.json) và [H](runs/videberta_final_diagnostics_42/H_full_1/groups.json) được ghi riêng từng lượt. Kiểm tra tập định danh tham số không trùng và bằng toàn bộ tham số trainable. LR thực tế kiểm tra và lưu mỗi bước.

AdamW weight decay 0,01 cả hai nhóm, BF16 autocast, trọng số FP32, không scheduler hay scaler. Batch 2, tích lũy 8 lần loss chia 8. Clip L2 toàn mô hình ở 1 sau tích lũy. Đo FP32 eval mỗi 5 bước, ngưỡng 0,5. Điều kiện đạt gồm loss cuối giảm ít nhất 30%, xu hướng giảm, đủ cập nhật hữu hạn, hai khối thực sự thay đổi và đúng 16/16 tại cả năm mốc 100–120, không mất phân biệt nghiêm trọng sau khi đạt hoàn hảo. Không lượt nào đạt 16/16 dù chỉ một mốc.

## 2. Kết quả

Dấu chấm dùng cho số thập phân. Loss train là trung bình 120 bước có dropout, loss đầu và cuối ở eval trên cùng 16 dòng. Cột cuối đo bộ nhớ cấp phát PyTorch và thời gian vòng train. Chi phí chẩn đoán gồm cả thao tác theo dõi nên không đại diện cho tốc độ huấn luyện thông thường.

| Nhánh | Dữ liệu | Loss train | Loss eval đầu → cuối | Đúng tối đa | Đúng ở 100, 105, 110, 115, 120 | Clip | MiB / giây |
|---|---|---:|---:|---:|---|---:|---:|
| B | Raw | 0.695678 | 0.697367 → 0.640993 | 13 | 8, 11, 10, 11, 13 | 100% | 3589 / 195 |
| G | Raw | 0.696269 | 0.697367 → 0.693222 | 11 | 8, 8, 8, 8, 8 | 97.5% | 3589 / 230 |
| H | Raw | 0.696719 | 0.697367 → 0.687922 | 13 | 13, 12, 12, 9, 10 | 100% | 3589 / 152 |
| B | Full | 0.686602 | 0.700208 → 0.633043 | 12 | 8, 7, 10, 9, 11 | 100% | 3594 / 185 |
| G | Full | 0.689576 | 0.700208 → 0.675451 | 12 | 11, 11, 11, 8, 10 | 100% | 3594 / 167 |
| H | Full | 0.685994 | 0.700208 → 0.668891 | 12 | 10, 9, 11, 9, 10 | 100% | 3594 / 154 |

![Loss và accuracy eval](runs/videberta_final_diagnostics_42/figures/stability.png)

Nguồn [bảng B/G/H](runs/videberta_final_diagnostics_42/comparison_BGH.csv), [các mốc eval](runs/videberta_final_diagnostics_42/milestones.csv) và [kiểm toán](runs/videberta_final_diagnostics_42/audit.json). Bốn lượt mới có 480 bước hợp lệ. Không ghi nhận OOM, NaN hoặc Inf. Các giá trị gradient dưới đây là trung bình norm trước clip. Norm cập nhật là trung bình tại bước 1 và các bội số của 5. Mỗi cặp số theo thứ tự backbone / head. Biến đổi tương đối là chuẩn chênh lệch từ khởi tạo tới bước 120 chia chuẩn khởi tạo từng khối.

| Nhánh | Norm gradient | Norm cập nhật | Biến đổi tương đối | SD hiệu logits cuối | SD xác suất cuối | Phân tán CLS cuối |
|---|---:|---:|---:|---:|---:|---:|
| B Raw | 22.684 / 1.189 | 0.02575 / 0.00239 | Không lưu từng khối | 0.19325 | 0.047746 | 0.26613 |
| G Raw | 19.813 / 1.049 | 0.02507 / 0.02561 | 0.0658% / 6.498% | 0.00127 | 0.000318 | 0.00166 |
| H Raw | 19.510 / 1.085 | 0.01231 / 0.02073 | 0.0325% / 5.353% | 0.03582 | 0.008951 | 0.06245 |
| B Full | 103.312 / 1.167 | 0.02593 / 0.00242 | Không lưu từng khối | 0.27572 | 0.066933 | 0.36216 |
| G Full | 113.205 / 1.250 | 0.02341 / 0.01631 | 0.0626% / 4.356% | 0.15006 | 0.037359 | 0.10153 |
| H Full | 94.289 / 1.216 | 0.01219 / 0.01671 | 0.0324% / 4.425% | 0.41761 | 0.102137 | 0.14226 |

![Gradient từng nhóm](runs/videberta_final_diagnostics_42/figures/gradients.png)
![Biến thiên biểu diễn và xác suất](runs/videberta_final_diagnostics_42/figures/dispersion.png)

## 3. Diễn giải và quyết định

**G so với B** giữ LR backbone. Dù head thay đổi mạnh hơn, Raw giảm từ 13 xuống 8 dòng đúng ở cuối, Full từ 11 xuống 10. Phân tán CLS là RMS đã trừ tâm chia chuẩn trung bình. Ở G Raw, chỉ số này giảm từ 0,13680 xuống 0,00166, đi kèm năm mốc cuối chỉ đúng một nửa. Vẫn có 16 giá trị xác suất phân biệt. Đây là dấu hiệu đầu ra gần hằng, không phải tất cả xác suất bằng nhau.

**H so với G** giữ LR head và giảm LR backbone. Raw kết thúc ở 10/16 và giữ nhiều biến thiên hơn G, nhưng giảm từ 13/16 tại bước 100. Full có SD xác suất cao hơn B dù chỉ đúng 10/16. Không có bằng chứng tỷ lệ LR 10:1 hoặc 20:1 giải quyết được bất ổn trên cả cặp. Gradient backbone thường lớn hơn head và hai nhóm dùng chung hệ số clip. Tương tác giữa các khối là giả thuyết, không xác định được nguyên nhân duy nhất từ bốn lượt.

**Dừng nhánh fine-tuning.** B, G, H đều không đạt và không có cơ sở đề xuất cấu hình medium. Không mở rộng tìm kiếm. Kết quả ghi nhớ tập nhỏ không dùng để suy ra hiệu quả trên dữ liệu mới. F trước đây huấn luyện pooler và classifier với dropout trên 16 mẫu. [Frozen Probe dùng LR](VIDEBERTA_FROZEN_PROBE_REPORT.md) là nhánh độc lập với chiến lược học và quy mô khác.

[Mã chạy](videberta_final_diagnostics.py) lưu progress, PID và log trong [thư mục chẩn đoán](runs/videberta_final_diagnostics_42/). [Kiểm toán](videberta_final_audit.py) đối chiếu dữ liệu cũ, thứ tự shuffle, LR, chuẩn gradient, thay đổi trọng số, xác suất, accuracy, loss và tiêu chí. Khi bị ngắt, runner giữ các lượt đã xong, lưu riêng lượt dở và bắt đầu lại lượt đó từ cùng khởi tạo.
