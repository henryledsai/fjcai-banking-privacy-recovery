# B3.1 · Kiểm toán rò rỉ trên train

## Phạm vi và phương pháp

[Ma trận nguồn](runs/extended_attribute_b3_1/feature_lineage.csv) gồm 87 hàng, tương ứng 3 đích × (26 trường CSV + 3 biến dẫn xuất). Phân loại chồng lấp vì một biến có thể được bảo vệ, có liên hệ hợp lệ trong giả định công bố và chưa biết công thức sinh. Hai cột common_keep và specific_keep quyết định việc đưa vào từng thiết kế. “Unknown provenance” chỉ nguồn sinh CSV. Không suy ra quan hệ nhân quả từ tên cột.

[Script kiểm toán](extended_b31.py) dùng từng tập train 48.000 dòng theo đúng thứ tự đã lưu. [Kiểm tra bổ sung](extended_b31_supplement.py) dùng 32.000 dòng đầu làm bảng tham chiếu và 16.000 dòng cuối **cũng thuộc train** làm đối chứng. Không dùng validation hoặc test. Không huấn luyện bộ phân loại. Mức độ liên hệ Cramér V tính trên train theo danh mục hoặc tối đa 10 nhóm phân vị cho biến số có trên 20 mức. Không gán thứ tự cho mã hôn nhân. Cột V bỏ trống cho khóa ID và chuỗi nhiều mức không phù hợp. Các trị số chỉ mô tả.

Với mỗi khóa, đếm nhãn phổ biến nhất trên phần tham chiếu, hòa chọn cột đầu theo thứ tự nhãn. Đo độ phủ và tỷ lệ đúng có điều kiện trên dòng có khóa từng gặp. Cờ gần xác định do kiểm toán đề xuất khi phủ ≥ 90% và đúng ≥ 95%. Cờ xác định còn yêu cầu phủ 100%, không sai và mỗi khóa toàn train chỉ có một nhãn. Không dùng cờ để tự động chọn biến.

## Kết quả kiểm tra đầu vào

| Phép kiểm tra | Bằng chứng |
|---|---|
| Thay đổi nhãn | [36/36 đạt](runs/extended_attribute_b3_1/leakage_audit.csv) cho 3 đích × 2 schema × 2 điều kiện × 3 seed. Xoay mã lớp, hoặc đổi số dư sang phía đối diện trung vị, giữ các trường khác. |
| Thứ tự biến đổi | So xử lý sau khi che nguồn với xử lý đủ trường rồi chiếu cùng cột. Từng giá trị, kiểu và thứ tự bằng nhau. |
| Tiền xử lý | Chỉ học StandardScaler, OneHotEncoder và OrdinalEncoder trên đặc trưng train, áp lại trên bản sao. Kết quả bằng nhau. Không thiếu nên bước điền thiếu là đồng nhất trên dữ liệu này. Không gọi LR/HGB. |
| Serialization | Chỉ truyền các cột theo danh sách. Hash chuỗi field_text V2 theo cột và thứ tự hàng, không chỉ số hay tên tệp, khớp trước và sau thay nhãn. Không nạp tokenizer, không kiểm tra trực tiếp ID subword, mask hoặc embedding ở B3.1. |
| Proxy toàn cục | [504 hàng đơn biến](runs/extended_attribute_b3_1/proxy_train.csv) gồm 28 trường ngoài từng đích ở Raw/Full. [276 kiểm tra cặp](runs/extended_attribute_b3_1/joint_proxy_train.csv) trên Raw cho các cặp trường gốc được giữ có ≤ 300 mức mỗi trường. Không có cờ gần xác định trên toàn phần đối chứng. |

Hàm release_features được gọi trên train, nên token và dãy nhiễu là đối chứng nội bộ cùng thứ tự train. Không tuyên bố chúng trùng từng dòng với lần biến đổi toàn CSV của B2. Đã kiểm tra vị trí sinh nhiễu theo [seed, vị trí gốc] của cả bốn trường. Bước chính thức phải xác minh lại cùng thứ tự toàn bảng theo giao thức đã duyệt, không thay đổi chính sách phân hoạch.

## Nguồn trực tiếp và đường truyền thông tin

- **Married và occupation** bị bỏ trước tạo đầu vào tương ứng ở cả Raw và Full. Không có công thức trong protocol.py dùng hai cột này để tạo ba biến dẫn xuất. Tất cả phân khúc và cụm chưa rõ nguồn tiếp tục bị loại theo B2.
- **Balance** là đường rò rỉ trực tiếp nếu giữ cột số dư hoặc phiên bản đã nhiễu. Tỷ số balance_income_ratio = balance / (monthly_ir + 1) chứa chính tử số dưới dạng biến đổi. Đã xác minh công thức Raw bằng so sánh chính xác. Khi có mẫu số, quan hệ đại số đủ để tiết lộ tử số tương ứng, dù tỷ số đứng riêng ít lặp. Loại cả hai cột khỏi đầu vào. Không ước lượng số dư gốc từ bản nhiễu.
- **Thứ tự nhiễu** được bảo toàn bằng cách tách nhãn rồi bỏ số dư thật, đặt số 0 độc lập vào đúng trường bắt buộc trong bản sao kỹ thuật. Pipeline gốc vẫn lặp qua NOISE cố định gồm balance, monthly_ir, credit_sco, risk_score. Giá trị đệm và tỷ số tính từ đệm không đi vào xử lý học hay chuỗi. Cơ chế này tránh lỗi thiếu cột mà không sửa nguồn gốc. Đã đối chiếu từng trường giữ lại với phép chiếu sau biến đổi.
- **customer_value_score** dùng engagement_score, credit_sco và tenure_ye. **risk_credit_ratio** dùng risk_score và credit_sco. Không có đường tính trực tiếp từ ba đích mới theo mã hiện có, nhưng cả hai vẫn nằm ngoài schema B2. Không thể xác nhận điểm nguồn không sử dụng đích ở khâu tạo dữ liệu.
- Bỏ id và digest, full_name và token tên, gender, age, origin_province, exit, customer_segment, engagement_score, loyalty_level, digital_behavior, risk_score, risk_segment, cluster_group theo nền B2. Address là trường nhận diện theo chính sách cột gốc. Giữ theo giả định B2 để thử Raw so với Full, không kết luận rằng công bố địa chỉ là an toàn.

## Quan hệ quan sát được

**Married.** V trung bình Raw với tuổi khoảng 0,169, giới tính 0,009, nghề 0,012, số dư 0,036, monthly_ir 0,019 và tỷ số 0,047. Hiệu ứng mã đa số lớn. Các kết quả tra tên đạt khoảng 59,5%, thấp hơn tỷ lệ lớp đa số khoảng 66,5% trên phần đối chứng. Tuổi và giới tính vẫn bị loại theo B2.

**Occupation.** V với customer_segment khoảng 0,719, cluster_group 0,466, monthly_ir 0,463, balance 0,279. Cả bốn giá trị phân khúc đều chứa nhiều lớp nghề. Ví dụ cùng một nghề không đồng nghĩa cùng một phân khúc. Các biến phân khúc bị loại vì chính sách và thiếu công thức, không dựa vào mức V. Tra monthly_ir trên khóa đã gặp đúng khoảng 39,5%, so với đối chứng đa số khoảng 10%. Đây có thể là tín hiệu gắn với cách sinh dữ liệu.

**Balance.** [Spearman trên train](runs/extended_attribute_b3_1/balance_associations.csv) với monthly_ir khoảng 0,769–0,771, credit_sco 0,381–0,386, risk_score −0,564 đến −0,562, tỷ số 0,623–0,624. V giữa nhóm số dư theo trung vị và occupation khoảng 0,596, tra theo nghề đạt khoảng 74,1%. Không loại nghề hoặc monthly_ir chỉ vì liên hệ mạnh. Tỷ số phải bỏ vì có phụ thuộc đại số đã biết.

![Tra cứu trên train](runs/extended_attribute_b3_1/figures/train_lookup.png)

**Proxy cục bộ.** [Kiểm tra nhóm thuần](runs/extended_attribute_b3_1/local_purity_train.csv) chỉ chọn khóa có ≥ 20 dòng tham chiếu và ít nhất 95% cùng nhãn. Với monthly_ir, các khóa như vậy phủ 3.365–3.440/16.000 dòng khi xét số dư và đúng 97,44–97,70% trên nhóm đó. Với nghề, phủ 225–267 dòng và đúng 97,97–98,67%. Với số dư, một mã nghề phủ 1.548–1.566 dòng và đúng khoảng 97%. Phân bố cục bộ này cần báo cáo theo độ phủ, không gọi là ánh xạ tất định toàn tập. Đề xuất kiểm tra độ nhạy ẩn monthly_ir như nghiên cứu riêng nếu được duyệt, không cộng vào 180 tổ hợp dự kiến.

**Token.** Phân hoạch theo giá trị bằng nhau của tên và địa chỉ được giữ nguyên khi thay token. Độ phủ, số dòng đúng và số khóa trộn lớp khớp Raw/Full. Tên có ít nhất 4.819 khóa trộn lớp cho hôn nhân, 5.083 cho nghề và 4.974 cho nhóm số dư qua các train. Chưa phát hiện kênh tra xác định tương tự giới tính B1. Vẫn loại tên. Phép kiểm tra không bao quát các tổ hợp nhiều chiều, dữ liệu phụ ngoài benchmark hoặc biến tiềm ẩn từ bộ sinh chưa công bố.
