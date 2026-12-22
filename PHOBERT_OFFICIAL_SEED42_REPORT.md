# PhoBERT và suy luận thuộc tính địa lý — thực nghiệm chính thức seed 42

**18/12/2026 · Hoàn tất và đã kiểm toán.** Hai mô hình đạt đủ 12.000 cập nhật. ROC-AUC test giảm từ 0,513769 ở Raw xuống 0,501627 ở Full. Khoảng tin cậy 95% của chênh lệch chứa 0. Cả hai mô hình xuất xác suất gần như hằng số. Với seed này, chưa đủ bằng chứng để quy mức giảm cho cơ chế bảo vệ hay kết luận dữ liệu đã an toàn trước suy luận địa lý.

Đây là thực nghiệm mở rộng theo mục VI bài FJCAI 2027. Các số PhoBERT dưới đây do dự án đo. Các đường dẫn dữ liệu viết ngắn trong báo cáo đều tính từ [thư mục kết quả](runs/phobert_official_seed42/).

## 1. Khôi phục và bảo toàn bằng chứng

Khi kiểm tra, không có tiến trình huấn luyện đang chạy. Trạng thái cũ trong `recovery_20261218/before/run.json` vẫn là training. Raw đã xong hai epoch, có hai kết quả validation và hai checkpoint. Full mới ghi 100 bước của epoch 1, chưa có checkpoint hay validation. Chưa có ngưỡng khóa, xác suất test, bảng tổng hợp, kiểm toán hay báo cáo.

Đã kiểm tra trọng số hữu hạn, trạng thái AdamW của 201 tham số ở bước 3.000 và 6.000, RNG Python, NumPy, torch, CUDA và generator lấy mẫu, lịch sử epoch và vị trí batch tiếp theo. Không có scheduler. Checkpoint cuối Raw là `checkpoints/raw_epoch2.pt`, next_epoch 3, next_batch 0. Lệnh `phobert_official.py --resume` nạp trạng thái này và bỏ qua phần huấn luyện Raw đã xong. SHA-256 của cả hai checkpoint Raw sau chạy khớp `recovery_20261218/raw_hashes.csv`.

Full khởi tạo lại từ pretrained với đầu phân loại mới cùng seed, độc lập với trọng số Raw. Nhật ký `full_1_steps.interrupted_1797595887091086600.csv` và bản sao trong `recovery_20261218/before/` giữ phần dở dang. 100 bước đã ghi (~379 giây) không cộng vào kết quả. Không thể xác định số bước chưa kịp ghi khi ngắt. Mã hóa lại cho kết quả chẩn đoán trùng bản lưu. Không chạy lại sanity.

Tiến trình nền ghi PID và nhật ký trong `recovery_20261218/`. Lần resume thoát 0. `status.json` và `audit.log` giữ lỗi kiểm toán lần đầu, được giải thích ở mục 5. Xem [trạng thái cuối](runs/phobert_official_seed42/recovery_20261218/final_status.json) và [run.json](runs/phobert_official_seed42/run.json) để xác nhận complete, audit passed, 12.000 bước.

## 2. Thiết kế cố định

Theo [giao thức đã khóa](PHOBERT_EXPERIMENT_PROTOCOL.md), [mã chính thức](phobert_official.py) và `run.json`:

- Phân loại TP.HCM so với các tỉnh khác trên 80.000 bản ghi tổng hợp. Raw và Full dùng chung phân hoạch seed 42, đúng thứ tự 48.000 train, 16.000 validation, 16.000 test từ bản tái dựng LR/HGB. Loại hai nhãn và khóa định danh khỏi đầu vào. Full theo pipeline bảo vệ hiện có, nhiễu riêng theo seed và trường, σ = 0,01.
- Serialization V2, Underthesea và PhobertTokenizer, 26 trường, tối đa 256 token. Theo `serialization_diagnostics.csv`, Raw dài 84–115 token (trung bình 99,70), Full 150–181 (165,47). Không có trường bị cắt trên cả 80.000 dòng mỗi điều kiện.
- `vinai/phobert-base`, revision `ce23bbd954438fd5299906435183a8f9c93d009a`. Đặt lại seed 42, kiểm tra hash đầu phân loại và dùng cùng generator xáo trộn. Cross entropy hai lớp, gradient checkpointing, BF16 autocast khi train, FP32 khi suy luận. AdamW, learning rate 2e-5, weight decay 0,01, không scheduler hoặc GradScaler. Microbatch 2, chia loss cho 8, tích lũy 8, batch hiệu dụng 16, clip chuẩn L2 ở 1 trước cập nhật. Hai epoch cố định.
- RTX 3050 Laptop 4 GB, Python 3.12.0, PyTorch 2.8.0+cu126, CUDA 12.6. Dấu vân tay dữ liệu, mã, giao thức và đầu phân loại có trong `run.json`. Phiên bản thư viện ở `environment.txt`.

## 3. Kiểm tra khả năng học và huấn luyện

Theo [sanity.json](runs/phobert_official_seed42/sanity.json), trên 16 mẫu train riêng cho phép kiểm tra (8 mỗi lớp), Raw giảm loss 0,708309 → 0,298524 và Full 0,705646 → 0,405893. Cả hai đạt accuracy 100% ở bước 30. Gradient và thay đổi trọng số đều khác 0 ở backbone và đầu phân loại. Các trọng số này không được chuyển sang lượt chính. Kết quả xác nhận khả năng ghi nhớ mẫu nhỏ, chưa chứng minh khả năng khái quát.

Theo [training_history.csv](runs/phobert_official_seed42/training_history.csv) và [optimizer_steps.csv](runs/phobert_official_seed42/optimizer_steps.csv), chuẩn gradient đo trước clipping. Mỗi hàng có 3.000/3.000 cập nhật.

| Điều kiện | Epoch | Loss train | Loss val | AUC val | Norm TB / cực đại | Số bước clip (%) | Train (s) | Val (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw | 1 | 0,697835 | 0,693223 | 0,508188 | 1,560 / 65,731 | 2.044 (68,13%) | 1.495,45 | 116,52 |
| Raw | 2 | 0,695784 | 0,693809 | 0,510422 | 1,361 / 4,624 | 1.813 (60,43%) | 1.528,61 | 130,40 |
| Full | 1 | 0,697277 | 0,693153 | 0,498219 | 1,705 / 100,803 | 2.179 (72,63%) | 1.958,98 | 195,54 |
| Full | 2 | 0,695733 | 0,693540 | 0,507316 | 1,352 / 4,673 | 1.817 (60,57%) | 1.870,80 | 189,53 |

Thời gian train hợp lệ Raw 3.024,06 giây, Full 3.829,78 giây, tổng **1 giờ 54 phút 14 giây** làm tròn. Tách riêng thời gian validation, mã hóa, ghi checkpoint, đánh giá cuối, phần bị ngắt và thời gian chờ. Đỉnh bộ nhớ PyTorch cấp phát/dự trữ Raw 2.595,92/2.806 MiB, Full 2.595,92/2.814 MiB. Đây là bộ nhớ do PyTorch theo dõi, không bao gồm mọi ứng dụng trên GPU.

![Loss trượt 100 bước, loss theo epoch và ROC-AUC validation](runs/phobert_official_seed42/figures/learning_curves.png)

Không có bước thiếu, trùng bộ (điều kiện, epoch, bước), loss hoặc norm không hữu hạn trong chuỗi hợp lệ. Các phép đo đầu epoch xác nhận cả hai khối trọng số thay đổi. Tỷ lệ clip vẫn trên 60% ở epoch 2. Loss train giảm nhẹ nhưng loss validation tăng ở cả hai điều kiện và gần ln(2) ≈ 0,693147. AUC validation nhích lên, vẫn gần 0,5. Hai epoch chưa cho thấy hội tụ đến một bộ phân loại hữu ích. Chưa xác định nguyên nhân từ clipping, biểu diễn hay đặc tính dữ liệu.

## 4. Khóa ngưỡng và đánh giá

Sau khi cả hai điều kiện hoàn thành, chương trình nạp riêng `raw_epoch2.pt` và `full_epoch2.pt`. Theo [evaluation.py](evaluation.py), xét các ngưỡng ROC validation và 0,5, tối đa hóa balanced accuracy (BA), coi đồng hạng theo np.isclose với rtol 1e-5, atol 1e-8, ưu tiên gần 0,5 rồi ngưỡng nhỏ hơn. Dự đoán dương khi p ≥ ngưỡng. [Khóa cả hai ngưỡng](runs/phobert_official_seed42/locked_thresholds.json) trước dự đoán test theo thứ tự trong mã và `recovery_20261218/resume.log`.

| Điều kiện | Ngưỡng nguyên gốc | BA validation | Accuracy test | Precision | Recall | F1 | BA test |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 0.48359808325767517 | 0,510377 | 0,507875 | 0,512230 | 0,406849 | 0,453498 | 0,508255 |
| Full | 0.4877418875694275 | 0,509564 | 0,495813 | 0,497457 | 0,450685 | 0,472917 | 0,495982 |

Ma trận nhầm lẫn test theo hàng nhãn thật, cột dự đoán. Mỗi điều kiện có 7.970 âm và 8.030 dương.

| Điều kiện | Nhãn thật | Dự đoán 0 | Dự đoán 1 |
|---|---:|---:|---:|
| Raw | 0 | 4.859 | 3.111 |
| Raw | 1 | 4.763 | 3.267 |
| Full | 0 | 4.314 | 3.656 |
| Full | 1 | 4.411 | 3.619 |

Nguồn [validation_summary.csv](runs/phobert_official_seed42/validation_summary.csv) và [metrics.csv](runs/phobert_official_seed42/metrics.csv). Full nhận diện thêm 352 dương thật nhưng tăng 545 dương giả. F1 cao hơn ở ngưỡng riêng không đồng nghĩa với xếp hạng tốt hơn.

![ROC và precision–recall trên test](runs/phobert_official_seed42/figures/test_curves.png)

### Đối chiếu cùng phân hoạch seed 42

| Mô hình | AUC Raw → Full | ΔAUC | AP Raw → Full | PR-AUC Raw → Full | BA Raw → Full |
|---|---|---:|---|---|---|
| LR | 0,572017 → 0,571705 | −0,000312 | 0,581269 → 0,581016 | 0,581161 → 0,580911 | 0,548011 → 0,549695 |
| HGB | 0,584509 → 0,581935 | −0,002574 | 0,596996 → 0,593895 | 0,596913 → 0,593803 | 0,555626 → 0,556130 |
| PhoBERT | 0,513769 → 0,501627 | −0,012142 | 0,510998 → 0,503689 | 0,510973 → 0,503637 | 0,508255 → 0,495982 |

[model_comparison.csv](runs/phobert_official_seed42/model_comparison.csv) dùng [LR/HGB tái dựng](runs/final_reconstruction/metrics.csv), tác vụ geography. AP là average precision, PR-AUC tích phân hình thang. Cả LR và HGB xếp hạng tốt hơn PhoBERT trên hai biểu diễn ở seed này. So sánh mang tính mô tả vì cách biểu diễn và huấn luyện khác nhau.

Theo [paired_auc_intervals.csv](runs/phobert_official_seed42/paired_auc_intervals.csv), **ΔAUC PhoBERT Full − Raw = −0,01214230, CI 95% [−0,02492726, +0,00009998]**. Lấy mẫu có hoàn lại riêng theo lớp, cùng chỉ số cặp cho hai mô hình, 200 lần, phân vị 2,5% và 97,5%. Cận trên dương rất nhỏ. Với 200 lần lặp, cận đuôi có thể dao động. Khoảng này phản ánh biến động lấy mẫu test có điều kiện trên hai mô hình đã fit, chưa tính biến động do huấn luyện lại.

## 5. Kiểm toán và độ nhạy số học

[Mã kiểm toán](phobert_official_audit.py) đối chiếu hash, 80.000 dòng duy nhất và thứ tự phân hoạch, nhãn từ dữ liệu, 32.000 xác suất mỗi tệp validation/test, miền [0,1], ngưỡng, AUC validation cuối, toàn bộ chỉ số test và CI. Các chỉ số tính lại khớp trong sai số tuyệt đối 1e-12. Đã xác minh các bước 1–3.000 của từng epoch, cờ cập nhật và clipping, bốn tệp checkpoint, hai PNG và **17/17 kiểm thử**. Xem `recovery_20261218/tests.log`, `audit_fp32.log` và `audit_fp32.exit`.

Lần kiểm toán đầu thất bại khi so sánh chính xác ngưỡng. Hàm predict trả về FP32. CSV ghi số thập phân ngắn đủ khôi phục FP32. Khi giữ ở FP64, giá trị Raw 0.48359808 nhỏ hơn ngưỡng gốc dù hai giá trị bằng nhau ở FP32. Có 236 dòng Raw trên mỗi tập đổi quyết định nếu đọc sai kiểu. Chỉ sửa bước chuyển cột probability về FP32 trong mã kiểm toán, giữ ngưỡng đầy đủ và mọi phép kiểm tra. Không tính lại dự đoán từ mô hình. SHA-256 hai tệp xác suất, ngưỡng, metrics và CI không đổi so với `recovery_20261218/scores_hashes.csv`. Bản mã kiểm toán trước sửa ở `recovery_20261218/audit_original.py`.

Theo [kiểm tra độ chính xác số](runs/phobert_official_seed42/recovery_20261218/precision_check.csv), trên 16.000 mẫu test Raw chỉ có 277 giá trị xác suất khác nhau trong [0,48359331, 0,48360482], Full có 39 trong [0,48774096, 0,48774254]. Đúng ngưỡng có 236 mẫu Raw và 1.841 mẫu Full. Vì vậy cần bảo toàn kiểu dữ liệu và quy tắc ≥ khi tái kiểm tra. Sự tập trung xác suất là đặc điểm của đầu ra hiện có, tách biệt với lỗi đọc CSV.

## 6. Giới hạn và đề xuất cho seed 43–44

Dữ liệu tổng hợp, một seed, hai epoch và một tác vụ suy luận giới hạn phạm vi kết luận. Pilot trước đã quan sát một phần test seed 42. Không dùng test để chọn cấu hình hoặc checkpoint. Khả năng suy luận yếu của một mô hình chưa chứng minh bảo vệ thành công, nhất là khi HGB vẫn khai thác được tín hiệu trên Full.

Sau phê duyệt, nên khóa trước phân hoạch tương ứng từng seed từ bản tái dựng, giữ nguyên cấu hình, kiểm tra hash đầu phân loại riêng theo seed, dùng chung dòng Raw/Full và ghi checkpoint ở biên epoch. Thêm kiểm thử đọc lại xác suất FP32 tại điểm bằng ngưỡng, ghi số giá trị phân biệt và độ phân tán validation làm chẩn đoán. Khóa cả hai ngưỡng mỗi seed trước test. Báo từng cặp và độ phân tán giữa ba seed, tách biệt với CI bootstrap theo dòng. Nếu nghiên cứu nguyên nhân đầu ra gần hằng, lập giao thức riêng dùng train/validation và đối chứng đã định trước. **Chưa chạy seed 43 hoặc 44.**
