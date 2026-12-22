# Hồ sơ phục hồi thực nghiệm FJCAI 2027

## Bằng chứng đã có

- Bản thảo mô tả tám mô-đun, LR/HGB, các phiên bản thư viện, cấu hình mô hình, chín điều kiện, ba seed và quy tắc đánh giá. Tệp DOCX chứa sáu hình được đánh số trong bài và các hình thành phần để dàn trang. Khi kiểm tra gói DOCX không thấy tệp mã hay notebook nhúng.
- Kho GitHub được dẫn có CSV đã đối chiếu fingerprint và một commit công khai thuộc phiên bản XGBoost. Quy trình đánh giá LR/HGB, danh sách chỉ số phân hoạch, dòng RNG và xác suất gốc chưa tìm thấy ở kho đó.
- `paper_reference/` chép các chỉ số công bố từ Bảng IV–VIII. `first_build/` lưu bản chạy tái dựng đầu tiên. `verified_run/` lưu lượt chạy với giả thuyết tạo nhiễu gần số công bố hơn. Cả hai dùng cùng split indices. Chỉ số trong bảng tham chiếu được đọc sau khi fit và dùng để đối chiếu.
- Các khớp ở độ chính xác in chỉ là bằng chứng một triển khai tương thích. Để xác nhận bản gốc, đối chiếu mã/config, split indices và xác suất ở độ chính xác đầy đủ.

## Kiểm tra trên máy từng chạy nghiên cứu

| Dấu vết cần tìm | Vị trí ưu tiên | Cách sử dụng |
|---|---|---|
| Mã Python hoặc notebook | Timeline/Local History của VS Code. Trên Windows thử thư mục `%APPDATA%\Code\User\History`, thùng rác, thư mục backup của editor, thư mục dự án của đồng tác giả | Tìm theo `HistGradientBoostingClassifier`, `paired_auc`, `balanced_accuracy`, tên CSV và các cụm `no-noise`, `no-token` |
| Git chưa push | Bản sao repo cũ trên máy từng thực nghiệm. Kiểm tra nhánh local, stash và reflog | Ghi lại commit hoặc stash chứa mã LR/HGB trước khi phục hồi sang thư mục riêng |
| Cấu hình và lệnh chạy | Thư mục đầu ra gần hình, lịch sử lệnh PowerShell, cell chạy trong notebook | Ưu tiên xác định thứ tự cột, vòng đời RNG, phương pháp tạo ứng viên ngưỡng và phiên bản Python/NumPy |
| Chỉ số phân hoạch | Tệp split indices, .npy/.npz, hoặc CSV manifest của từng seed | Ghép theo chỉ số dòng CSV từ 0, giữ nguyên thứ tự của từng partition |
| Xác suất lưu từ lần chạy gốc | Các bảng validation/test, ROC và PR, log thực nghiệm | Đối chiếu theo seed, tác vụ, mô hình và từng dòng test; đây là bằng chứng tốt hơn AUC đã làm tròn |
| Tham số/ngưỡng gốc | Config JSON, log ngưỡng và confusion matrix | Đối chiếu ngưỡng dựa trên validation trước khi dùng chỉ số test công bố để kiểm tra |

Nếu tìm được phân hoạch, chuẩn hóa **bản sao** thành CSV `seed,partition,row_index`. Mỗi seed có đủ train, validation và test. Chỉ số dòng là vị trí từ 0 trong đúng CSV đã fingerprint. Chạy:

```powershell
.\.venv\Scripts\python.exe desktop.py --split-indices path\to\original_split_indices.csv
```

Nếu chỉ còn xác suất, ghép xác suất theo đúng chỉ số dòng trước khi so sánh từng giá trị. `audit.py` kiểm tra xác suất và bảng metrics hiện tại nhất quán, rồi tạo `threshold_diagnostics.csv` để kiểm tra liệu chênh lệch confusion count có thể đi cùng một ngưỡng cắt phù hợp trên cùng xác suất. Các chỉ số diagnostic không thay đổi ngưỡng dùng để đánh giá.

## Hai giả thuyết được kiểm tra trong lần phục hồi này

1. Ngưỡng validation. So sánh ngưỡng ROC đầy đủ và rút gọn, với sai số hòa 1e-12 hoặc sai số mặc định của NumPy. Sai số mặc định giải thích ba ngưỡng raw khác nhau ở bản chạy đầu. Quy tắc được áp dụng đồng nhất cho mọi điều kiện, tác vụ và seed; ngưỡng vẫn chỉ được chọn từ validation.
2. Seed cho nhiễu. Thử năm cách triển khai tương thích với phép nhiễu Gaussian trong bài. Các thử nghiệm giữ nguyên CSV, thứ tự dòng, các seed của phân hoạch, token, mô hình và công thức nhiễu. `noise_hypotheses.csv` lưu mọi kết quả địa lý của thử nghiệm. Cấu hình được chọn có sai số tuyệt đối trung bình nhỏ nhất đối với sáu giá trị ΔAUC địa lý công bố trong số các cấu hình đã thử. Đây là so khớp hậu nghiệm với bảng trong bài, không phải một phép xác nhận độc lập về RNG gốc.

| Tên trong bảng đối chiếu | Cách tạo RNG |
|---|---|
| `one_stream` | Một `default_rng(seed)` dùng lần lượt cho bốn cột |
| `spawn_by_field` | Một child của `SeedSequence(seed).spawn(4)` theo vị trí cột |
| `seed_and_field` | `default_rng([seed, vị trí cột])` |
| `seed_plus_field` | `default_rng(seed + vị trí cột)` |
| `legacy_one_stream` | Một `RandomState(seed)` dùng lần lượt cho bốn cột |

Sai số tuyệt đối trung bình của sáu ΔAUC địa lý giảm từ khoảng 0,001166 xuống 0,000358. Sai số HGB full AUC giảm, còn LR full AUC lệch hơn so với bản đầu. Các số full, churn và CI cần được đọc từ bảng đối chiếu kèm theo, theo đúng lượt chạy.
