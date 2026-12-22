# ViDeBERTa đóng băng và Logistic Regression · Seed 42

**19/12/2026 · Phân tích khám phá trên phân hoạch đã quan sát.** Không thấy bằng chứng rõ rằng LR khai thác được tín hiệu địa lý hữu ích từ hai biểu diễn ViDeBERTa ở seed này. ROC-AUC test từ 0,4950 đến 0,5018, gần mức ngẫu nhiên. Xác suất vẫn phân tán và mỗi probe cho 16.000 giá trị khác nhau. Đây là trường hợp khả năng xếp hạng yếu dù không có hiện tượng đầu ra gần hằng như một số lượt fine-tuning PhoBERT.

## 1. Thiết kế và đối chứng

[Giao thức khóa](VIDEBERTA_FROZEN_PROBE_PROTOCOL.md) được ghi trước khi trích xuất, độc lập với [sanity G/H](VIDEBERTA_FINAL_DIAGNOSTICS_REPORT.md). Chỉ seed 42, 48.000 train, 16.000 validation và 16.000 test. [Chỉ số dòng](runs/videberta_frozen_probe_seed42/split_indices.csv) khớp cả phân hoạch LR/HGB và PhoBERT. Cùng nhãn TP.HCM = 1 và thứ tự từng mẫu. Bộ dữ liệu tổng hợp 80.000 dòng, [fingerprint và thứ tự trường](runs/videberta_frozen_probe_seed42/pretrained.json). Không có origin_province, exit hay khóa định danh trong đầu vào.

Dùng [ID V2 đã kiểm chứng](runs/videberta_prepare_42/run.json), 26 trường sau feature engineering. Full dùng mã 128 bit theo trường cho tên và địa chỉ, nhiễu nhân Gaussian σ=0,01 theo seed và trường, tính lại đặc trưng dẫn xuất. Giữ nguyên cách biểu diễn số, mã hex và ranh giới trường. ViDeBERTa dùng PyVi và DebertaV2TokenizerFast Unigram, khác Underthesea và PhobertTokenizer. CLS=1, SEP=2, PAD=0. Tối đa 256 token, không cắt. Phép so sánh giữa hai encoder cũng chịu ảnh hưởng của tokenizer và phân đoạn từ.

**Trích xuất.** [Mã chạy](videberta_frozen.py) nạp Fsoft-AIC/videberta-base revision a27c8175098cc2b2b55585763fe26c60b117804c bằng AutoModel, không nạp checkpoint fine-tuned, không head phân loại hoặc pooler. Toàn bộ backbone đóng băng, eval và inference_mode, FP32 CUDA, batch 16. Mỗi forward trả cùng last_hidden_state cho First (CLS ở vị trí 0) và Mean (trung bình subword nội dung theo attention mask, loại CLS, mọi SEP và padding). Các marker vẫn tham gia self-attention. Mean cho trọng số theo subword, không cân bằng trọng số giữa các trường.

**Fit và khóa ngưỡng.** StandardScaler và LR fit riêng từng biểu diễn bằng FP64 trên train. L2, C=1, lbfgs, max_iter=1.000, tol=0,0001, random_state=42, intercept, không trọng số lớp hoặc warm start. [Cấu hình](runs/videberta_frozen_probe_seed42/config.json) được đối chiếu với Frozen PhoBERT. Tối đa balanced accuracy (BA) trên validation, đồng hạng theo dung sai của [evaluation.py](evaluation.py), ưu tiên gần 0,5 rồi nhỏ hơn. Khóa cả bốn hash mô hình và ngưỡng trong [locked.json](runs/videberta_frozen_probe_seed42/locked.json) trước dự báo test. Dự đoán dương khi p ≥ ngưỡng. Không điều chỉnh pooling, LR hay ngưỡng theo test.

## 2. Biểu diễn

Mỗi ma trận có 80.000 × 768 phần tử FP32, 80.000 vector phân biệt. Không NaN, Inf hoặc chiều có phương sai ≤ 10⁻¹². [Phương sai 3.072 chiều](runs/videberta_frozen_probe_seed42/variance.csv) và [tổng hợp](runs/videberta_frozen_probe_seed42/embedding_stats.csv). Dấu chấm trong bảng là dấu thập phân. Mean và SD tính trên mọi phần tử, L2 trung bình theo hàng. Rank hiệu dụng là exp entropy của tỷ trọng trị riêng covariance. D đo RMS khoảng cách tới tâm chia chuẩn trung bình. Cosine cặp và D₅₁₂ dùng cùng 512 dòng validation đầu của PhoBERT. Các thống kê toàn bộ ma trận không tham gia fit.

| Probe | Mean | SD | L2 | Phương sai min–max | Rank hiệu dụng | Cosine 512 | D₅₁₂ | D toàn bộ |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| First Raw | 0.00869 | 0.96087 | 26.627 | 0.000958–0.425291 | 14.18 | 0.98545 | 0.12063 | 0.11675 |
| First Full | 0.01013 | 0.96396 | 26.711 | 0.001557–0.606170 | 22.44 | 0.97787 | 0.14781 | 0.14967 |
| Mean Raw | 0.01188 | 0.80069 | 22.130 | 0.003234–1.411450 | 9.97 | 0.89715 | 0.32612 | 0.32840 |
| Mean Full | 0.01441 | 0.82470 | 22.785 | 0.007009–1.736190 | 14.33 | 0.82706 | 0.41575 | 0.41947 |

![Độ phân tán trên 512 dòng chung](runs/videberta_frozen_probe_seed42/figures/dispersion.png)

Rank hiệu dụng thấp hơn [Frozen PhoBERT seed 42](runs/phobert_frozen_probe_seed42/embedding_stats.csv), nơi First đạt 86,88/74,88 và Mean 101,39/101,13. Biến thiên của ViDeBERTa tập trung vào ít hướng hơn. Mean ViDeBERTa có D₅₁₂ cao hơn Mean PhoBERT nhưng AUC thấp hơn. Chưa thể quy chênh lệch xếp hạng cho rank, kiến trúc hay một loại tokenizer riêng lẻ.

## 3. Hội tụ, validation và xác suất

| Probe | Vòng LR | Ngưỡng | AUC val | BA val | SD p test | Brier test | Log loss test | TN / FP / FN / TP |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| First Raw | 596 | 0.51369572 | 0.501479 | 0.505581 | 0.061885 | 0.253631 | 0.700830 | 4748 / 3222 / 4762 / 3268 |
| First Full | 437 | 0.60453269 | 0.497125 | 0.502716 | 0.064032 | 0.254486 | 0.703201 | 7622 / 348 / 7706 / 324 |
| Mean Raw | 771 | 0.53167392 | 0.508077 | 0.509348 | 0.063761 | 0.254184 | 0.702068 | 5553 / 2417 / 5630 / 2400 |
| Mean Full | 524 | 0.34853145 | 0.488987 | 0.501114 | 0.062641 | 0.254523 | 0.702695 | 125 / 7845 / 119 / 7911 |

[Metrics](runs/videberta_frozen_probe_seed42/metrics.csv) xác nhận cả bốn LR hội tụ và mỗi probe có 16.000 xác suất phân biệt trên từng tập validation và test. [Dự báo hằng](runs/videberta_frozen_probe_seed42/constant.csv) lấy tỷ lệ dương train 24.088/48.000, Brier 0,249996 và log loss 0,693140. Cả bốn probe đều kém hơn mốc này trên cả hai hàm mất mát.

Điểm F1 của Mean Full cần đọc cùng ma trận nhầm lẫn. Ngưỡng validation thấp dẫn tới 15.756/16.000 dự đoán dương, recall 98,52% nhưng chỉ nhận ra 125 trong 7.970 âm thật. First Full chỉ dự đoán dương 672 dòng. Hai quyết định gần đối cực có BA xấp xỉ 0,5. F1 cao ở Mean Full không chứng minh xếp hạng tốt. Phân phối hai lớp chồng lấn và ngưỡng tối ưu validation có thể nhạy khi tín hiệu yếu.

![Xác suất theo nhãn thật](runs/videberta_frozen_probe_seed42/figures/probabilities.png)
![Ma trận nhầm lẫn của bảy phương pháp](runs/videberta_frozen_probe_seed42/figures/confusion.png)

## 4. So sánh cùng phân hoạch seed 42

[14 dòng đầy đủ](runs/videberta_frozen_probe_seed42/comparison.csv) gồm cả ngưỡng và confusion counts. LR/HGB là mô hình trên bảng từ bản tái dựng. PhoBERT là fine-tune toàn mô hình ở epoch 2. Pho-First và Pho-Mean là PhoBERT đóng băng cộng LR. Vi-First và Vi-Mean là ViDeBERTa đóng băng cộng LR. Full là điều kiện bảo vệ. AP là Average Precision, PR-AUC dùng hình thang. Không đưa smoke hoặc sanity vào bảng.

| Phương pháp | Điều kiện | ROC-AUC | Accuracy | Precision | Recall | F1 | BA | AP | PR-AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LR | Raw | 0.572017 | 0.547500 | 0.567846 | 0.411706 | 0.477332 | 0.548011 | 0.581269 | 0.581161 |
| LR | Full | 0.571705 | 0.549313 | 0.564255 | 0.447821 | 0.499340 | 0.549695 | 0.581016 | 0.580911 |
| HGB | Raw | 0.584509 | 0.554875 | 0.594623 | 0.355293 | 0.444808 | 0.555626 | 0.596996 | 0.596913 |
| HGB | Full | 0.581935 | 0.555188 | 0.614612 | 0.304857 | 0.407558 | 0.556130 | 0.593895 | 0.593803 |
| PhoBERT | Raw | 0.513769 | 0.507875 | 0.512230 | 0.406849 | 0.453498 | 0.508255 | 0.510998 | 0.510973 |
| PhoBERT | Full | 0.501627 | 0.495813 | 0.497457 | 0.450685 | 0.472917 | 0.495982 | 0.503689 | 0.503637 |
| Pho-First | Raw | 0.535884 | 0.523063 | 0.535167 | 0.378082 | 0.443115 | 0.523608 | 0.529889 | 0.529788 |
| Pho-First | Full | 0.537455 | 0.525125 | 0.529834 | 0.477709 | 0.502423 | 0.525303 | 0.532487 | 0.532368 |
| Pho-Mean | Raw | 0.545802 | 0.529813 | 0.525666 | 0.646575 | 0.579885 | 0.529373 | 0.542599 | 0.542438 |
| Pho-Mean | Full | 0.537422 | 0.525875 | 0.528491 | 0.512827 | 0.520541 | 0.525924 | 0.530703 | 0.530568 |
| Vi-First | Raw | 0.501775 | 0.501000 | 0.503544 | 0.406974 | 0.450138 | 0.501354 | 0.502793 | 0.502624 |
| Vi-First | Full | 0.495675 | 0.496625 | 0.482143 | 0.040349 | 0.074466 | 0.498342 | 0.499046 | 0.498891 |
| Vi-Mean | Raw | 0.501618 | 0.497063 | 0.498235 | 0.298879 | 0.373628 | 0.497808 | 0.501911 | 0.501782 |
| Vi-Mean | Full | 0.495031 | 0.502250 | 0.502094 | 0.985181 | 0.665181 | 0.500432 | 0.498467 | 0.498309 |

![AUC seed 42](runs/videberta_frozen_probe_seed42/figures/auc.png)
![ROC](runs/videberta_frozen_probe_seed42/figures/roc.png)
![Precision–Recall](runs/videberta_frozen_probe_seed42/figures/pr.png)

ViDeBERTa thấp hơn PhoBERT đóng băng tương ứng khoảng 0,0341–0,0442 AUC. Chênh lệch giữa hai pooling ViDeBERTa dưới 0,001 AUC ở cả hai điều kiện. LR/HGB đạt AUC cao hơn mọi phương pháp Transformer ở seed này. Đây là đối chiếu mô tả, không phải kiểm định giữa kiến trúc.

### Full − Raw

[Bootstrap ghép cặp](runs/videberta_frozen_probe_seed42/paired.csv) lấy lại 200 lần riêng theo lớp, cùng chỉ số dòng trong cặp, seed 42, CI phân vị 95%.

| Pooling | ΔAUC | CI 95% |
|---|---:|---:|
| First | −0.006100 | [−0.020242, +0.005579] |
| Mean | −0.006587 | [−0.019035, +0.004687] |

Cả hai khoảng chứa 0. Không khẳng định Full làm giảm suy luận, không chứng minh tương đương và không dùng khoảng này để kiểm định AUC riêng với mức 0,5. Test đã được xem, hai mô hình có khả năng xếp hạng thấp và dữ liệu chỉ là tổng hợp. Không suy ra bảo đảm riêng tư. [Khoảng cho cả bảy phương pháp](runs/videberta_frozen_probe_seed42/paired_all.csv) giữ nguyên cách ghép cặp.

## 5. Chi phí và tính tái sử dụng

Ổ D còn 73,1 GiB trước chạy. [Manifest](runs/videberta_frozen_probe_seed42/manifest.json) ghi hash SHA-256 của 80 tệp NPY FP32, tổng 983.050.240 byte. Để tái sử dụng, chọn cùng điều kiện và pooling, nối theo first_row tăng dần (mỗi khối 4.000 hàng) rồi lập chỉ mục theo row_index. Hash backbone trước và sau bằng nhau, trùng hash pretrained đã kiểm chứng. Phần trích xuất không cập nhật tham số.

| Điều kiện | Forward + pooling (s) | Đỉnh cấp phát / dự trữ (MiB) | Fit First / Mean (s) |
|---|---:|---:|---:|
| Raw | 622.84 | 907 / 998 | 11.58 / 12.81 |
| Full | 1029.67 | 1020 / 1228 | 8.07 / 8.92 |

[Chi phí](runs/videberta_frozen_probe_seed42/cost.csv) chỉ tính forward một lần cho hai pooling. Cột encode_s chỉ đo đọc và dựng batch từ ID có sẵn, không gồm PyVi và tokenization đã làm trước. [Frozen PhoBERT seed 42](runs/phobert_frozen_probe_seed42/cost.csv) ghi forward + pooling 442,62/753,24 giây, đỉnh cấp phát 588/625 MiB. So sánh cùng thiết bị nhưng khác độ dài, thời điểm và kiến trúc, không coi là benchmark tốc độ chuẩn hóa. G/H cần khoảng 3.589–3.594 MiB cấp phát dù chỉ dùng batch 2. Trên RTX 3050 Laptop 4 GiB, đóng băng khả thi hơn về bộ nhớ. Hai chiến lược đo trên quy mô khác nhau, không so trực tiếp tổng giờ huấn luyện.

![Chi phí hai pooling dùng chung forward](runs/videberta_frozen_probe_seed42/figures/cost.png)

## 6. Kiểm toán và quyết định nghiên cứu

- [Mã kiểm toán](videberta_frozen_audit.py) kiểm tra checksum, ma trận hữu hạn, số vector phân biệt, thống kê scaler theo train, tham số LR, hội tụ, thứ tự, nhãn, ngưỡng validation, tính lại 128.000 xác suất validation/test và đối chiếu chỉ số, CI. Đọc PhoBERT fine-tune về đúng FP32 trước khi so với kết quả cũ. [Trạng thái](runs/videberta_frozen_probe_seed42/run.json) complete, audit passed.
- [Kiểm tra liên kết dòng](videberta_frozen_alignment.py) mã hóa lại 16 hàng đầu của mỗi khối, 320 dòng mỗi điều kiện. ID trùng dữ liệu đã lưu. [So sánh từng vector](runs/videberta_frozen_probe_seed42/alignment.csv) cho sai lệch tuyệt đối lớn nhất bằng 0 trên 1.280 vector First và Mean. Đây là kiểm tra lấy mẫu, không phải tính lại toàn bộ encoder.
- [Runner PowerShell](Start-ViDeBERTa.ps1) ghi PID, progress và log. Lần khởi động đầu gặp lỗi tên hàm arrays trùng biến cục bộ trước forward. Giữ [bằng chứng](runs/videberta_frozen_probe_seed42/failed_start/) và đổi bí danh đọc ID thành load_ids. Không thay đổi phương pháp. Nếu bị ngắt, runner dùng lại khối có checksum và mô hình đã lưu. Không chạy lại khi đã chấm xong. Cảnh báo tokenizer liên quan Mistral đã được kiểm tra ở [bước tích hợp](VIDEBERTA_TECHNICAL_VALIDATION.md). Lượt này dùng đúng ID cũ.
- **Không tiếp tục fine-tuning chính thức.** G/H không vượt sanity. Việc thiếu hiệu quả xếp hạng của Frozen Probe là bằng chứng riêng, không phải nguyên nhân được xác nhận cho thất bại sanity.
- **Chỉ nên mở rộng Frozen Probe seed 43 và 44 nếu mục tiêu là kiểm tra tính lặp lại của kết quả gần ngẫu nhiên và hoàn thiện đối chứng kiến trúc.** Chi phí bộ nhớ phù hợp, nhưng chưa có bằng chứng ưu thế dự báo. Nếu mở rộng, giữ cả hai pooling, khóa giao thức và báo mọi seed, không dùng lại test để chỉnh tham số. Nếu ưu tiên mô hình đánh giá rủi ro có năng lực đã thấy trên bộ dữ liệu này, LR và HGB có bằng chứng mạnh hơn. Chưa chạy thêm seed nào.
