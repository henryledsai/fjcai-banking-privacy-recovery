# ViDeBERTa Base · Chẩn đoán độ ổn định huấn luyện

**Seed 42 · 19/12/2026 · Chưa có cấu hình đủ điều kiện chạy medium pilot.**

Cả 12 lượt đều hoàn tất 120 cập nhật hợp lệ. Không lượt nào ghi nhớ được 16/16 mẫu tại bất kỳ mốc đánh giá nào. Mức cao nhất là 13/16. Giảm learning rate xuống 1e−5 giúp giữ lại một phần khả năng phân biệt ở cuối cả hai điều kiện, nhưng độ chính xác còn dao động mạnh. Chuyển sang FP32, tăng ngưỡng clipping hoặc đóng băng backbone đều không giải quyết được vấn đề trên cả hai điều kiện.

**Kết luận kỹ thuật có độ chắc chắn cao nhất** là mô hình thực sự cập nhật trọng số FP32. Không phát hiện lỗi ghép nhãn hoặc mất toàn bộ các cập nhật nhỏ do lưu tham số dưới dạng BF16. Có bằng chứng biến thiên biểu diễn suy giảm trong một số lượt. Chưa xác định một nguyên nhân duy nhất.

## 1. Thiết kế và giới hạn dữ liệu

[Giao thức khóa trước khi chạy](VIDEBERTA_STABILITY_PROTOCOL.md) quy định sáu nhánh trên Raw và Full, cùng 16 dòng train cố định. Đọc lại [kiểm chứng kỹ thuật](VIDEBERTA_TECHNICAL_VALIDATION.md), [giao thức pilot](VIDEBERTA_PILOT_PROTOCOL.md) và [replay cũ](runs/videberta_sanity_42/diagnostic_replay/training_history.csv). Không dùng nhãn validation, test hay chỉ số test để lựa chọn cấu hình. Không huấn luyện medium hoặc dùng seed khác.

[Manifest](runs/videberta_stability_42/manifest.json) ghi chỉ số, nhãn, hash chuỗi theo dòng, mã và khởi tạo. Nguồn là [16 dòng train của sanity cũ](runs/videberta_sanity_42/split_indices.csv), tám TP.HCM và tám địa phương khác. Đối chiếu với tập train cha, chỉ chọn nhãn nguồn của 16 dòng, kiểm tra từng cặp chỉ số–nhãn với replay. Đọc khối ID V2 có checksum và lấy chuỗi theo offset của đúng các dòng này. Mỗi điều kiện có 16 chuỗi khác nhau, không có hai chuỗi giống nhau mang nhãn mâu thuẫn. Không sinh lại token hay nhiễu trên tập con.

Checkpoint Fsoft-AIC/videberta-base revision `a27c8175098cc2b2b55585763fe26c60b117804c`. Mỗi lượt nạp mới pretrained, khởi tạo pooler và classifier seed 42, đối chiếu hash toàn trạng thái khởi tạo với [model.json](runs/videberta_prepare_42/model.json). Không chuyển trọng số giữa các lượt. Giữ nguyên serialization, batch, thứ tự shuffle và ngân sách 120 cập nhật. Nhánh A chạy lại để bổ sung phép đo còn thiếu. [Đối chiếu A](runs/videberta_stability_42/baseline_replay.csv) cho sai khác cực đại bằng 0 ở loss train và norm trước clipping từng bước, loss và accuracy eval tại các mốc chung của cả hai điều kiện.

### Tiêu chí đã khóa

Mỗi lượt phải hoàn thành với loss, gradient, cập nhật hữu hạn và đúng các khối cần học. Loss eval cuối giảm ít nhất 30% so với ban đầu, trung bình năm mốc cuối thấp hơn năm mốc đầu. Yêu cầu 16/16 đúng ở cả năm bước 100, 105, 110, 115 và 120, đồng thời kiểm tra mất phân biệt nghiêm trọng sau khi đạt hoàn hảo. Không lượt nào đạt 16/16 nên điều kiện sau hoàn hảo không được kích hoạt. Không diễn giải cờ này như bằng chứng không có co cụm. Không có nhánh đạt để kích hoạt lặp lại độc lập. Phép tái hiện A chỉ kiểm chứng baseline. Không tiến hành tìm kiếm thêm hoặc thử learning rate phân biệt.

## 2. Kiểm toán mã và phép đo

- [Adapter](videberta_data.py) dùng CLS=1 ở đầu, 26 SEP=2 và SEP cuối, không có PAD=0, UNK=3 hay MASK=4 trong chuỗi chưa đệm. Padding bên phải theo microbatch. Kiểm tra attention mask đúng bằng vị trí khác PAD. Không truyền token_type_ids, config có type_vocab_size=0. Nhãn 1 là TP.HCM. Trong mỗi bước, đối chiếu ngược ID bỏ padding về dòng, kiểm tra nhãn từng dòng và đủ 16 dòng đúng một lần. [Kiểm toán](videberta_stability_audit.py) kiểm tra thứ tự trùng giữa 12 lượt.
- [Mã pilot](videberta_pilot.py) và [runner chẩn đoán](videberta_stability.py) dùng DebertaV2ForSequenceClassification. Đã so tệp modeling_deberta_v2.py cài đặt với [mã Transformers v4.57.3](https://raw.githubusercontent.com/huggingface/transformers/v4.57.3/src/transformers/models/deberta_v2/modeling_deberta_v2.py) sau chuẩn hóa xuống dòng, nội dung khớp. [Tài liệu phiên bản tương ứng](https://huggingface.co/docs/transformers/v4.57.3/en/model_doc/deberta-v2) mô tả giao diện mô hình. ContextPooler lấy vector đầu chuỗi qua dropout, dense và activation. Tiếp theo là dropout và classifier hai lớp. Nhãn long, đối chiếu loss với cross entropy của logits FP32 trên từng microbatch.
- model.train() trước mỗi cập nhật, gradient checkpointing không reentrant. Một nhóm AdamW, weight decay 0,01 cho cả nhóm, foreach=False, learning rate cố định, không scheduler hoặc GradScaler. zero_grad(set_to_none=True) một lần, 8 backward mỗi lần loss chia 8 trên 2 dòng, sau đó clip L2 toàn nhóm và một optimizer.step. Hook kiểm tra đủ cập nhật. F chỉ học pooler và classifier, không có gradient backbone. Dropout backbone vẫn theo chế độ train ở F, vì thế đây không phải probe tuyến tính trên embedding tĩnh.
- Mốc 0 và mỗi 5 bước đánh giá FP32 trong inference_mode và eval, kiểm tra tất cả mô-đun con đều tắt chế độ train. Accuracy dựa trên p lớp 1 ≥ 0,5. Tính lại accuracy, SD và log loss từ 16 xác suất lưu ở từng mốc. Loss train lấy trung bình 8 microbatch với dropout, nên có thể khác loss eval ở cùng bước.
- Mỗi bước lưu norm backbone, head (pooler và classifier), norm chung trước và sau clip, hệ số min(1, giới hạn / (norm + 10⁻⁶)), LR, thứ tự dòng, thời gian và đỉnh bộ nhớ. Bước 1 và mỗi 5 bước đo chuẩn hiệu tham số thật trước và sau step, tỷ số trên chuẩn trước bước và thay đổi tích lũy so với khởi tạo. [Các mốc 0, 10, 30, 60, 90, 120](runs/videberta_stability_42/milestones.csv) và [kiểm tra số học](runs/videberta_stability_42/checks.csv) lưu riêng. Ô cập nhật tại bước 0 để trống vì chưa có step.
- Không xác nhận lỗi triển khai trong nhánh pilot hiện tại. Không sửa mã cũ nên không có bản vá hoặc regression test cho lỗi cũ mới phát hiện. Các kiểm tra bất biến được thêm trong runner và script kiểm toán riêng. Không gọi lại bộ test cũ có sử dụng các phân hoạch ngoài 16 dòng.

### BF16 và khả năng giữ cập nhật nhỏ

[Dtype thực đo A](runs/videberta_stability_42/A_raw_1/dtype.json) và [E](runs/videberta_stability_42/E_raw_1/dtype.json) phân biệt autocast với kiểu lưu tham số. A–D và F có logits train BF16, E có logits FP32. Tham số, gradient, loss, exp_avg, exp_avg_sq và bộ đếm step của AdamW là FP32. Tất cả khối cần học có thay đổi đo được ở các mốc. Tham số backbone F giữ nguyên hash.

Trong 460.708 lần quan sát phần tử ma trận classifier có thay đổi FP32 ở các bước lấy mẫu (có lặp phần tử qua thời gian), 406.126 lần, khoảng 88,2%, sẽ cho cùng giá trị nếu ép riêng hai đầu bước sang BF16. Đây là phép mô phỏng làm tròn sau đo, không phải tỷ lệ optimizer bỏ bước. Các cập nhật nhỏ vẫn được tích lũy trong trọng số FP32. Autocast có thể làm thay đổi đường đi số học của forward/backward. Dữ liệu không cho thấy việc ép trực tiếp tham số hoặc trạng thái AdamW sang BF16 gây thất bại.

## 3. Kết quả 12 lượt

Nguồn [summary.csv](runs/videberta_stability_42/summary.csv). Dấu chấm là dấu thập phân. Max và cuối là số đúng trên 16 dòng ở eval. 8/16 tương ứng 50%, 13/16 tương ứng 81,25%. Norm là trung bình trước clip. D là độ phân tán CLS cuối, tính bằng RMS khoảng cách tới tâm chia chuẩn trung bình. MiB là đỉnh cấp phát PyTorch. Thời gian train gồm kiểm tra trong vòng bước và sao chép tham số trước bước ở các mốc, không bao gồm toàn bộ phân tích sau cập nhật.

| Nhánh | Dữ liệu | Precision | LR | Clip | Max | Cuối | Loss đầu → cuối | Norm TB | Clip % | D cuối | MiB | Giây | Đạt |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| A | Raw | BF16 | 2e−5 | 1 | 13 | 8 | 0.697367 → 0.693593 | 9.54 | 97.50 | 0.008116 | 3590 | 160.7 | Không |
| A | Full | BF16 | 2e−5 | 1 | 13 | 8 | 0.700208 → 0.692832 | 18.55 | 98.33 | 0.005735 | 3594 | 171.0 | Không |
| B | Raw | BF16 | 1e−5 | 1 | 13 | 13 | 0.697367 → 0.640993 | 22.78 | 100 | 0.266130 | 3589 | 195.3 | Không |
| B | Full | BF16 | 1e−5 | 1 | 12 | 11 | 0.700208 → 0.633043 | 103.36 | 100 | 0.362160 | 3594 | 185.0 | Không |
| C | Raw | BF16 | 5e−6 | 1 | 10 | 9 | 0.697367 → 0.687342 | 60.97 | 100 | 0.085050 | 3589 | 197.6 | Không |
| C | Full | BF16 | 5e−6 | 1 | 11 | 10 | 0.700208 → 0.675430 | 37.88 | 100 | 0.146330 | 3594 | 186.3 | Không |
| D | Raw | BF16 | 2e−5 | 5 | 10 | 8 | 0.697367 → 0.693205 | 16.06 | 38.33 | 0.002581 | 3589 | 206.9 | Không |
| D | Full | BF16 | 2e−5 | 5 | 11 | 8 | 0.700208 → 0.693115 | 4.11 | 20.00 | 0.001962 | 3594 | 186.3 | Không |
| E | Raw | FP32 | 2e−5 | 1 | 9 | 8 | 0.697367 → 0.693179 | 11.16 | 86.67 | 0.000642 | 3588 | 184.4 | Không |
| E | Full | FP32 | 2e−5 | 1 | 12 | 11 | 0.700208 → 0.596250 | 16.26 | 98.33 | 0.469420 | 3593 | 203.3 | Không |
| F | Raw | BF16 | 2e−5 | 1 | 9 | 7 | 0.697367 → 0.694886 | 1.10 | 82.50 | 0.136799 | 759 | 46.9 | Không |
| F | Full | BF16 | 2e−5 | 1 | 9 | 7 | 0.700208 → 0.695499 | 1.12 | 91.67 | 0.114835 | 775 | 43.8 | Không |

Đã kiểm toán 1.440 cập nhật, 300 mốc eval gồm khởi tạo. Không OOM, NaN hoặc Inf. Thời gian các vòng train cộng khoảng 32,8 phút. Thời gian thực toàn đợt khoảng 37 phút. Mức dự trữ PyTorch cực đại 4.162 MiB vượt VRAM danh định 4 GiB, không diễn giải thành bộ nhớ vật lý thực dùng. Đỉnh cấp phát khoảng 3.594 MiB ở nhánh full fine-tuning cho thấy ít dư địa với batch hiện tại.

![Loss train](runs/videberta_stability_42/figures/loss.png)
![Accuracy eval](runs/videberta_stability_42/figures/accuracy.png)

## 4. Phân tích các đối chứng

### Learning rate

B cho kết quả cuối cân bằng hơn giữa hai điều kiện so với A và C. Dù vậy, trong năm mốc cuối [B Raw](runs/videberta_stability_42/B_raw_1/eval.csv) lần lượt đúng 8, 11, 10, 11, 13 dòng và [B Full](runs/videberta_stability_42/B_full_1/eval.csv) đúng 8, 7, 10, 9, 11. Loss cuối chỉ giảm khoảng 8,1% và 9,6%. B Full có norm trung bình lớn nhất bảng. Giảm tiếp xuống 5e−6 khiến mức cải thiện cuối nhỏ hơn. Không có quan hệ đơn điệu giữa giảm LR và khả năng ghi nhớ.

### Gradient clipping

D giảm tỷ lệ clip từ 97,5% xuống 38,3% ở Raw và từ 98,3% xuống 20% ở Full. Cả hai vẫn kết thúc ở 8/16, SD xác suất còn khoảng 0,000157 và 0,000142. Ngược lại, B bị clip ở mọi bước nhưng còn phân biệt được một phần. Như vậy ngưỡng 1 có can thiệp mạnh vào gradient, nhưng tần suất clip đơn lẻ không giải thích thành công hay thất bại. Norm sau clipping không đồng nhất với chuẩn thay đổi tham số của AdamW.

![Norm gradient](runs/videberta_stability_42/figures/gradient.png)
![Tỷ lệ clipping](runs/videberta_stability_42/figures/clipping.png)

### Precision và suy giảm biểu diễn

Cùng khởi tạo, CLS ban đầu ở Raw/Full là 0,136799/0,114835. [A Raw](runs/videberta_stability_42/A_raw_1/eval.csv) dao động, mất phân biệt sau bước 110. A Full co cụm rõ vào cuối. D cũng có độ phân tán thấp. [E Raw](runs/videberta_stability_42/E_raw_1/eval.csv) với FP32 có D cuối 0,000642 và SD xác suất 0,0000124, trong khi [E Full](runs/videberta_stability_42/E_full_1/eval.csv) có D cuối 0,46942 và SD 0,12744. E Full có loss cuối thấp nhất nhưng chỉ đúng 11/16. FP32 không khắc phục được cả cặp. Suy giảm ở FP32 cho thấy BF16 không phải điều kiện cần cho hiện tượng này.

![Độ phân tán CLS](runs/videberta_stability_42/figures/representation.png)
![Độ lệch chuẩn xác suất](runs/videberta_stability_42/figures/probability.png)

### Đóng băng backbone

F giữ độ phân tán CLS eval ở mức khởi tạo trên cả hai điều kiện. Pooler và classifier có cập nhật, song accuracy cuối chỉ 7/16. Đầu ra có biến thiên mà vẫn phân biệt kém. Đối chứng này cho thấy chỉ huấn luyện đầu phân loại theo lịch hiện tại chưa đủ. Không thể suy ra mọi cách khai thác biểu diễn pretrained đều thất bại. F không phải Frozen Probe bằng LR.

![Chi phí](runs/videberta_stability_42/figures/cost.png)

## 5. Quyết định và khả năng so sánh với PhoBERT

**Chưa đề xuất cấu hình nào để chạy medium pilot.** B là ứng viên hợp lý nhất để nghiên cứu tiếp ở quy mô sanity vì loss cuối giảm trên cả hai điều kiện, biến thiên còn duy trì và nhu cầu bộ nhớ gần A. Không chấp nhận B như cấu hình đã ổn định. Đổi LR thành 1e−5 sẽ làm khác giao thức PhoBERT 2e−5. Nếu sau này thử tiếp, cần giữ A như đối chứng cùng lịch và tách riêng kết quả điều chỉnh theo kiến trúc, báo rõ ngân sách thử và tiêu chí chốt trước đánh giá.

Một giả thuyết cần kiểm chứng riêng là động học cập nhật giữa backbone và head chưa cân bằng. Có thể xem xét đối chứng LR riêng từng khối trong một giao thức mới, giữ cùng 16 dòng và tiêu chí, thay đúng một yếu tố. Chưa thực hiện thí nghiệm đó. Các thay đổi đã quan sát cho thấy nhạy với cấu hình và biểu diễn đầu vào, chưa đủ quy nguyên nhân cho một khối cụ thể. Khả năng ghi nhớ 16 mẫu chỉ là điều kiện kiểm tra kỹ thuật, không dự đoán khả năng khái quát hóa. Không triển khai medium hoặc mô hình khác.

## 6. Tệp kiểm toán

[Thư mục kết quả](runs/videberta_stability_42/) chứa progress.json, manifest.json, summary.csv, checks.csv, baseline_replay.csv, milestones.csv và bảy PNG 300 DPI. Mỗi thư mục nhánh có steps.csv, eval.csv, dtype.json và result.json. Ví dụ [A Raw theo bước](runs/videberta_stability_42/A_raw_1/steps.csv), [E Full theo bước](runs/videberta_stability_42/E_full_1/steps.csv), [F Full theo bước](runs/videberta_stability_42/F_full_1/steps.csv). Các cột cập nhật tham số chỉ có giá trị ở bước 1 và bội số của 5. Thứ tự xác suất p0…p15 khớp chỉ số trong manifest. Không lưu checkpoint lớn hoặc chỉnh sửa kết quả pilot.
