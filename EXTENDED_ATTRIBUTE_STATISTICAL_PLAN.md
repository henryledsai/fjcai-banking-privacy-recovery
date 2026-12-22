# Kế hoạch thống kê sau B3.2

**Đề xuất chờ duyệt.** B3.2 chỉ dùng validation. Không tính CI cho pilot hoặc test. Giữ nguyên 90 khoảng lịch sử. Mọi mốc và định nghĩa phải khóa trước khi tiếp cận tập đánh giá chính thức trong tương lai.

## Đại lượng và đơn vị so sánh

Một cặp có cùng target, seed, phương pháp và chỉ số bản ghi. So sánh Full − Raw. Với mã hôn nhân và nghề, dùng Macro F1 chính, chênh lệch ROC-AUC OvR macro bổ sung. Với số dư, dùng ROC-AUC chính. Luôn ghi điểm tuyệt đối, số lớp, đối chứng và tỷ lệ lớp. Không xếp hạng mức nhạy cảm bằng cách so trực tiếp ROC-AUC nhị phân với Macro F1 hay OvR. Không trộn hiệu có − không monthly_ir với hiệu Full − Raw.

## Thuật toán ghép cặp

[Mã thống kê](paired_b32.py) nhận hai bảng có cùng dãy row_index duy nhất, cùng label và đúng thứ tự cột p0…p(K−1). Kiểm tra xác suất hữu hạn trong [0,1], tổng hàng trong 10⁻⁶ và đủ lớp thật. Sai chỉ số, thứ tự, lớp hoặc kiểu schema thì từ chối, không tự lấy giao hai bảng.

1. Tạo nhóm chỉ số theo lớp thật k. Với mỗi lần lặp rút n_k chỉ số có hoàn lại từ lớp k. Ghép cùng dãy chỉ số vào cả Raw lẫn Full, không rút độc lập. Dùng NumPy default_rng với SeedSequence([seed,3]) theo quy ước B2. Dùng cùng dãy trong một seed và đích khi đối chiếu các phương pháp.
2. Với nhị phân lấy xác suất cột 1, không chọn lại ngưỡng. Với đa lớp dùng argmax trên thứ tự lớp cố định, hòa chọn mã nhỏ nhất. Tính Macro F1 trên đủ K nhãn, quy ước 0 khi lớp không có dự đoán. Tính thêm OvR macro trên toàn ma trận. Tuyệt đối không bỏ một lớp để cứu một lần rút lỗi.
3. Nếu thiếu lớp thật trong dữ liệu gốc, dừng và báo không ước lượng được đầy đủ. Không ghép lớp. Nếu lớp biến mất sau rút dù gốc đủ lớp, coi là lỗi triển khai. Mọi chỉ số phụ dùng ngưỡng phải giữ nguyên ngưỡng validation đã khóa.
4. Tính hiệu trong từng lần rút rồi lấy phân vị 2,5% và 97,5%. Không fit lại mô hình trong bootstrap. CI có điều kiện trên mô hình và cơ cấu lớp, không bao quát bất định huấn luyện hoặc lựa chọn giao thức.

## Số lần lặp

[Đo thử](runs/extended_attribute_b3_2/bootstrap_synthetic_benchmark.csv) dùng xác suất ngẫu nhiên giả lập, 16.000 dòng cân bằng cho 2, 4 và 10 lớp. Dùng 200 lần thật trên ví dụ giả lập, không dùng dữ liệu khách hàng hoặc kết quả test. Thời gian 2.000 và 5.000 là ngoại suy tuyến tính cho mã hiện tại, chạy nối tiếp.

| Số lần | Số mẫu kỳ vọng mỗi đuôi 2,5% | Sai số Monte Carlo của tỷ lệ 2,5%, điểm % | 18 cặp LR/HGB | 72 cặp probe |
|---:|---:|---:|---:|---:|
| 200 | 5 | 1,10 | 1,85 phút | 7,38 phút |
| 2.000 | 50 | 0,35 | 18,45 phút | 73,81 phút |
| 5.000 | 125 | 0,22 | 46,13 phút | 184,52 phút |

Sai số trên là 100 × căn bậc hai của 0,025 × 0,975 / B, mô tả dao động xác suất đuôi, không phải sai số cận CI trên thang F1/AUC. Một lượt tính lại độc lập sẽ tăng gần gấp đôi thời gian bootstrap. Đề xuất **2.000 lần cho toàn bộ 90 cặp mới**, lưu riêng 200 lần đầu để đối chiếu quy mô lịch sử. Nếu chọn 5.000, quyết định trước cho toàn bộ họ, không chỉ tăng ở kết quả sát 0. Tăng số lần không giải quyết thiên lệch chọn mô hình hoặc thiếu dữ liệu độc lập.

## Nhiều so sánh và giao nhau giữa seed

Mỗi seed báo điểm, hiệu, CI riêng. Tổng hợp trung bình và SD mẫu của ba hiệu. Không lấy trung bình hai cận, không cộng 48.000 dự đoán thành mẫu độc lập. Theo [hồ sơ B2](MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT.md), ba cặp seed 42–43, 42–44 và 43–44 có lần lượt 3.205, 3.202, 3.218 dòng test chung. Không đọc lại nhãn test trong B3.2. Các seed còn đổi trung vị số dư, token và nhiễu.

Ưu tiên báo cáo mô tả, nêu rõ CI 95% từng cặp chưa hiệu chỉnh. Nếu cần kiểm định, đăng ký trước họ 90 giả thuyết chính (18 LR/HGB và 72 probe), chỉ dùng kiểm định hoán vị hai phía ghép cặp khi thỏa giả định trao đổi dự đoán trong cặp. Ví dụ 50.000 lần, p = (1 + số lần có trị tuyệt đối thống kê không nhỏ hơn quan sát)/(50.000 + 1), hiệu chỉnh Holm ở mức 0,05 cho cả họ. Nếu chấm theo giai đoạn, chưa kết luận toàn họ tại B3.3. Chỉ số phụ và ablation là thăm dò. Khoảng chứa 0 không chứng minh tương đương. Dữ liệu tổng hợp, mốc theo train và thiết kế hậu nghiệm hạn chế suy rộng.

## Kiểm thử

[Kiểm thử tự động](test_pilot_b32.py) bao phủ lớp thiếu, sai nhãn hoặc thứ tự, ID trùng, xác suất không hợp lệ, hòa argmax, Macro F1 đủ lớp, hiệu bằng 0 khi hai bảng giống nhau, chiều dấu và đối xứng khi đổi điều kiện. Đây là kiểm thử thuật toán trên ví dụ nhỏ, không phải khoảng tin cậy thực nghiệm.
