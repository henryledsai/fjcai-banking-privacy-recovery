# PhoBERT — thử nghiệm mở rộng suy luận thuộc tính

Giải nén ba tệp vào thư mục gốc dự án có protocol.py, evaluation.py và main.py. Dự án trên Windows có các cập nhật mới hơn bản dùng để soạn tệp này. Codex cần kiểm tra chữ ký các hàm import trước khi chạy.

## Giao thức thử nghiệm đầu tiên

- Dữ liệu tổng hợp ghim bằng SHA-256. Tác vụ địa lý nhị phân, seed 42, sử dụng chính phân hoạch lưu trong runs/final_reconstruction.
- Điều kiện Raw và Full dùng lại release_features từ dự án. Giữ nguyên sigma 0,01 và giả thuyết RNG hiện tại. Cả hai nhãn và khóa định danh bị loại khỏi đầu vào.
- Checkpoint vinai/phobert-base, đầu phân loại hai lớp, tải cùng commit cho cả hai điều kiện. Fine-tune riêng, AdamW, learning rate 2e-5, weight decay 0,01. Pilot một epoch, quy mô đầy đủ hai epoch, batch 2, tích lũy 8. Đây là cấu hình đề xuất trước thử nghiệm, có thể điều chỉnh theo tài nguyên và validation với ngân sách tương ứng cho hai điều kiện.
- Tuần tự hóa theo thứ tự cột cố định, phân cách bằng SEP. Biến số thực dùng 8 chữ số có nghĩa, chuỗi tiếng Việt được tách từ bằng Underthesea và token hex giữ nguyên ở bước tách từ. Chia giới hạn 256 subword cho tất cả các trường để mỗi trường đều xuất hiện. Giới hạn có thể cắt bớt giá trị dài, gồm token hex; bảng serialization_diagnostics.csv định lượng việc cắt theo từng trường và phân hoạch. Đây là một giả định mới của thiết kế, cần xem xét trước khi khóa giao thức chính thức; cắt token có thể làm mất thông tin và ảnh hưởng kết quả.
- Chọn ngưỡng trên validation bằng hàm hiện tại; áp ngưỡng cho test. Chỉ số và paired bootstrap dùng hàm hiện tại. So sánh chính thức với LR/HGB sau khi chạy đủ các tập cùng dòng. Pilot nhỏ chỉ kiểm tra kỹ thuật.

## Chạy qua Codex trong VS Code

Dùng môi trường .venv riêng cho Transformer nếu cần. Giữ requirements.txt và các tệp của thực nghiệm LR/HGB. Kiểm tra GPU bằng nvidia-smi, lựa chọn bản PyTorch >=2.6 tương thích Python 3.12 và driver theo https://pytorch.org/get-started/locally/ rồi cài PyTorch trước. Cài cả requirements.txt và requirements-phobert.txt trong môi trường mới, chạy pip check. Tách từ bằng Underthesea là lựa chọn triển khai cho pilot; tài liệu PhoBERT đề xuất RDRSegmenter, vì vậy ghi rõ khác biệt trong báo cáo.

Từ thư mục gốc, dùng Python của môi trường này:

    python phobert_pilot.py --smoke --prepare-only --output runs/phobert_prepare_42
    python phobert_pilot.py --smoke --output runs/phobert_smoke_42

Nếu checkpoint tải được, pilot huấn luyện hai mô hình trên 128 dòng train, tính validation/test trên 64 dòng mỗi tập được lấy từ split tương ứng. Kiểm tra 2 dòng metrics, 128 dòng dự đoán validation/test trong mỗi CSV gzip, status=complete, bảng cắt subword và cấu hình. Khi có lỗi OOM, có thể hạ batch xuống 1 và tăng accumulate lên 16; ghi lại phép chạy mới.

Sau khi pilot đạt và chốt cách tuần tự hóa, lệnh chạy đủ seed 42 với cấu hình cố định:

    python phobert_pilot.py --output runs/phobert_seed42

Sau đó chạy seed 43 và 44 riêng với --seed 43 hoặc --seed 44. Giữ cùng checkpoint revision đã ghi trong run.json bằng --revision. Lần chạy đầu cần mạng tải checkpoint và tokenizer. Hạn chế xuất bản dữ liệu thô hoặc checkpoint đã fine-tune.

## Prompt để dán vào Codex

Đọc PHOBERT_PILOT.md, phobert_pilot.py, AGENTS.md và báo cáo thực nghiệm cuối. Kiểm tra các hàm được import từ mã hiện tại, môi trường Python 3.12, GPU/CUDA/VRAM và thư viện. Chuẩn bị môi trường Transformer độc lập, xác định phiên bản PyTorch tương thích. Chạy prepare-only rồi smoke test trên seed 42 cho Raw và Full. Xác minh phân hoạch, nhãn bị loại, số dòng xác suất, ngưỡng validation, metrics và CI. Kiểm tra serialization_diagnostics.csv, đặc biệt tỉ lệ cắt token theo cột ở Raw/Full; nếu có nguy cơ làm mất đáng kể nhận dạng giá trị hãy báo cáo trước khi chốt giao thức full. Đánh dấu smoke là kiểm tra kỹ thuật, chưa dùng số liệu đó để kết luận về privacy. Lưu các lượt chạy riêng, báo môi trường và sai sót cần sửa, không tìm lịch sử ngoài workspace. Dừng sau smoke và gửi báo cáo có đường dẫn run.json, metrics.csv, serialization_diagnostics.csv và training_history.csv.

Nguồn kỹ thuật: https://huggingface.co/vinai/phobert-base ; https://github.com/VinAIResearch/PhoBERT ; https://huggingface.co/docs/transformers/tasks/sequence_classification ; https://github.com/undertheseanlp/underthesea .
