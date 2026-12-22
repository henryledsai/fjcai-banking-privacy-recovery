# PhoBERT · Kiểm chứng độ ổn định khi fine-tune

Ngày 17/12/2026 · Suy luận địa lý trên dữ liệu ngân hàng tổng hợp · Seed 42

## Quyết định và phạm vi

**Chọn autocast BF16 trên RTX 3050 Laptop 4 GiB, giữ tham số mô hình và AdamW ở FP32, không dùng loss scaling.** [Kế hoạch](runs/phobert_stability/plan.json) ưu tiên BF16, FP32 rồi FP16 nếu các cấu hình cùng đạt yêu cầu. [Quyết định](runs/phobert_stability/selection.json) được lưu sau các phép thử chỉ trên train, trước khi dự đoán validation và test. BF16 chạy được với toán tử CUDA thực, có dải số mũ rộng và không phụ thuộc việc điều chỉnh scale. Đây là lựa chọn kỹ thuật cho máy này.

- Đối chiếu [hướng dẫn](PHOBERT_PILOT.md), [kiểm chứng V2](PHOBERT_TECHNICAL_VALIDATION.md), [cấu hình V2](runs/phobert_smoke_42_v2/run.json), [lịch sử](runs/phobert_smoke_42_v2/training_history.csv) và [các bước V2](runs/phobert_smoke_42_v2/optimizer_steps.csv). Giữ nguyên [serialization V2](phobert_serialization.py), 26 trường theo thứ tự cũ, tối đa 256 token. Không thay mã biến đổi, phân hoạch LR/HGB hay siêu tham số theo điểm test.
- vinai/phobert-base tại `ce23bbd954438fd5299906435183a8f9c93d009a`, Python 3.12.0, PyTorch 2.8.0+cu126, Transformers 4.57.3. GPU hỗ trợ BF16 gốc theo PyTorch khi tắt tính cả giả lập. Phép nhân và backward BF16 trên CUDA trả gradient hữu hạn. Mỗi fit nạp mới cùng checkpoint, đặt lại seed 42 và dùng cùng seed shuffle. SHA-256 của đầu phân loại lúc khởi tạo trùng giữa các lượt.
- Cả hai điều kiện giữ một epoch, batch 2, tích lũy 8 nên batch hiệu dụng 16, AdamW learning rate 2e-5, weight decay 0,01, gradient checkpointing, clip chuẩn L2 ở 1. Không có scheduler. Inference chạy ngoài autocast theo mã V2. Xác suất test không được dùng để xét precision hay quyết định điều kiện được học thêm.

## 1. Chẩn đoán gradient

[phobert_stability.py](phobert_stability.py) phát lại cấu hình cũ trên đúng 128 dòng train V2, không dự đoán các tập còn lại. [steps.csv](runs/phobert_stability/steps.csv) lưu phép đo từng nhóm tích lũy. Trial 0 lặp lại loss cũ đến độ chính xác ghi nhận và cả ba lần bỏ bước.

| Điều kiện | Batch cuối nhóm | Loss nhóm | Chuẩn trước và sau unscale | Scale trước → sau | AdamW |
|---|---:|---:|---|---|---|
| Raw | 48 | 0,691223 | Inf → Inf | 65.536 → 32.768 | Bỏ |
| Full | 48 | 0,704163 | Inf → Inf | 65.536 → 32.768 | Bỏ |
| Full | 56 | 0,719025 | Inf → Inf | 32.768 → 16.384 | Bỏ |

Cả ba nhóm đều có gradient không hữu hạn ở `roberta.encoder.layer.1.intermediate.dense.weight`. Loss forward từng batch hữu hạn. Inf có trước khi unscale nên phép chia scale và clipping không thể sửa nó. Hạ riêng initial scale FP16 xuống 1.024 loại bỏ các lần tràn ở cả hai lần lặp. Trong trial 1, chuẩn trước unscale từ 1.974,28 đến 26.096,35, sau unscale từ 1,928 đến 25,485, đúng tỷ lệ 1.024. BF16 và FP32 cũng hữu hạn. Những dấu hiệu này hỗ trợ mạnh giả thuyết tràn trong backward FP16 có scale lớn. Chưa định vị toán tử đầu tiên sinh Inf hoặc microbatch cụ thể trong nhóm tám.

Trong [phobert_pilot.py, fit_predict](phobert_pilot.py), mỗi batch có hai mẫu và loss trung bình được chia 8 trước backward. Cả hai cỡ mẫu chia hết cho 16. Không xóa gradient giữa các microbatch. Sau nhóm, đo chuẩn đã scale, unscale một lần, kiểm tra gradient, đo chuẩn trước clip, clip khi hữu hạn rồi đo lại. Khi có Inf ở FP16, bỏ thao tác clip vô ích và để GradScaler quyết định bỏ bước. Hook sau optimizer.step đếm cập nhật thực. Gọi scaler.step rồi scaler.update và zero_grad sau từng nhóm, kể cả nhóm tràn. BF16/FP32 vô hiệu scaler nên scale hiệu dụng là 1. Không học bù. Kiểm tra loss và gradient ngoài autocast, ghi nhật ký trước khi xóa gradient.

## 2. So sánh cấu hình chỉ trên train

Mỗi ô ghi Raw / Full. Đối chứng 65.536 phát lại một lần. Ba ứng viên chạy hai lần mỗi điều kiện, độc lập từ checkpoint. Thời gian là trung bình hai lượt đối với ứng viên. VRAM là đỉnh cao nhất của cặp. Dữ liệu chi tiết ở [trials.csv](runs/phobert_stability/trials.csv).

| Chế độ | Loss | Cập nhật trên 8 | Tràn mỗi lần | Giây train | Cấp phát / dự trữ MiB |
|---|---|---|---|---|---|
| FP16 scale 65.536 | 0,702927 / 0,701756 | 7 / 6 | 1 / 2 | 4,77 / 4,60 | 2.596 / 2.942 |
| FP16 scale 1.024 | 0,702238 / 0,704456 | 8 / 8 | 0 / 0 | 4,78 / 4,90 | 2.596 / 2.942 |
| BF16 | 0,704575 / 0,706451 | 8 / 8 | 0 / 0 | 4,45 / 5,24 | 2.596 / 2.940 |
| FP32 | 0,707599 / 0,709993 | 8 / 8 | 0 / 0 | 5,04 / 7,03 | 2.600 / 2.958 |

Cả ba ứng viên đều vừa bộ nhớ và trùng chính xác loss trung bình cùng mã băm đầu phân loại cuối giữa hai lần chạy cùng điều kiện. Điều này không chứng minh toàn bộ trọng số đều trùng trên mọi GPU. VRAM gần nhau vì tham số, gradient và trạng thái AdamW vẫn chiếm phần lớn bộ nhớ. Số đo không bao gồm toàn bộ tiến trình khác của Windows.

## 3. Cổng kiểm tra trước pilot

- **17/17 kiểm thử tự động đạt.** Gồm 9 kiểm thử giao thức, 6 kiểm thử serialization và [2 kiểm thử kiểm toán bước](tests/test_phobert_stability.py). Đã sửa lỗi truy cập cột update trùng tên phương thức pandas trong mã kiểm toán mới rồi chạy lại toàn bộ.
- **Smoke BF16 đạt**, mã thoát Python và PowerShell bằng 0. [split_indices.csv](runs/phobert_stability/smoke/split_indices.csv) trùng từng byte với V2. Train/validation/test có 128/64/64 dòng, số nhãn dương 64/32/32. Cả hai đầu phân loại cuối trùng mã băm với lượt BF16 chỉ train.
- [Bộ kiểm toán](phobert_stability_audit.py) xác minh fingerprint và cấu hình, tạo lại chỉ số theo từng tập cha, kiểm tra độ dài, loss, chuẩn gradient, số bước, xác suất, nhãn, ngưỡng, chỉ số và bootstrap. Cả hai điều kiện đạt 8/8, không tràn, không OOM trước khi mở pilot. Không dùng giá trị cao hay thấp của các chỉ số dự đoán làm điều kiện qua cổng.

## 4. Smoke và pilot BF16 đã kiểm toán

[Smoke](runs/phobert_stability/smoke/run.json) và [medium](runs/phobert_medium_pilot_42/run.json) đều có status complete, mã thoát 0 và không OOM. Pilot chỉ bắt đầu sau khi smoke qua cổng. Lấy mẫu phân tầng nhãn địa lý riêng trong từng tập cha seed 42 của [bản dựng](runs/final_reconstruction/split_indices.csv) với random_state=42. [Chỉ số pilot](runs/phobert_medium_pilot_42/split_indices.csv) có 2.048/512/512 dòng, trong đó 1.028/257/257 dương tính, tổng 3.072 vị trí khác nhau. Raw và Full cùng hàng và thứ tự. Toàn bộ mẫu smoke nằm trong tập tương ứng của pilot, nên hai lượt không phải phép lặp độc lập. Đã kiểm tra cả hai không có trường bị cắt.

### Huấn luyện

| Lượt | Loss trung bình | Cập nhật | Tràn | Chuẩn trước clip min / TB / max | Bước clip | Giây | MiB cấp phát / dự trữ |
|---|---:|---:|---:|---|---:|---:|---:|
| Smoke Raw | 0,704575 | 8/8 | 0 | 2,05 / 6,29 / 25,68 | 8 | 4,66 | 2.596 / 2.934 |
| Smoke Full | 0,706451 | 8/8 | 0 | 2,17 / 22,12 / 104,35 | 8 | 4,71 | 2.596 / 2.942 |
| Medium Raw | 0,705479 | 128/128 | 0 | 0,95 / 4,45 / 132,30 | 125 | 69,32 | 2.596 / 2.932 |
| Medium Full | 0,706676 | 128/128 | 0 | 0,88 / 6,05 / 125,37 | 120 | 74,85 | 2.596 / 2.942 |

Cả 272 bước BF16 của hai lượt đều cập nhật thực tế. Norm sau clipping tối đa 1,0. Loss từng batch pilot trong khoảng 0,334–1,211 ở Raw và 0,347–1,285 ở Full. Clipping thường xuyên giới hạn độ lớn bước gradient, nên vẫn cần theo dõi động học học. Chưa có bằng chứng hội tụ từ một epoch. Thời gian đo sau đồng bộ CUDA, bao gồm theo dõi gradient, loại tải model, mã hóa, suy luận và bootstrap.

Nguồn [smoke history](runs/phobert_stability/smoke/training_history.csv), [smoke steps](runs/phobert_stability/smoke/optimizer_steps.csv), [medium history](runs/phobert_medium_pilot_42/training_history.csv), [medium steps](runs/phobert_medium_pilot_42/optimizer_steps.csv).

### Validation và kết quả test sau khi khóa ngưỡng

Ngưỡng tối đa hóa BA trên validation với quy tắc hòa của dự án. BA là trung bình độ nhạy và độ đặc hiệu. Các cột sau BA validation là số test.

| Lượt | Ngưỡng | BA validation | ROC-AUC | Precision | Recall | F1 | BA | AP | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Smoke Raw | 0,455345 | 0,593750 | 0,541016 | 0,548387 | 0,531250 | 0,539683 | 0,546875 | 0,516614 | 0,495701 |
| Smoke Full | 0,525522 | 0,531250 | 0,603516 | 0,512821 | 0,625000 | 0,563380 | 0,515625 | 0,610256 | 0,597546 |
| Medium Raw | 0,536215 | 0,540558 | 0,466873 | 0,480132 | 0,564202 | 0,518784 | 0,474258 | 0,500649 | 0,498539 |
| Medium Full | 0,524721 | 0,513397 | 0,498398 | 0,510972 | 0,634241 | 0,565972 | 0,511238 | 0,497737 | 0,494140 |

| Tập test | Raw TN / FP / FN / TP | Full TN / FP / FN / TP | ΔAUC Full − Raw | CI 95% |
|---|---|---|---:|---|
| [Smoke](runs/phobert_stability/smoke/metrics.csv) | 18 / 14 / 15 / 17 | 13 / 19 / 12 / 20 | +0,062500 | [−0,110669, +0,230664] |
| [Medium](runs/phobert_medium_pilot_42/metrics.csv) | 98 / 157 / 112 / 145 | 99 / 156 / 94 / 163 | +0,031525 | [−0,032983, +0,093225] |

Mỗi tập được bootstrap ghép cặp 200 lần theo lớp, cùng dòng cho hai điều kiện, phân vị 2,5% và 97,5%, cố định mô hình. [CI smoke](runs/phobert_stability/smoke/paired_auc_intervals.csv) và [CI medium](runs/phobert_medium_pilot_42/paired_auc_intervals.csv) đều chứa 0. Dữ liệu không đủ để kết luận Full làm tăng hoặc giảm khả năng suy luận. AUC pilot gần 0,5 cũng chưa chứng minh bảo vệ riêng tư hoặc tương đương với LR/HGB.

[verified_summary.csv](runs/phobert_stability/verified_summary.csv) chứa cả kết quả validation và test, với các cột validation_ tách biệt. Mỗi tệp validation_probabilities.csv.gz và test_probabilities.csv.gz có 128 dòng ở smoke, 1.024 ở pilot. Kiểm toán đọc lại theo đúng thứ tự, đối chiếu nhãn với CSV, tính lại ngưỡng, metrics và khoảng bootstrap, sai số dưới 1e-12.

## 5. Chi phí và giới hạn ngoại suy

80.000 dòng gồm 48.000 train và 16.000 mỗi tập đánh giá. Với 24.000 microbatch và 3.000 bước AdamW mỗi điều kiện mỗi epoch, nhân thời gian train pilot với 48.000/2.048 cho khoảng **27,1 phút Raw và 29,2 phút Full**. Tổng 56,3 phút/epoch/seed cho cả hai. Hai epoch khoảng 1 giờ 53 phút/seed và 5 giờ 38 phút cho ba seed chạy tuần tự. Đây là ước lượng train thuần, chưa cộng tải, mã hóa, validation, test, bootstrap hoặc ảnh hưởng nhiệt độ và tiến trình nền.

Cùng batch 2 và checkpointing, dự kiến khoảng 2,6 GiB tensor và 2,9 GiB dự trữ trên GPU. [Đo độ dài V2](runs/phobert_serialization_42_v2/lengths.csv) cho tối đa 115/181 so với 114/179 quan sát trong smoke và pilot. Dự toán không bảo đảm đủ VRAM nếu độ dài hoặc phần mềm thay đổi. Bộ nhớ RAM và thời gian mã hóa có thể tăng theo số dòng dù VRAM theo batch. Chưa chạy huấn luyện 48.000 hay 80.000 dòng.

## 6. Đề xuất giao thức chính thức, chờ phê duyệt

1. Khóa BF16 rõ ràng bằng `--precision bf16 --device cuda` vì mặc định CLI vẫn giữ FP16 để tương thích. Giữ checkpoint, serialization V2, quy tắc ngưỡng, order cột, AdamW, clip, batch và tích lũy như trên. Đánh giá trước khả năng BF16 thực trên máy chạy.
2. Nếu phê duyệt thiết kế hai epoch của PHOBERT_PILOT.md, chạy 42/43/44 trên phân hoạch cha đã lưu. Raw và Full cùng số epoch, cùng dòng theo seed, khởi tạo giống nhau, 6.000 cập nhật mỗi điều kiện mỗi seed. Kiểm tra cắt trường trước khi fit. Dừng điều tra nếu có non-finite, thiếu bước, OOM hoặc thay đổi dữ liệu. Không bù riêng một bên.
3. Lưu log theo bước, theo dõi tỷ lệ clip, thời gian, bộ nhớ và loss validation theo kế hoạch cố định. Chỉ dùng validation để chọn ngưỡng. So sánh test sau khi khóa cấu hình. Các dòng test seed 42 của pilot đã được quan sát nên không tuyên bố kiểm chứng độc lập trên toàn bộ seed này.
4. Khi so LR/HGB, dùng cùng dòng, cùng giả thuyết bảo vệ và công khai khác biệt biểu diễn, chi phí và quyền truy cập của mô hình. Một seed, tập tổng hợp và mô hình cố định không đại diện ngân hàng thật. Mở rộng này thuộc mục VI của bài, không phải kết quả PhoBERT do bài đã công bố.

## Tái kiểm toán không huấn luyện

Từ thư mục dự án với Python của .venv-phobert, chạy các lệnh chỉ đọc dưới đây. Mã kiểm toán yêu cầu bật assertions.

```powershell
.\.venv-phobert\Scripts\python.exe -B -m unittest discover -s tests -q
.\.venv-phobert\Scripts\python.exe -B phobert_stability_audit.py runs/phobert_stability/smoke
.\.venv-phobert\Scripts\python.exe -B phobert_stability_audit.py runs/phobert_medium_pilot_42
```
