# ViDeBERTa Base · Kiểm chứng tích hợp kỹ thuật seed 42

**Thăm dò hậu nghiệm ngày 19/12/2026. Chưa đồng ý chuyển sang thực nghiệm chính thức.** Smoke test đạt yêu cầu chạy và kiểm toán số liệu. Raw chưa đạt kiểm tra học thuộc 16 mẫu trong ngân sách cố định 120 bước. Do đó dừng trước medium pilot. Phần dưới phân biệt kiểm tra kỹ thuật với chất lượng học. Không dùng số pilot để đánh giá hiệu quả bảo vệ.

## 1. Nguồn mô hình và quyền sử dụng

- [Bài của Tran và cộng sự tại Findings of EACL 2023](https://aclanthology.org/2023.findings-eacl.79/) và [phần tiền huấn luyện trong PDF](https://aclanthology.org/2023.findings-eacl.79.pdf) mô tả mô hình tiếng Việt theo DeBERTaV3, phân đoạn bằng PyVi và từ vựng subword 128K. [Kho HySonLab](https://github.com/HySonLab/ViDeBERTa) nêu PyVi và SentencePiece trong quy trình tiền xử lý. Đây là cơ sở lựa chọn kiến trúc cho hướng mở rộng mục VI FJCAI 2027.
- Nguồn trọng số duy nhất là [Fsoft-AIC/videberta-base, revision a27c8175098cc2b2b55585763fe26c60b117804c](https://huggingface.co/Fsoft-AIC/videberta-base/tree/a27c8175098cc2b2b55585763fe26c60b117804c). SHA-256 của pytorch_model.bin khớp metadata LFS, xem [model.json](runs/videberta_prepare_42/model.json). Nạp cục bộ với trust_remote_code=False và weights_only. Không tải mô hình thay thế.
- [Model card](https://huggingface.co/Fsoft-AIC/videberta-base) có đoạn mô tả xsmall và tokenizer_config còn tên nguồn xsmall. Căn cứ xác định bản Base là [config thực](https://huggingface.co/Fsoft-AIC/videberta-base/blob/a27c8175098cc2b2b55585763fe26c60b117804c/config.json) cùng ma trận và từng tham số đã nạp. Không coi đoạn xsmall là đặc tả bản chạy.
- [LICENSE của kho mã](https://github.com/HySonLab/ViDeBERTa/blob/main/LICENSE) là MIT, yêu cầu giữ thông báo bản quyền và giấy phép khi sao chép phần mềm hoặc phần đáng kể. Kho trọng số ở revision đã kiểm tra không có tệp LICENSE riêng hay trường license trên model card. Chưa xác nhận điều kiện phân phối lại trọng số hoặc sử dụng thương mại. Nên làm rõ với chủ sở hữu trước khi công bố lại checkpoint. Không mặc định giấy phép mã áp dụng cho trọng số.

## 2. Môi trường và số tham số

Windows 11, Python 3.12.0, RTX 3050 Laptop 4 GiB, CUDA runtime 12.6, PyTorch 2.8.0+cu126, Transformers 4.57.3. CUDA khả dụng và hỗ trợ BF16 phần cứng. Trước chạy còn 3.611 MiB VRAM và 75,1 GiB dung lượng ổ D. [Danh sách phiên bản](runs/videberta_prepare_42/environment.txt) và [log cài](runs/videberta_prepare_42/install.log).

Tạo .venv-videberta riêng cho pyvi 0.1.1, sklearn-crfsuite 0.5.0, python-crfsuite 0.9.12 và tabulate 0.10.0. Môi trường này tham chiếu site-packages của .venv-phobert qua tệp .pth, do đó còn phụ thuộc môi trường nền. Không cài hay đổi phiên bản trong môi trường cũ. pip check đạt. Tokenizer nhanh đọc trực tiếp tokenizer.json, không cần cài SentencePiece Python riêng.

Transformers dùng DebertaV2ForSequenceClassification cho cấu hình model_type deberta-v2 của checkpoint này. Encoder 12 lớp, 12 đầu attention, hidden 768, FFN 3.072, attention tương đối p2c/c2p, 256 bucket, max_position_embeddings 512. Giới hạn pilot 256.

| Khối | Tham số thực nạp vào mô hình |
|---|---:|
| Encoder, gồm biểu diễn vị trí tương đối | 85.449.216 |
| Ma trận từ 128.000 × 768 | 98.304.000 |
| Toàn khối embedding đầu vào kể cả LayerNorm | 98.305.536 |
| Backbone gồm encoder và embedding | 183.754.752 |
| Pooler mới | 590.592 |
| Classifier mới | 1.538 |
| Tổng cho phân loại nhị phân | 184.346.882 |

Con số khoảng 86 triệu ở tài liệu cần phân biệt với tổng bao gồm embedding. Mỗi tham số backbone được đối chiếu đúng tensor cùng tên trong tệp sau chuyển FP32. Chỉ bốn tensor của pooler và classifier khởi tạo mới. Một số khóa tiền huấn luyện như mask_predictions và word_embeddings._weight không được dùng trong lớp phân loại. Không có sai kích thước hoặc thiếu tham số backbone. Kiểm tra hash trạng thái khởi tạo giống nhau khi tạo mô hình độc lập.

## 3. Dữ liệu và tokenizer

[Giao thức pilot](VIDEBERTA_PILOT_PROTOCOL.md), [adapter](videberta_data.py), [metadata và fingerprint](runs/videberta_prepare_42/run.json) và [phân hoạch](runs/videberta_prepare_42/split_indices.csv). Dùng matched_data và release_features của bản tái dựng trên 80.000 dòng dữ liệu tổng hợp, 26 trường đầu vào sau xử lý. Nhãn 1 khi origin_province là TP.HCM, 0 cho tỉnh khác. Loại origin_province, exit và khóa định danh. Full giữ token nhất quán theo trường và nhiễu nhân σ=0,01 theo seed và vị trí cột. Train/validation/test cha 48.000/16.000/16.000, không fit trên toàn bộ. Khảo sát độ dài chỉ dùng các trường đầu vào.

V2 giữ nguyên thứ tự giá trị, không đưa tên cột vào chuỗi. Thay Underthesea và PhobertTokenizer bằng PyVi với DebertaV2TokenizerFast dùng từ vựng Unigram 128.000, tiền xử lý Metaspace. PAD=0, CLS/BOS=1, SEP/EOS=2, UNK=3, MASK=4. Bắt đầu bằng CLS và thêm SEP sau từng trường. Kiểm tra 26 SEP, không marker lẫn vào nội dung, attention mask đúng các vị trí không padding, padding phải theo batch. Không tách từ cho số hay chuỗi hex 32 ký tự. Số nguyên chuyển thành chuỗi, float dùng repr, giá trị thiếu dùng missing. Không cắt.

| Điều kiện | Min | Trung bình | P95 | P99 | Max | Vượt 256 | Chuỗi phân biệt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw | 78 | 90,26 | 95 | 96 | 100 | 0 | 80.000 |
| Full | 120 | 137,79 | 146 | 150 | 158 | 0 | 80.000 |

[Thống kê 52 cặp trường–điều kiện](runs/videberta_prepare_42/fields.csv) và [độ dài](runs/videberta_prepare_42/lengths.csv) ghi nhận 0 UNK và không giảm số giá trị phân biệt ở bất cứ trường nào. Tên giữ 5.100 giá trị và địa chỉ giữ 16. Số subword trung bình tên từ 2,20 lên 19,70, địa chỉ từ 7,88 lên 20,30 sau thay bằng hex. credit_sco từ 1,00 lên 5,47 và balance từ 2,95 lên 5,90 khi có nhiễu. Không suy rộng kết quả sang dữ liệu ngoài tập này. PhoBERT V2 trước đây trung bình 99,70/165,47 token, tối đa 115/181 theo [chẩn đoán](runs/phobert_diagnostics_seed42/PHOBERT_LEARNING_DIAGNOSTICS.md). Tokenizer khác nhau nên độ dài không trực tiếp đo lượng thông tin.

Transformers cảnh báo regex liên quan Mistral. Đã kiểm tra cấu trúc Metaspace và so từng giá trị đã serialization với Tokenizer.from_file trên tokenizer.json gốc. ID trùng nhau ở toàn bộ giá trị được mã hóa. Không kích hoạt sửa regex hay thay tokenizer. Cảnh báo trong [stderr](runs/videberta_prepare_42/prepare.err) được PowerShell hiển thị dạng NativeCommandError, mã thoát prepare bằng 0.

## 4. Smoke test, đánh giá và chẩn đoán

[Phân hoạch smoke](runs/videberta_smoke_42/split_indices.csv) khớp từng dòng với phobert_smoke_42_v2 và phobert_stability/smoke. Một epoch 128/64/64, khởi tạo độc lập. AdamW 2e−5, weight decay 0,01, foreach=False để giảm bộ nhớ tạm, checkpoint gradient không reentrant, CUDA BF16 autocast, FP32 eval. Microbatch 2, chia loss và tích lũy 8, clip chuẩn L2 ở 1, không scheduler hay scaler. Không OOM, không cần giảm batch. Không ghi nhận NaN/Inf. Kiểm tra optimizer bằng hook và kiểm tra thay đổi thực trên query_proj lớp đầu cùng classifier.

Lần đầu dừng trước backward do kiểm tra chéo cross entropy trả về 0,70703125 trong khi mô hình tính 0,70744145. Mã Transformers tính loss trên logits chuyển FP32. Chuyển logits của phép đối chiếu sang FP32, không đổi loss dùng backward. [Dấu vết lỗi](runs/videberta_prepare_42/failed_loss_check/error.txt) và [mã smoke đã chạy](runs/videberta_prepare_42/pilot_smoke_source.py).

| Điều kiện | Bước | Loss train | Loss val | Norm TB / max | Clip | Train (s) | MiB cấp phát / dự trữ |
|---|---:|---:|---:|---|---:|---:|---:|
| Raw | 8/8 | 0,692736 | 0,692055 | 28,53 / 132,95 | 100% | 11,20 | 3.590 / 3.766 |
| Full | 8/8 | 0,694771 | 0,700104 | 15,07 / 47,69 | 100% | 12,80 | 3.599 / 4.146 |

Theo [lịch sử](runs/videberta_smoke_42/training_history.csv), [Raw](runs/videberta_smoke_42/raw_steps.csv) và [Full](runs/videberta_smoke_42/full_steps.csv), tại bước 1 chuẩn thay đổi query lần lượt 0,015307 và 0,015327, classifier khoảng 0,000784 cả hai. Dự trữ PyTorch ở Full vượt 4.096 MiB danh định, không coi đây là số VRAM vật lý đã dùng. Cần giám sát thêm cấp phát của hệ điều hành. [PhoBERT smoke BF16](runs/phobert_stability/smoke/training_history.csv) ghi khoảng 2.596 MiB cấp phát, train 4,66/4,71 giây, khác mô hình và cách đo. Mức clip 100% cần theo dõi nhưng chưa chứng minh nguyên nhân.

Khóa [ngưỡng](runs/videberta_smoke_42/locked.json) bằng BA validation trước test. Chọn ngưỡng gần 0,5 rồi nhỏ hơn khi đồng hạng theo evaluation.choose_threshold. Dương nếu xác suất lớp 1 ≥ ngưỡng. AUC validation Raw 0,530273 và Full 0,454102, BA validation 0,562500 và 0,515625.

| Test | Ngưỡng | Accuracy | Precision | Recall | F1 | BA | ROC-AUC | AP | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw | 0,50318611 | 0,390625 | 0,410256 | 0,500000 | 0,450704 | 0,390625 | 0,416992 | 0,516396 | 0,505797 |
| Full | 0,50802195 | 0,515625 | 0,512821 | 0,625000 | 0,563380 | 0,515625 | 0,421875 | 0,482607 | 0,472600 |

[Metrics](runs/videberta_smoke_42/metrics.csv) theo thứ tự TN, FP, FN, TP là Raw (9, 23, 16, 16), Full (13, 19, 12, 20). [ΔAUC Full − Raw](runs/videberta_smoke_42/paired.json) +0,004883 với CI 95% [−0,195630, +0,175977] từ 200 lần bootstrap ghép cặp phân tầng lớp. Tập test nhỏ, khoảng rất rộng và test đã được quan sát trong dự án. Không suy ra hiệu ứng bảo vệ hoặc so hạng mô hình chính thức.

### Biến thiên trước và sau trên cùng mẫu

| Validation | Mean p | SD p | Min–max | SD(z₁−z₀) | Phân tán CLS | Brier | Log loss |
|---|---:|---:|---|---:|---:|---:|---:|
| Raw đầu | 0,54552 | 0,00637 | 0,53077–0,55861 | 0,02569 | 0,11073 | 0,25273 | 0,69865 |
| Raw cuối | 0,50536 | 0,01020 | 0,48199–0,53563 | 0,04084 | 0,07788 | 0,24946 | 0,69205 |
| Full đầu | 0,55025 | 0,01383 | 0,48166–0,56904 | 0,05568 | 0,16902 | 0,25488 | 0,70296 |
| Full cuối | 0,50452 | 0,03316 | 0,40065–0,54439 | 0,13322 | 0,25847 | 0,25345 | 0,70010 |

[Raw](runs/videberta_smoke_42/raw_trace.csv) và [Full](runs/videberta_smoke_42/full_trace.csv) đều có 64 xác suất phân biệt ở mỗi mốc. CLS đo RMS khoảng cách tới tâm chia chuẩn trung bình của vector vị trí 0 lớp cuối. Mốc khởi tạo gồm backbone pretrained và pooler/head mới. [Test Raw](runs/videberta_smoke_42/raw_test.json) và [test Full](runs/videberta_smoke_42/full_test.json) có 64 giá trị phân biệt, SD 0,00991/0,03621, Brier 0,251568/0,254205 và log loss 0,696282/0,701610. Chưa thấy đầu ra gần hằng như PhoBERT sau tám bước. Không chẩn đoán collapse từ AUC thấp và chưa ngoại suy sang huấn luyện dài.

## 5. Sanity không đạt ở cả hai điều kiện

Sử dụng lại đúng [16 chỉ số train](runs/videberta_sanity_42/split_indices.csv) từ sanity PhoBERT seed 42, tám dòng mỗi lớp. Không dùng validation hay test để chấm sanity. Mỗi điều kiện có 16 đầu vào khác nhau. Khởi tạo lại mô hình từ pretrained, không dùng trọng số smoke. Đánh giá FP32 ở chế độ eval trên chính 16 dòng mỗi 10 bước, tối đa 120. Tiêu chí đồng thời là accuracy ≥ 90% ở ngưỡng 0,5 và loss giảm ≥ 30% so với ban đầu.

Lần đầu Raw dừng do assertion kiểm tra tiêu chí đặt trước khi lưu trace. [Mã gốc lượt này](runs/videberta_prepare_42/pilot_smoke_source.py) và [log](runs/videberta_prepare_42/sanity_112951.out) được lưu để đối chiếu. Đã thay [thứ tự ghi kết quả](videberta_pilot.py) để giữ cả trường hợp thất bại và kiểm tra cả hai điều kiện. Lặp lại Raw độc lập từ đầu với cùng thông số. Cả 12 giá trị loss minibatch đã ghi ở các mốc 10–120 trùng lần đầu. Không cộng hai lần thành 240 bước huấn luyện liên tiếp. Các số dưới đây là [lượt chẩn đoán đầy đủ](runs/videberta_sanity_42/diagnostic_replay/training_history.csv).

| Điều kiện | Bước | Loss eval đầu → cuối | Loss thấp nhất | Accuracy cao nhất → cuối | Norm TB / max | Clip | Giây train |
|---|---:|---|---|---|---|---:|---:|
| Raw | 120 | 0,697367 → 0,693593 | 0,573783 ở bước 110 | 81,25% → 50% | 9,54 / 88,02 | 97,50% | 146,46 |
| Full | 120 | 0,700208 → 0,692832 | 0,671918 ở bước 40 | 81,25% → 50% | 18,55 / 142,54 | 98,33% | 149,43 |

![Đường học và độ phân tán trong kiểm tra 16 mẫu](runs/videberta_sanity_42/diagnostic_replay/sanity.png)

Các đường chấm ở hai ô trên biểu thị tiêu chí tương ứng. [Raw](runs/videberta_sanity_42/diagnostic_replay/raw_trace.csv) đạt 13/16 tại bước 110, [Full](runs/videberta_sanity_42/diagnostic_replay/full_trace.csv) đạt 13/16 tại bước 50. Không mốc nào đạt 15/16, mức tối thiểu với 16 mẫu. Ngay cả loss tốt nhất của mỗi lượt vẫn chưa giảm đủ 30%.

**Quan sát kỹ thuật.** Đầu vào phân biệt, nhãn cân bằng, phân hoạch đúng, có gradient và trọng số thực sự thay đổi ở query lớp đầu và classifier. Tại bước 1, norm gradient query Raw/Full là 1,685/1,650 và classifier 1,092/0,850. Không thấy lỗi đóng băng hoàn toàn, bỏ bước, OOM hay NaN/Inf. Tuy nhiên, biến thiên giảm mạnh vào cuối lượt. SD xác suất Raw từ 0,006531 xuống 0,000512, Full từ 0,006910 xuống 0,001203. SD hiệu logits từ 0,02630/0,02799 xuống 0,00205/0,00482. Phân tán CLS từ 0,13680/0,11484 xuống 0,00812/0,00574.

**Giả thuyết.** Raw có dấu hiệu co cụm rồi phục hồi, sau đó co cụm lại. Từ bước 110 sang 120, SD xác suất đi từ 0,11626 xuống 0,000512 và norm trước clip tại bước 111 đạt 54,83. Đây là dấu hiệu bất ổn trong quá trình học trên tập nhỏ, chưa chứng minh clipping, BF16, dropout hay tối ưu hóa là nguyên nhân. Phép thử này không ước lượng tỷ lệ collapse trên dữ liệu đầy đủ. Khác với [PhoBERT seed 42](PHOBERT_OFFICIAL_SEED42_REPORT.md) đạt 100% sau 30 bước trên cùng 16 dòng, ViDeBERTa chưa qua điều kiện cơ bản để mở rộng.

## 6. Kiểm toán và quyết định dừng

- 17/17 kiểm thử cũ và [8/8 kiểm thử tích hợp mới](test_videberta.py) đạt. Bao gồm loại trường cấm, ánh xạ nhãn, phân hoạch trùng khớp, tokenizer và serialization, mask có đối chứng sai, khởi tạo và dự đoán lặp lại, shape, xác suất, cập nhật trọng số và va chạm giá trị. Xem [log kiểm thử](runs/videberta_prepare_42/tests.log). Không đánh đồng kiểm thử phần mềm với tiêu chí học thuộc.
- [Kiểm toán smoke](runs/videberta_smoke_42/run.json) đạt. Đối chiếu xác suất lưu, ngưỡng, nhãn và chỉ số, bao gồm CI ghép cặp. [Kiểm toán sanity](runs/videberta_sanity_42/diagnostic_replay/run.json) xác minh được số liệu, trạng thái blocked, failed_sanity. [Mã kiểm toán](videberta_audit.py) phân biệt lỗi điều kiện học với tính toàn vẹn dữ liệu.
- **[Medium pilot chưa chạy](runs/videberta_medium_pilot_42/run.json).** Đã xác minh trước chỉ số 2.048/512/512 trùng PhoBERT medium. Thư mục chỉ chứa trạng thái không khởi chạy, 0 cập nhật. Không có số liệu medium, không chạy toàn bộ hay seed khác.

## 7. Chi phí dự kiến và bước tiếp theo

Nếu sau này dùng hai epoch như PhoBERT, 48.000 mẫu train và batch hiệu dụng 16, mỗi điều kiện có 6.000 bước. Ba seed và hai điều kiện cần 36.000 bước. Ngoại suy 11,20/8 và 12,80/8 giây mỗi bước từ smoke cho khoảng **15 giờ riêng train**. Chưa tính mã hóa, validation, test, lưu checkpoint hay gián đoạn. Đây là ước lượng rất thô từ tám bước, không phải dự báo đã kiểm chứng. Peak khoảng 3,6 nghìn MiB cấp phát sát giới hạn GPU. Không nhân VRAM theo số seed nếu chạy tuần tự.

Trước thực nghiệm chính thức, đề xuất mở một đợt chẩn đoán có phê duyệt chỉ dùng train. So từng yếu tố riêng trên cùng 16 dòng, ưu tiên kiểm tra độ chính xác số của forward/backward, gradient theo lớp và tỷ lệ thay đổi trọng số, kiểm tra tái lập ở các mốc co cụm. Giữ tiêu chí đã khóa, không dùng test để điều chỉnh. Chỉ sau khi cả hai điều kiện đạt, kiểm chứng medium với cùng chỉ số và chẩn đoán validation. Nếu đủ điều kiện mới đăng ký giao thức chính thức gồm phân hoạch, số epoch cố định, checkpoint từng epoch, giới hạn VRAM, ngưỡng validation và phép so sánh ghép cặp như nghiên cứu trước. Chưa thực hiện các bước đề xuất.
