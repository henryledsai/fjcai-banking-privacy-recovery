# Kiểm chứng kỹ thuật PhoBERT v2 cho suy luận địa lý

**Seed 42 · Smoke hoàn thành · Chưa chốt giao thức huấn luyện lớn.** V2 loại bỏ cắt trường trên cả 80.000 bản ghi của mỗi điều kiện. AMP vẫn bỏ cập nhật, khiến ngân sách học thực tế khác nhau. Đã dừng sau smoke. Đây là phần mở rộng theo [bài FJCAI 2027, mục VI](../../../FINAL_NCKH_FJCAI2027.docx), chưa phải so sánh chính thức với LR/HGB.

## Phạm vi và kiểm soát

Đối chiếu [hướng dẫn v1](PHOBERT_PILOT.md), [báo cáo retry1](runs/phobert_smoke_42_retry1/PHOBERT_PILOT_REPORT.md) và toàn bộ tệp của lượt đó. [Cấu hình v2](runs/phobert_smoke_42_v2/run.json) khác [v1](runs/phobert_smoke_42_retry1/run.json) duy nhất ở mô tả serialization. [Chỉ số dòng](runs/phobert_smoke_42_v2/split_indices.csv) trùng từng byte. Train 128, validation 64, test 64, mỗi tập cân bằng hai lớp, đúng tập cha của [bản dựng](runs/final_reconstruction/split_indices.csv).

Giữ vinai/phobert-base tại `ce23bbd954438fd5299906435183a8f9c93d009a`, PhobertTokenizer và Underthesea, Python 3.12.0, Transformers 4.57.3, PyTorch 2.8.0+cu126, RTX 3050 Laptop 4 GiB. Fine-tune riêng một epoch, AdamW 2e-5, weight decay 0,01, batch 2, tích lũy 8, clip norm 1, AMP FP16, gradient checkpointing. Không thay cơ chế token hóa bảo vệ, băm, nhiễu σ = 0,01 hay mã LR/HGB.

## Vì sao v1 mất dữ liệu và v2 xử lý thế nào

V1 dành 27 vị trí cho CLS và 26 SEP. Trong 229 vị trí còn lại, 21 trường đầu nhận 9, 5 trường cuối nhận 8. Dù bỏ qua tách từ tiếng Việt với chuỗi hex 32 ký tự, BPE vẫn tách mỗi tên Full thành 16–29 subword và địa chỉ thành 20–25. Cả hai chỉ giữ 9 ở 80.000/80.000 dòng. Không có dòng nào thực sự cần cắt do giới hạn 256.

[phobert_serialization.py](phobert_serialization.py) dùng chung ngân sách theo dòng, không phân bổ theo nhãn hay theo điều kiện. Giữ thứ tự 26 trường, bắt đầu CLS, sau mỗi giá trị có SEP. Kiểm tra cột cấm, thứ tự, trường trùng và ký hiệu phân cách trong giá trị. Nếu vượt 256 thì báo lỗi để tránh âm thầm mất dữ liệu. Giữ nguyên tách từ và hex. Với số thực, chuyển từ 8 chữ số có nghĩa sang repr(float) để đọc lại đúng giá trị float đã nạp. Không phục hồi độ chính xác ngoài CSV. Cách này cũng giữ cả sai khác nhỏ do số học dấu phẩy động, có thể làm tăng chi phí và tín hiệu không hữu ích.

[Phân tích toàn bộ](phobert_serialization_audit.py) dùng release_features với seed 42, loại hai nhãn và khóa trước khi mã hóa. Chỉ dùng dữ liệu đầu vào đã biến đổi, không đọc điểm mô hình hoặc dùng nhãn để thiết kế v2. Đếm chuỗi ID riêng cho từng giá trị phân biệt rồi tính độ dài theo tần suất thực. Không fit trên 80.000 dòng. Kết quả mô tả dữ liệu hiện có, chưa phải kiểm tra độc lập trên benchmark mới.

| Điều kiện | Biểu diễn | Min | Trung bình | P95 | Max | Dòng có trường bị cắt |
|---|---|---:|---:|---:|---:|---:|
| Raw | v1 trước và sau | 76 | 85,64 | 90 | 96 | 0 |
| Raw | v2 | 84 | 99,70 | 107 | 115 | 0 |
| Full | v1 trước cắt | 117 | 131,69 | 139 | 150 | 0 |
| Full | v1 sau cắt | 96 | 104,35 | 110 | 118 | 80.000 |
| Full | v2 | 150 | 165,47 | 172 | 181 | 0 |

Nguồn [lengths.csv](runs/phobert_serialization_42_v2/lengths.csv), gồm token đặc biệt, chưa padding. Không phát hiện nhập chung do riêng thao tác cắt v1 trên seed này. 5.100 tên và 16 địa chỉ vẫn phân biệt được, nhưng chuỗi chung tiền tố 9 subword có thể va chạm ở dữ liệu khác. V1 đã nhập chung một số **giá trị số trước cắt** do định dạng, ví dụ customer_value_score Raw từ 1.589 còn 739. V2 giữ nguyên số giá trị phân biệt trên cả 52 tổ hợp trường và điều kiện. Không suy ra mọi giá trị đều có ý nghĩa phân tích khác nhau.

## Độ ổn định và điều tra lỗi

- [Phát lại Full v1](runs/phobert_v1_full_amp_replay.csv) chỉ dùng 128 dòng train và quy tắc cũ. Hai lần phát lại cho loss 0,697521 và 7/8 như retry1. Lần đầu đoạn kiểm tra nhận sai số lượng giá trị trả về sau train, đã sửa để lấy log ở lần thứ hai. Batch 64, chuẩn gradient sau unscale trước clip là vô cùng. Gradient không hữu hạn ở intermediate.dense.weight của encoder lớp 1 và 3. GradScaler hạ 65.536 → 32.768, AdamW không chạy bước đó. Đây là bằng chứng tái hiện, v1 gốc không có log từng bước.
- [phobert_pilot.py](phobert_pilot.py) dùng hook sau optimizer.step để đếm cập nhật thực, ghi loss theo nhóm batch, gradient trước clip, tham số không hữu hạn, thang AMP, thời gian và VRAM. [Log v2](runs/phobert_smoke_42_v2/optimizer_steps.csv) cho thấy loss hữu hạn nhưng gradient ở roberta.encoder.layer.1.intermediate.dense.weight không hữu hạn tại batch 48 của cả hai điều kiện và batch 56 của Full. Cả hai hạ scale xuống 32.768, Full hạ tiếp xuống 16.384. Sau đó đều cập nhật thành công. Dấu hiệu phù hợp với tràn khi lan truyền ngược FP16. Chưa xác định phép toán đầu tiên phát sinh tràn. Clip sau unscale không phục hồi gradient đã vô hạn.
- PowerShell 5.1 tái hiện được mã 1 bằng Python chỉ ghi cảnh báo ra stderr rồi kết thúc bình thường qua `2>&1 | ForEach-Object`. Khi đó `$?` là False dù `$LASTEXITCODE` bằng 0. Đây là giải thích phù hợp nhất cho v1, không có mã Python độc lập của lần cũ. V2 gọi trực tiếp, lưu ngay `$LASTEXITCODE` rồi trả lại mã đó. Cả Python và lệnh bao đều trả 0. Cảnh báo đầu phân loại được khởi tạo mới là dự kiến.

## Kiểm thử và huấn luyện

15/15 kiểm thử đạt qua `python -B -m unittest discover -s tests -v`. [Sáu kiểm thử mới](tests/test_phobert_serialization.py) dùng tokenizer giả lập để kiểm tra thứ tự và quy tắc chung, giá trị lặp và khác hậu tố, đúng 256 và từ chối 257, nhãn và khóa cấm, SEP trong trường và bảo toàn float. Kiểm tra trên dữ liệu thực dùng tokenizer PhoBERT đã ghim. [Chẩn đoán smoke](runs/phobert_smoke_42_v2/serialization_diagnostics.csv) có 156 dòng, không cắt trường. Chuỗi Raw dài 87–114, Full 156–175.

| Phiên bản | Điều kiện | Loss trung bình | Cập nhật | Giây train | Đỉnh MiB |
|---|---|---:|---:|---:|---:|
| v1 | Raw | 0,708845 | 8/8 | Chưa ghi | 2593,67 |
| v1 | Full | 0,697521 | 7/8 | Chưa ghi | 2593,67 |
| v2 | Raw | 0,702927 | 7/8 | 4,49 | 2595,92 |
| v2 | Full | 0,701756 | 6/8 | 4,61 | 2595,92 |

[Lịch sử v1](runs/phobert_smoke_42_retry1/training_history.csv) và [v2](runs/phobert_smoke_42_v2/training_history.csv). Mỗi epoch có 64 batch. Đồng bộ CUDA quanh vòng train, gồm theo dõi gradient, loại thời gian nạp và suy luận. VRAM là đỉnh cấp phát tensor của PyTorch, không phải toàn bộ bộ nhớ thiết bị.

## Validation và test

| Điều kiện | Ngưỡng validation | BA validation | TN / FP / FN / TP test |
|---|---:|---:|---|
| Raw | 0,463361 | 0,562500 | 22 / 10 / 25 / 7 |
| Full | 0,542438 | 0,546875 | 21 / 11 / 23 / 9 |

| Test | ROC-AUC | Precision | Recall | F1 | BA | AP | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 0,513672 | 0,411765 | 0,218750 | 0,285714 | 0,453125 | 0,482665 | 0,468499 |
| Full | 0,497070 | 0,450000 | 0,281250 | 0,346154 | 0,468750 | 0,496562 | 0,475536 |

[Khoảng ghép cặp](runs/phobert_smoke_42_v2/paired_auc_intervals.csv) dùng 200 bootstrap phân tầng theo lớp trên cùng 64 dòng test. ΔAUC Full − Raw = −0,016602, CI 95% [−0,186621, +0,111328]. [V1](runs/phobert_smoke_42_retry1/paired_auc_intervals.csv) có ΔAUC −0,055664 và CI [−0,205103, +0,103540]. Cả hai chứa 0. Không chọn phiên bản theo test.

Đã đọc lại [validation](runs/phobert_smoke_42_v2/validation_probabilities.csv.gz) và [test](runs/phobert_smoke_42_v2/test_probabilities.csv.gz), mỗi tệp 128 dòng. Thứ tự, nhãn, xác suất trong [0,1], ngưỡng tính lại và [metrics](runs/phobert_smoke_42_v2/metrics.csv) cùng CI đều khớp trong sai số 1e-12. Kiểm tra tương tự cho retry1.

## Đề xuất trước khi triển khai chính thức

1. Giữ quy tắc toàn dòng v2 là ứng viên vì không cắt và không nhập chung trên seed 42. Kiểm tra lại chiều dài và tính phân biệt trước khi fit từng seed khác. Chưa thể tách ảnh hưởng của định dạng float khỏi bỏ cắt vì v2 thay cả hai.
2. Trước khi chạy lớn, đặt trước tiêu chí ổn định về số cập nhật thực tế. Kiểm chứng một chính sách precision thống nhất trên train và validation, chẳng hạn BF16 nếu thiết bị hỗ trợ hoặc FP32 nếu đủ VRAM. Không đổi chính sách trong lượt v2 này. Không bù riêng số bước theo kết quả test.
3. Khi đã duyệt, khóa revision, thứ tự trường, ngân sách huấn luyện, quy tắc chọn ngưỡng và seed 42–44. Dùng đúng phân hoạch LR/HGB để so sánh trên cùng dòng. Chọn phương án bằng kiểm tra kỹ thuật và validation, chấm test sau khi khóa thiết kế. Báo số cập nhật, thời gian và độ bất định theo seed. Mẫu smoke nhỏ, một seed và chênh lệch số cập nhật không cho phép kết luận về riêng tư, tính tương đương hoặc thứ hạng mô hình.

## Phụ lục theo trường trên toàn bộ dữ liệu

[fields.csv](runs/phobert_serialization_42_v2/fields.csv) ghi số đo chi tiết. Ba cột độ dài là min/trung bình/max subword của giá trị trước và sau cắt v1 và của v2. Cột cuối theo thứ tự giá trị đầu vào → v1 trước cắt → v1 sau cắt → v2. Mỗi hàng đo trên 80.000 bản ghi.

### RAW

| Trường | v1 trước | v1 sau | v2 | Cắt v1 → v2 | Số giá trị phân biệt |
|---|---|---|---|---|---|
| full_name | 1/2,26/3 | 1/2,26/3 | 1/2,26/3 | 0% → 0% | 5100 → 5100 → 5100 → 5100 |
| credit_sco | 1/1,45/2 | 1/1,45/2 | 1/1,45/2 | 0% → 0% | 291 → 291 → 291 → 291 |
| gender | 2/2,00/2 | 2/2,00/2 | 2/2,00/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| age | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 71 → 71 → 71 → 71 |
| occupation | 2/3,21/4 | 2/3,21/4 | 2/3,21/4 | 0% → 0% | 10 → 10 → 10 → 10 |
| balance | 2/4,06/6 | 2/4,06/6 | 2/4,06/6 | 0% → 0% | 79920 → 79920 → 79920 → 79920 |
| monthly_ir | 2/3,43/5 | 2/3,43/5 | 2/3,43/5 | 0% → 0% | 209 → 209 → 209 → 209 |
| address | 5/5,87/8 | 5/5,87/8 | 5/5,87/8 | 0% → 0% | 16 → 16 → 16 → 16 |
| tenure_ye | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 5 → 5 → 5 → 5 |
| married | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 4 → 4 → 4 → 4 |
| nums_card | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 5 → 5 → 5 → 5 |
| nums_service | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 8 → 8 → 8 → 8 |
| active_member | 2/2,00/2 | 2/2,00/2 | 2/2,00/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| last_active_date | 2/2,01/3 | 2/2,01/3 | 2/3,13/4 | 0% → 0% | 1614 → 1614 → 1614 → 1614 |
| last_transaction_month | 1/1,63/6 | 1/1,63/6 | 1/1,63/6 | 0% → 0% | 17132 → 17132 → 17132 → 17132 |
| created_date | 2/2,06/3 | 2/2,06/3 | 2/3,15/4 | 0% → 0% | 1643 → 1643 → 1643 → 1643 |
| customer_segment | 2/2,34/3 | 2/2,34/3 | 2/2,34/3 | 0% → 0% | 4 → 4 → 4 → 4 |
| engagement_score | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 83 → 83 → 83 → 83 |
| loyalty_level | 1/1,98/2 | 1/1,98/2 | 1/1,98/2 | 0% → 0% | 3 → 3 → 3 → 3 |
| digital_behavior | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 2 → 2 → 2 → 2 |
| risk_score | 2/2,81/3 | 2/2,81/3 | 2/2,81/3 | 0% → 0% | 4630 → 4630 → 4630 → 4630 |
| risk_segment | 1/1,07/2 | 1/1,07/2 | 1/1,07/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| cluster_group | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 4 → 4 → 4 → 4 |
| balance_income_ratio | 2/4,51/6 | 2/4,51/6 | 6/9,16/12 | 0% → 0% | 79993 → 79930 → 79930 → 79993 |
| customer_value_score | 1/1,93/3 | 1/1,93/3 | 2/4,58/10 | 0% → 0% | 1589 → 739 → 739 → 1589 |
| risk_credit_ratio | 2/6,05/8 | 2/6,05/8 | 2/10,58/14 | 0% → 0% | 71207 → 70880 → 70880 → 71207 |

### FULL

| Trường | v1 trước | v1 sau | v2 | Cắt v1 → v2 | Số giá trị phân biệt |
|---|---|---|---|---|---|
| full_name | 16/22,73/29 | 9/9,00/9 | 16/22,73/29 | 100% → 0% | 5100 → 5100 → 5100 → 5100 |
| credit_sco | 2/4,22/6 | 2/4,22/6 | 6/8,59/11 | 0% → 0% | 80000 → 79832 → 79832 → 80000 |
| gender | 2/2,00/2 | 2/2,00/2 | 2/2,00/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| age | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 71 → 71 → 71 → 71 |
| occupation | 2/3,21/4 | 2/3,21/4 | 2/3,21/4 | 0% → 0% | 10 → 10 → 10 → 10 |
| balance | 2/4,70/9 | 2/4,70/9 | 5/8,85/12 | 0% → 0% | 80000 → 79963 → 79963 → 80000 |
| monthly_ir | 2/4,38/9 | 2/4,38/9 | 5/8,83/11 | 0% → 0% | 80000 → 79912 → 79912 → 80000 |
| address | 20/22,61/25 | 9/9,00/9 | 20/22,61/25 | 100% → 0% | 16 → 16 → 16 → 16 |
| tenure_ye | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 5 → 5 → 5 → 5 |
| married | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 4 → 4 → 4 → 4 |
| nums_card | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 5 → 5 → 5 → 5 |
| nums_service | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 8 → 8 → 8 → 8 |
| active_member | 2/2,00/2 | 2/2,00/2 | 2/2,00/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| last_active_date | 2/2,01/3 | 2/2,01/3 | 2/3,13/4 | 0% → 0% | 1614 → 1614 → 1614 → 1614 |
| last_transaction_month | 1/1,63/6 | 1/1,63/6 | 1/1,63/6 | 0% → 0% | 17132 → 17132 → 17132 → 17132 |
| created_date | 2/2,06/3 | 2/2,06/3 | 2/3,15/4 | 0% → 0% | 1643 → 1643 → 1643 → 1643 |
| customer_segment | 2/2,34/3 | 2/2,34/3 | 2/2,34/3 | 0% → 0% | 4 → 4 → 4 → 4 |
| engagement_score | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 83 → 83 → 83 → 83 |
| loyalty_level | 1/1,98/2 | 1/1,98/2 | 1/1,98/2 | 0% → 0% | 3 → 3 → 3 → 3 |
| digital_behavior | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 2 → 2 → 2 → 2 |
| risk_score | 2/5,01/6 | 2/5,01/6 | 7/9,71/12 | 0% → 0% | 80000 → 79897 → 79897 → 80000 |
| risk_segment | 1/1,07/2 | 1/1,07/2 | 1/1,07/2 | 0% → 0% | 2 → 2 → 2 → 2 |
| cluster_group | 1/1,00/1 | 1/1,00/1 | 1/1,00/1 | 0% → 0% | 4 → 4 → 4 → 4 |
| balance_income_ratio | 2/4,50/7 | 2/4,50/7 | 5/9,15/12 | 0% → 0% | 80000 → 79936 → 79936 → 80000 |
| customer_value_score | 2/4,18/6 | 2/4,18/6 | 5/8,83/11 | 0% → 0% | 80000 → 79636 → 79636 → 80000 |
| risk_credit_ratio | 3/6,08/8 | 3/6,08/8 | 7/10,66/13 | 0% → 0% | 80000 → 79935 → 79935 → 80000 |
