# PhoBERT pilot · Kiểm tra kỹ thuật seed 42

Ngày 17/12/2026. **Prepare-only đạt. Smoke bị chặn tại bước tải tokenizer, chưa hoàn thành.** Không có lần fine-tune nào bắt đầu. Thử nghiệm mở rộng theo mục VI của bản thảo FJCAI 2027 chỉ xét suy luận địa lý. [Kết quả LR/HGB](runs/final_reconstruction/FINAL_RECONSTRUCTION.md) được giữ nguyên. Không chạy toàn bộ dữ liệu hoặc seed khác.

## Môi trường và khả năng tương thích

- Windows 11, Python 3.12.0 trong `.venv-phobert` riêng. Môi trường LR/HGB không có torch và không bị cài thêm gói. Cài từ [requirements.txt](requirements.txt) và [requirements-phobert.txt](requirements-phobert.txt). [Danh sách phiên bản](runs/phobert_smoke_42/environment.txt).
- NVIDIA GeForce RTX 3050 Laptop GPU, VRAM 4.096 MiB, driver 566.07. NVIDIA-SMI báo mức hỗ trợ CUDA 12.7. Không thấy nvcc trong PATH. PyTorch 2.8.0+cu126 dùng CUDA runtime 12.6, nhận GPU compute capability 8.6, khoảng 3.303 MiB trống tại phép thử. Kiểm tra riêng với lớp tuyến tính nhỏ, FP16 autocast, GradScaler, backward và AdamW đã cập nhật trọng số. Chưa đo được VRAM đỉnh hay xác nhận đủ bộ nhớ khi fine-tune PhoBERT.
- Transformers 4.57.3, Underthesea 9.3.0, huggingface-hub 0.36.2, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0. pip check không phát hiện lỗi. 9/9 kiểm thử dự án đạt. Các chữ ký load_data, load_partitions, release_features, choose_threshold, measure và paired_auc_interval tương thích. Underthesea tách câu thử thành “Thành_phố Hồ_Chí_Minh”. Đây là lựa chọn của [pilot](PHOBERT_PILOT.md), khác RDRSegmenter trong [hướng dẫn VinAI](https://github.com/VinAIResearch/PhoBERT).
- [phobert_pilot.py](phobert_pilot.py) được bổ sung ghi độ dài chuỗi trước padding, số batch, số cập nhật optimizer thành công, VRAM đỉnh và trạng thái lỗi tải tokenizer. Không thay đổi siêu tham số. Đã thêm môi trường riêng vào .gitignore.

## Prepare-only và kiểm tra đầu vào

[run.json chuẩn bị](runs/phobert_prepare_42/run.json) có status prepared. [Chỉ số dòng](runs/phobert_prepare_42/split_indices.csv) khớp từng byte với [lượt smoke](runs/phobert_smoke_42/split_indices.csv). SHA-256 dữ liệu là `a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40`. SHA-256 của tệp phân hoạch đối chứng là `65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab`.

| Tập | Dòng lấy từ seed 42 | Nhãn TP.HCM | Nhãn khác |
|---|---:|---:|---:|
| Train | 128 | 64 | 64 |
| Validation | 64 | 32 | 32 |
| Test | 64 | 32 | 32 |

Đã đối chiếu 256 chỉ số khác nhau với đúng tập cha của [phân hoạch LR/HGB](runs/final_reconstruction/split_indices.csv). Hai điều kiện dùng chung mẫu và thứ tự 26 trường sau tạo đặc trưng. Loại cả origin_province, exit và khóa định danh. Full giữ σ = 0,01 và seed-and-field. Không có dấu hiệu rò nhãn trực tiếp qua tên cột.

## Smoke và điểm dừng

[Lượt smoke](runs/phobert_smoke_42/run.json) có status failed, failed_stage loading_tokenizer, error_type GatedRepoError. API công khai trả về revision `ce23bbd954438fd5299906435183a8f9c93d009a` của [vinai/phobert-base](https://huggingface.co/vinai/phobert-base). Tải config.json trực tiếp và qua Transformers đều trả HTTP 401. Hugging Face yêu cầu tài khoản có quyền truy cập. Thư viện chưa nhận thông tin đăng nhập. Không thay checkpoint hoặc dùng trọng số ngẫu nhiên để báo kết quả.

Cấu hình dự kiến cho từng điều kiện là một epoch riêng, AdamW với learning rate 2e-5, weight decay 0,01, batch 2, tích lũy 8, tương ứng 64 batch và tối đa 8 lần cập nhật. CUDA bật checkpointing gradient và FP16. Các thông số này chưa phải số liệu huấn luyện thực tế.

| Nội dung | Kết quả hiện tại |
|---|---|
| Raw và Full | 0/2 mô hình được huấn luyện. Chưa có training_history.csv |
| Xác suất | Chưa có validation_probabilities.csv.gz và test_probabilities.csv.gz. Mỗi tệp cần 128 dòng sau khi hoàn thành |
| Ngưỡng và metrics | Chưa có ngưỡng validation, metrics.csv hay paired_auc_intervals.csv. Dự kiến 2 dòng chỉ số test và 1 khoảng ΔAUC ghép cặp 200 mẫu |
| Độ dài | Chưa có serialization_diagnostics.csv. Chưa đo được độ dài thực tế hay tỷ lệ cắt |

**Ngân sách lý thuyết.** encode_rows dành 27 vị trí cho CLS, 25 SEP giữa trường và SEP cuối. Còn 229 subword, 21 trường đầu tối đa 9 và 5 trường cuối tối đa 8. full_name và address đều có giới hạn 9. Full bỏ qua tách từ cho chuỗi hex 32 ký tự nhưng BPE vẫn có thể chia nhỏ và cắt. Cần đo số dòng bị cắt và số giá trị phân biệt bị nhập chung sau cắt trước khi chốt giao thức. Không suy luận hiệu quả bảo vệ hoặc so sánh chất lượng với LR/HGB từ mẫu kỹ thuật này.

## Tiếp tục sau khi có quyền

Đăng nhập bằng tài khoản được cấp quyền trên trang mô hình. Không lưu token trong mã, báo cáo hay Git. Từ thư mục dự án, dùng thư mục đầu ra mới để giữ bằng chứng lỗi.

```powershell
.\.venv-phobert\Scripts\hf.exe auth login
$env:HF_HUB_CACHE = "$PWD\.venv-phobert\hf\hub"
.\.venv-phobert\Scripts\python.exe -B phobert_pilot.py --smoke --seed 42 --device cuda --revision ce23bbd954438fd5299906435183a8f9c93d009a --output runs/phobert_smoke_42_retry1
```

Chỉ xác nhận thành công khi status complete, loss hữu hạn, có cập nhật trọng số, hai tập dự đoán đúng dòng và nhãn, xác suất thuộc [0,1], tính lại được ngưỡng validation, chỉ số test, CI và giới hạn 256 token. Dừng sau smoke.
