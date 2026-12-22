# B1.1 · Kiểm toán proxy và nguồn gốc đặc trưng

**Kết luận.** Trên benchmark tổng hợp, tên và token tên là khóa tra giới tính ở những giá trị đã gặp. LR và HGB nhận một biểu diễn đã gộp phần lớn các tên này. Hai cách đánh giá khai thác lượng thông tin khác nhau. B1.1 giữ [bằng chứng B1](MULTI_ATTRIBUTE_B1_AUDIT.md) ở nhánh A và loại kênh tra cứu này khỏi nhánh B.

## A · Tra cứu và mã hóa danh mục

Đã chạy lại kiểm tra trên ba tập train và validation, ở cả Raw và Full. Mỗi tên hay token trong train chỉ ứng với một giới tính. Dùng ánh xạ train, số dòng khớp là 16.000, 16.000 và 15.990 trên 16.000. Không sai trên các dòng khớp. Mười trường hợp seed 44 chưa có khóa để tra. Tỷ lệ đúng trong số khớp đo độ chính xác có điều kiện, khác ROC-AUC đo khả năng xếp hạng trên toàn validation.

| Seed | Tên train | Tên ≥ 20 | Tên train hiếm | Dòng validation tên hiếm đã gặp | Chưa gặp | LR gộp hiếm | HGB gộp hiếm |
|---|---:|---:|---:|---:|---:|---:|---:|
| 42 | 5.100 | 57 | 5.043 | 15.749 | 0 | 15.749 | 15.749 |
| 43 | 5.100 | 52 | 5.048 | 15.753 | 0 | 15.753 | 15.753 |
| 44 | 5.097 | 34 | 5.063 | 15.820 | 10 | 15.830 | 15.820 |

[Kiểm tra encoder](runs/multi_attribute_b1_1/categorical_encoder_audit.csv) khớp số tham chiếu khi định nghĩa hiếm là đã gặp từ 1 đến 19 lần. Số đếm giống nhau cho tên thô và token. Mỗi bộ tiền xử lý được fit trên train. Kiểm tra trực tiếp infrequent_categories_ và mã biến đổi validation của [evaluation.py](evaluation.py), không fit bộ phân loại có tên.

![Tỷ trọng tên hiếm](runs/multi_attribute_b1_1/figures/rare_names.png)

- **LR** dùng OneHotEncoder với handle_unknown=infrequent_if_exist. Các tên hiếm chung một cột, kể cả tên chưa gặp khi nhóm hiếm tồn tại.
- **HGB** dùng OrdinalEncoder, cùng một mã cho các tên hiếm đã gặp. Với handle_unknown=use_encoded_value và unknown_value=NaN, mười tên chưa gặp ở seed 44 đi vào nhánh xử lý giá trị thiếu. HGB nhận trường này dưới dạng danh mục.
- Cả hai dùng min_frequency=20 và max_categories=128. Sau gộp còn 58, 53 và 35 nhóm tên kể cả nhóm hiếm, nên giới hạn 128 không gây gộp thêm. Khoảng 98,43–98,88% validation mang tên hiếm đã gặp. Gộp các tên có nhãn khác nhau vào cùng mã làm mất thông tin cần để tra từng khóa. Đây là cơ chế có thể giải thích AUC B1 gần 0,51. Chưa định lượng riêng tác động nhân quả của encoder và không thử tối ưu khai thác proxy.

## B · Phân loại và quyết định từng trường

[Danh mục nguồn](runs/multi_attribute_b1_1/feature_lineage.csv) có 26 cột CSV và 3 đặc trưng dẫn xuất. [Bảng kiểm tra train](runs/multi_attribute_b1_1/proxy_audit.csv) gồm 324 dòng, tương ứng 27 trường ngoài hai nguồn nhãn × 2 nhãn × 3 seed × 2 điều kiện. Có cả biến bị loại để truy vết. Với biến liên tục, dùng tối đa 10 nhóm phân vị. Với biến rời rạc, dùng giá trị gốc. Khoảng dưới đây là cực trị tỷ lệ tuổi ≥ 50 giữa các nhóm có ít nhất 100 dòng trên ba train Raw. Đánh giá tính xác định dùng giá trị chính xác trước khi chia nhóm.

| Nhóm | Trường và quyết định |
|---|---|
| Khóa định danh | Bỏ id và digest. Không đưa row_index vào mô hình. full_name cũng là định danh trực tiếp. |
| Nhãn nhạy cảm và rò rỉ trực tiếp | gender mã hóa trực tiếp giới tính, age xác định ngưỡng tuổi. Ẩn cả hai ở cả hai tác vụ. origin_province và exit là nhãn cũ, chỉ dùng để xác minh phân tầng. |
| Proxy xác định | Loại full_name trước biến đổi nên Full không tạo token tên. Tính xác định quan sát được áp dụng cho giới tính trên khóa đã gặp. Không có bằng chứng tương tự cho tuổi với độ phủ đáng kể. |
| Liên hệ thống kê | Giữ married (26,0–70,9%), balance (27,7–59,3%) và monthly_ir (42,4–46,5%). Các mã married đều chứa hai nhóm tuổi. Chưa xác minh hướng phụ thuộc. |
| Đặc trưng dẫn xuất | Giữ balance_income_ratio = balance / (monthly_ir + 1), tính lại sau nhiễu. Tỷ lệ 22,0–66,3%. Seed 42 Raw chỉ có 4 dòng thuộc hai giá trị lặp của tỷ số, cả hai nhóm đều thuần nhãn tuổi. Độ phủ này không đủ để kết luận proxy xác định. |
| Nghề, điểm và thời gian | Giữ occupation (43,3–45,7%), credit_sco (42,5–45,9%), tenure_ye (43,3–44,9%), created_date (42,9–45,7%) và last_active_date (43,2–45,7%). Mọi nghề đều có tuổi từ 20 đến 90 trên mỗi train. Hai ngày được chuyển sang ngày epoch. Thâm niên liên hệ thời điểm mở tài khoản. Chưa có bằng chứng các trường này sao chép tuổi. |
| Địa chỉ | Giữ address ở dạng thô hoặc token. Cả 16 giá trị đều có hai lớp cho từng mục tiêu trên cả ba train. Địa chỉ vẫn nhạy cảm, chưa đánh giá nguy cơ liên kết ngoài benchmark. |
| Sử dụng dịch vụ | Giữ nums_card, nums_service, active_member, last_transaction_month theo B1. Trường cuối là số gốc, chưa xác minh đơn vị. active_member trùng phân nhóm mobile của digital_behavior trên cả ba train. Đây là phụ thuộc giữa hai đầu vào, không xác định giới tính hay nhóm tuổi. |
| Nguồn chưa rõ | Tiếp tục bỏ customer_segment, engagement_score, loyalty_level, digital_behavior, risk_score, risk_segment và cluster_group. Thiếu công thức phân khúc, điểm và cụm. risk_segment có liên hệ risk_score, nhưng chưa có quy tắc sinh được xác minh. Không đưa trở lại theo điểm số. |
| Biến dẫn xuất ngoài B1 | Bỏ customer_value_score vì chứa engagement_score và risk_credit_ratio vì chứa risk_score. Công thức được ghi trong bảng nguồn. |

Các nhãn phân loại có thể cùng áp dụng cho một trường. “Liên hệ thống kê” chỉ nhóm biến được kiểm tra về tương quan, không hàm ý ý nghĩa thống kê. Không có mã sinh dữ liệu gốc để loại trừ phụ thuộc từ trước khi ghi CSV. Đặc biệt, một giá trị số chỉ gặp một lần tự nhiên sẽ thuộc một lớp. Không coi đó là bằng chứng sao chép nhãn.

## Kiểm soát trước huấn luyện

[Biên bản sáu kiểm tra](runs/multi_attribute_b1_1/leakage_tests.csv) xác nhận đúng schema 14 trường, công thức tỷ số, thứ tự và chỉ số phân hoạch. Cả 12 lần thay riêng giới tính hoặc chuyển tuổi sang phía đối diện ngưỡng đều giữ nguyên đầu vào. Từng giá trị của 14 trường trùng B1 sau bỏ tên trên toàn bộ 80.000 dòng ở cả sáu điều kiện. Vị trí address trong DIRECT và nguồn nhiễu theo NOISE được giữ nguyên. Không nạp embedding.

Mã chỉ fit bộ tiền xử lý trên 48.000 dòng train, kiểm tra số dòng của StandardScaler trước huấn luyện và trong từng pipeline đã fit. Không phát hiện rò rỉ trực tiếp còn lại qua các phép kiểm tra này. Không loại trừ quan hệ nhiều biến, nguồn phụ trợ bên ngoài hay rò rỉ do khâu sinh dữ liệu. Xem [kết quả nhánh B](MULTI_ATTRIBUTE_B1_1_REPORT.md).
