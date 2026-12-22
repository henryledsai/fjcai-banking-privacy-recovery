# B1.1 · Suy luận có kiểm soát khi ẩn tên

**Đã hoàn thành 24/24 lượt pilot trên validation.** Sau khi ẩn cả tên và token tên, LR và HGB xếp hạng giới tính gần mức ngẫu nhiên, trong khi vẫn phân biệt được nhóm tuổi. Các chênh lệch Raw/Full nhỏ và không cùng chiều ở hai mô hình tuổi. Chưa có kết quả test cho hai mục tiêu này.

## Thiết kế và bằng chứng

[Nhánh A](MULTI_ATTRIBUTE_PROXY_AUDIT.md) kiểm tra kênh tra cứu tên của B1. Nhánh B dùng [giao thức khóa trước fit](MULTI_ATTRIBUTE_B1_1_PROTOCOL.md) và [14 trường chung](runs/multi_attribute_b1_1/selected_features.csv). Bên nhận thấy bản phát hành đã ẩn tên, tuổi, giới tính, nhãn cũ và khóa. Raw còn địa chỉ, Full token hóa địa chỉ và thêm nhiễu số theo quy trình cũ. Trong bốn trường chịu nhiễu, risk_score không đi vào mô hình. B1 có thêm tên hoặc token tên. Nghiên cứu địa lý dùng cả tuổi và giới tính trong 26 giá trị V2. Không so sánh AUC giữa ba thiết kế như thể chỉ thay nhãn.

Sử dụng CSV tổng hợp 80.000 × 26, ba seed 42–44 chung phân hoạch gốc. Mỗi seed fit trên 48.000 dòng và đánh giá trên 16.000 dòng validation. Tập test chỉ được kiểm tra cấu trúc và tính nhất quán biến đổi. Dữ liệu không được phân tầng lại theo hai nhãn mới. Môi trường Python 3.12.0, scikit-learn 1.8.0, NumPy 2.3.5, pandas 2.2.3, một luồng. [Run manifest](runs/multi_attribute_b1_1/run.json) ghi hash đầu vào, mã và thời điểm kiểm tra trước huấn luyện. [Mã B1.1](audit_b1_1.py) dùng nguyên cấu hình dự án, không ghi đè thư mục đã có.

## ROC-AUC validation

Mỗi ô là trung bình ± độ lệch chuẩn mẫu qua ba seed. Δ là Full trừ Raw tính trên số chưa làm tròn trong từng seed. SD của Δ được tính từ ba hiệu ghép cặp.

| Mục tiêu | Mô hình | Raw | Full | Δ |
|---|---|---:|---:|---:|
| Giới tính | LR | 0,495596 ± 0,003640 | 0,495484 ± 0,003497 | −0,000112 ± 0,000148 |
| Giới tính | HGB | 0,498447 ± 0,003438 | 0,496844 ± 0,004948 | −0,001603 ± 0,004886 |
| Tuổi ≥ 50 | LR | 0,687807 ± 0,002567 | 0,687719 ± 0,002524 | −0,000087 ± 0,000072 |
| Tuổi ≥ 50 | HGB | 0,695047 ± 0,004153 | 0,695301 ± 0,003948 | +0,000254 ± 0,000377 |

![AUC validation theo thiết kế và mô hình](runs/multi_attribute_b1_1/figures/validation_auc.png)

Hai biểu đồ dùng thang ngang khác nhau. Thanh sai số là SD, không phải khoảng tin cậy. Xem [12 cặp AUC](runs/multi_attribute_b1_1/paired_auc.csv).

## Đối chiếu mô tả với B1

| Mục tiêu | Mô hình | B1 Raw | B1 Full | B1.1 − B1 Raw | B1.1 − B1 Full |
|---|---|---:|---:|---:|---:|
| Giới tính | LR | 0,509354 | 0,509227 | −0,013758 | −0,013743 |
| Giới tính | HGB | 0,511732 | 0,509765 | −0,013285 | −0,012920 |
| Tuổi ≥ 50 | LR | 0,687301 | 0,687236 | +0,000506 | +0,000484 |
| Tuổi ≥ 50 | HGB | 0,694580 | 0,695038 | +0,000467 | +0,000264 |

[Đối chiếu 24 khóa](runs/multi_attribute_b1_1/b1_vs_b1_1.csv) dùng B1 cloud và B1.1 cục bộ. Việc bỏ tên đi cùng mức giảm khoảng 0,013–0,014 AUC giới tính. Thay đổi AUC tuổi dưới 0,00051 theo trị tuyệt đối của bốn hiệu trung bình. Không chạy lại bộ phân loại B1 tại máy. Bản vá Python và hash evaluation.py khác giữa hai môi trường như [kiểm toán B1](MULTI_ATTRIBUTE_B1_AUDIT.md) đã ghi nhận. Thay đổi số cột cũng có thể ảnh hưởng việc fit. Không coi hiệu trên là ước lượng nhân quả.

## Chẩn đoán xác suất và ngưỡng

| Nhãn | Mô hình | Điều kiện | AP | BA | F1 | Tỷ lệ dự đoán dương | SD xác suất |
|---|---|---|---:|---:|---:|---:|---:|
| Giới tính | LR | Raw | 0,4970 | 0,5030 | 0,6305 | 86,68% | 0,0128 |
| Giới tính | LR | Full | 0,4969 | 0,5028 | 0,6327 | 87,45% | 0,0128 |
| Giới tính | HGB | Raw | 0,4990 | 0,5044 | 0,3217 | 34,24% | 0,0336 |
| Giới tính | HGB | Full | 0,4980 | 0,5036 | 0,3491 | 40,59% | 0,0334 |
| Tuổi ≥ 50 | LR | Raw | 0,6196 | 0,6377 | 0,6084 | 49,07% | 0,1564 |
| Tuổi ≥ 50 | LR | Full | 0,6195 | 0,6376 | 0,6069 | 48,52% | 0,1563 |
| Tuổi ≥ 50 | HGB | Raw | 0,6256 | 0,6426 | 0,6095 | 47,45% | 0,1699 |
| Tuổi ≥ 50 | HGB | Full | 0,6264 | 0,6417 | 0,6132 | 49,16% | 0,1698 |

Các ô là trung bình ba seed. BA là balanced accuracy. AP là average precision, tính riêng với PR-AUC hình thang. SD xác suất đo độ phân tán giữa 16.000 xác suất trong mỗi lượt. [24 dòng chỉ số](runs/multi_attribute_b1_1/validation_metrics.csv) và [trung bình cùng SD mẫu](runs/multi_attribute_b1_1/validation_summary.csv) còn có accuracy, precision, recall, PR-AUC, ngưỡng và số đếm nhầm lẫn.

Ngưỡng tối đa BA được chọn trên chính validation. Mọi chỉ số phụ thuộc ngưỡng chỉ để chẩn đoán. HGB Full giới tính dự đoán dương 1,89%, 93,04% và 26,84% theo seed, dù BA quanh 0,50. Vì thế F1 đơn lẻ dễ gây hiểu nhầm. Không đảo chiều xác suất hoặc thay ngưỡng tuổi để cải thiện kết quả.

## Quyết định khoa học

- **Giới tính** phù hợp làm đối chứng có tín hiệu yếu sau kiểm soát tên. Giữ riêng kết quả rủi ro tra cứu trong điều kiện phát hành có tên. Không suy ra giới tính an toàn từ AUC gần 0,5.
- **Nhóm tuổi** phù hợp tiếp tục đánh giá khả năng suy luận còn lại. Liên hệ với hôn nhân và tỷ số tài chính cần được công khai với giới hạn thiếu mã sinh dữ liệu.
- **Đề xuất tiếp tục đủ 120 tổ hợp sau phê duyệt** để tránh chọn bỏ mục tiêu yếu sau khi xem validation. Hai nhãn dùng chung đầu vào nên có thể chia sẻ embedding mới nếu vượt kiểm tra đồng nhất. Xem [đề xuất B2](MULTI_ATTRIBUTE_B2_PROTOCOL_PROPOSAL.md).

Ba seed có thể trùng dòng giữa các lần chia. Mốc 50 được chọn hậu nghiệm. Dữ liệu tổng hợp, chưa xác minh chiều sinh các proxy, chưa có mẫu xác nhận độc lập. Không suy rộng sang ngân hàng thật, không khẳng định bảo đảm riêng tư, tương đương Raw/Full hoặc đánh đổi churn trên 14 trường. B1.1 chỉ lưu chỉ số tổng hợp. [Mã kiểm tra](runs/multi_attribute_b1_1/verify_and_plot.py) đối chiếu số đếm, trung bình, SD và hiệu AUC, chưa thể tái tính AUC từ xác suất lưu riêng. Dừng sau báo cáo.
