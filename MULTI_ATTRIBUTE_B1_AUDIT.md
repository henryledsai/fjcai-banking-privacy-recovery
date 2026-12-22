# B1 · Kiểm toán khả thi và rò rỉ thuộc tính

**Dừng trước pilot cục bộ theo quyết định của chủ nhiệm sau khi phát hiện proxy giới tính xác định.** Không gọi hàm run của [pilot_b.py](optionB/pilot_b.py), không fit LR/HGB, không chạy Transformer, không chấm test. Kết quả dưới đây gồm kiểm tra dữ liệu tại workspace và số validation có sẵn từ môi trường tham chiếu. Chưa có đối chiếu AUC giữa hai môi trường. B2 chưa triển khai.

## 1. Phát hiện quyết định dừng

Trên từng train, nhóm theo giá trị chính xác của `full_name` ở Raw hoặc token tương ứng ở Full. Đếm số nhãn giới tính khác nhau mỗi nhóm. Tất cả nhóm chỉ có một nhãn. Lấy nhãn duy nhất của từng nhóm train, ghép validation theo cùng giá trị và đếm số dòng khớp. Không gán nhãn cho khóa chưa thấy. Không dùng validation để xây bảng ánh xạ. Không lưu tên, token hoặc ánh xạ cá nhân.

| Seed | Điều kiện | Khóa train | Khóa xuất hiện ≥ 2 lần | Khóa có cả hai giới tính | Dòng validation tìm thấy / 16.000 | Sai trong số tìm thấy |
|---|---|---:|---:|---:|---:|---:|
| 42 | Raw | 5.100 | 5.094 | 0 | 16.000 | 0 |
| 42 | Full | 5.100 | 5.094 | 0 | 16.000 | 0 |
| 43 | Raw | 5.100 | 5.089 | 0 | 16.000 | 0 |
| 43 | Full | 5.100 | 5.089 | 0 | 16.000 | 0 |
| 44 | Raw | 5.097 | 5.087 | 0 | 15.990 | 0 |
| 44 | Full | 5.097 | 5.087 | 0 | 15.990 | 0 |

Độ phủ lần lượt 100%, 100% và 99,9375%. Seed 44 có 10 dòng chưa gặp. Tỷ lệ đúng có điều kiện là 100% ở cả sáu trường hợp. Đây là chẩn đoán quan hệ dữ liệu trên train và validation, không phải ROC-AUC hay kết quả test. ID khách hàng tách biệt vẫn có thể trùng tên. Full giữ quan hệ bằng nhau giữa các bản ghi, nên bên nhận có mẫu gắn nhãn cùng không gian token có thể tận dụng quan hệ này mà không cần đảo token.

**Phân biệt hai cơ chế.** Mã đã bỏ nhãn trước tạo đặc trưng. Tuy vậy, trường có sẵn trong dữ liệu tổng hợp hoạt động như khóa tra nhãn giới tính. Chưa biết tên sinh theo giới tính, giới tính sinh theo tên hay cả hai cùng nguồn. Xem đây là rò rỉ qua proxy trong thiết kế hiện tại và áp dụng điều kiện dừng của [CODEX_NEXT](optionB/CODEX_NEXT.md).

**Vì sao AUC tham chiếu có thể gần 0,5?** [evaluation.py](evaluation.py) nhóm danh mục hiếm với min_frequency = 20 và max_categories = 128. Chỉ 57, 52 và 34 khóa tên đạt tần suất 20 trong train theo seed. Mô hình có thể mất phần lớn tín hiệu phân biệt tên ở tiền xử lý. Đây là giải thích khả dĩ, chưa kiểm định nhân quả. Điểm thấp của hai mô hình không chứng minh giới tính khó suy ra.

## 2. Dữ liệu, phân hoạch và môi trường

Gốc dự án là thư mục chứa [protocol.py](protocol.py), [evaluation.py](evaluation.py) và [optionB](optionB/README.md). Kiểm tra bằng .venv/Scripts/python.exe -B, bật assert, không sửa môi trường. Nguồn tham chiếu là [manifest](optionB/cloud_validation/manifest.json) và [schema](optionB/cloud_validation/schema.csv).

- [CSV](data/vietnam_bank_churn_2025.csv) khớp SHA-256 `a5f4fed25cef97024b257c79be72651bc16fada2df1a395b8a4a8b0ba889db40`. Khớp 80.000 × 26, tên và thứ tự cột, kiểu, số giá trị riêng và số thiếu từng cột. Không thiếu dữ liệu. ID duy nhất. Tổng 39.992 female và 35.339 tuổi ≥ 50, đúng mô tả tham chiếu. Mốc tuổi đã chọn sau khi xem thống kê tổng thể, giữ nguyên.
- [verified_run](verified_run/split_indices.csv) khớp hash tham chiếu `000ca964e1e954f36765e8e9670fe5832aa61ddcb3e14b4a30eeb6111ba22ca3`. [final_reconstruction](runs/final_reconstruction/split_indices.csv) có hash `65ad70554acf6d4cc88ffc970debf62f47c09ffc3f3b1abf10c12931835db2ab`. Khác duy nhất LF và CRLF, xác nhận bằng so sánh byte sau chuẩn hóa trong bộ nhớ.
- Hai bảng bằng nhau chính xác theo seed, partition, row_index và thứ tự 240.000 dòng. Khớp cả 9 dãy chỉ số tái tạo bằng protocol.make_split phân tầng địa lý × churn. Mỗi seed phủ đúng 0–79.999 một lần, 48.000/16.000/16.000 dòng với ID riêng biệt. Test chỉ tham gia kiểm tra cấu trúc phân hoạch và biến đổi toàn bảng, không đánh giá nhãn test.
- Python cục bộ 3.12.0, tham chiếu 3.12.16. Cùng sklearn 1.8.0, NumPy 2.3.5, pandas 2.2.3. SHA-256 của pilot_b.py và protocol.py khớp manifest. evaluation.py cục bộ `3876902364b45a0cdb97e19567c4ee61d74b73dbde067749986a391156d60486` khác tham chiếu `121616002a5aaefdb474149c9596496c73302be0dad06c944ac0899baa7a9c7b`. Bản trong ZIP FJCAI2027-banking-privacy-recovery ở workspace khớp hash tham chiếu. So sánh mã cho thấy chỉ tách threshold_candidates khỏi choose_threshold, giữ quy tắc hòa, fit và AUC. Chưa thể xác nhận kết quả số cục bộ.

| Seed | Female train / 48.000 | Female validation / 16.000 | Tuổi ≥ 50 train / 48.000 | Tuổi ≥ 50 validation / 16.000 |
|---|---:|---:|---:|---:|
| 42 | 24.031 | 8.025 | 21.211 | 6.973 |
| 43 | 24.037 | 7.957 | 21.196 | 7.069 |
| 44 | 23.997 | 7.978 | 21.252 | 6.998 |

## 3. Kiểm tra luồng nhãn và phụ thuộc

Hàm features bỏ đồng thời gender và age trước release_features. Hàm này bỏ origin_province và exit, xử lý rồi bỏ khóa định danh trước tạo biến dẫn xuất. Sau đó chọn đúng 15 trường theo manifest. ColumnTransformer nhận danh sách tên cột, không dùng chỉ số dòng. Với mỗi seed 42–44 và Raw/Full, kiểm tra ma trận 80.000 × 15, đổi riêng male ↔ female, rồi trên bản sao khác đổi tuổi ≥ 50 thành 25 và tuổi < 50 thành 65. **12/12 phép so sánh chính xác không đổi** kể cả kiểu và thứ tự. Đảo nhãn chỉ mục DataFrame trong khi giữ thứ tự bản ghi cũng không đổi giá trị ở 6/6 trường hợp. Thứ tự vật lý vẫn cần cố định do cấp token và nhiễu theo dòng. Phép thử này không tái sinh các biến CSV đã tồn tại.

### 15 trường theo đúng thứ tự

14 trường đầu đọc trực tiếp từ CSV. Chỉ xác minh được biến đổi trong dự án, không tìm thấy mã sinh benchmark hoặc từ điển công thức đầy đủ. Chẩn đoán sau dùng train seed 42 trừ khi có ghi chú khác. Các khoảng tỷ lệ tuổi ≥ 50 dùng nhóm giá trị rời rạc hoặc nhóm phân vị gần 10 phần, loại nhóm dưới 100 dòng khỏi phép mô tả khoảng.

| Trường | Biến đổi và bằng chứng phụ thuộc |
|---|---|
| full_name | Raw giữ nguyên, Full token 128 bit theo cột. Proxy xác định giới tính ở cả ba seed. Có 4.965/5.100 tên train seed 42 thuộc cả hai nhóm tuổi. |
| credit_sco | Full thêm nhiễu nhân. Tương quan Pearson với tuổi khoảng 0,011. Chưa xác minh công thức điểm có dùng tuổi hoặc giới tính. |
| occupation | Giữ danh mục. Cả 10 nghề đều có tuổi từ 20 đến 90, kể cả nhóm hưu trí. Tỷ lệ ≥ 50 khoảng 43,3–45,4%. Khả năng phản ánh nghề thực tế hạn chế. |
| balance | Full thêm nhiễu nhân. Tỷ lệ ≥ 50 theo nhóm số dư 28,4–58,1%. Có tương quan, chưa xác định quy tắc sinh. |
| monthly_ir | Full thêm nhiễu nhân. Tỷ lệ 42,4–46,5%. Là mẫu số sau cộng 1 của tỷ số. Chưa xác minh đơn vị. |
| address | 16 giá trị, Full token nhất quán. Tỷ lệ 42,5–45,9%. Có thể liên quan địa lý. |
| tenure_ye | Năm mức 0–4. Mỗi mức ứng với hai năm mở tài khoản liền nhau. Tương quan với tuổi 0,007. Không có bằng chứng đây là tuổi. |
| married | Bốn mã 0–3, tỷ lệ ≥ 50 lần lượt khoảng 26,0%, 46,2%, 57,8%, 70,9%. Mỗi mã có cả hai lớp. Proxy tuổi mạnh, chưa rõ cách sinh. |
| nums_card | Năm mức, tỷ lệ 43,3–44,7%. Không có công thức bổ sung trong pipeline. |
| nums_service | Tám mức, tỷ lệ 43,1–45,6%. Chưa biết cách sinh theo hồ sơ. |
| active_member | Boolean, tỷ lệ 43,9–44,3%. Trùng phân nhóm digital_behavior trên train kiểm tra. |
| last_active_date | Đổi ngày/tháng/năm sang ngày epoch. Tỷ lệ 43,2–45,0%. Không dùng ngày sinh. |
| last_transaction_month | Giữ số gốc, 17.132 giá trị toàn bộ CSV. Không giả định đây là tháng lịch. Chưa rõ ngữ nghĩa. |
| created_date | Đổi sang ngày epoch. Năm 2021–2025 trên train, tương quan với tuổi −0,009. Liên hệ tenure_ye, chưa có công thức chính xác. |
| balance_income_ratio | balance / (monthly_ir + 1), tính sau nhiễu nếu Full. Tỷ lệ theo phân vị Raw 22,5–66,3%. Không đọc nhãn trực tiếp nhưng kế thừa phụ thuộc từ hai đầu vào. |

### 12 cột CSV bị loại và hai biến dẫn xuất không chọn

| Trường | Lý do hoặc quan hệ quan sát |
|---|---|
| id | Khóa duy nhất, bỏ cả digest. Không đưa row_index vào FIELDS. |
| gender | Nhãn female = 1, male = 0, ẩn cho cả hai tác vụ. |
| age | Nguồn nhãn tuổi ≥ 50, ẩn cả tuổi số và nhóm tuổi. |
| origin_province | Nhãn địa lý cũ, dùng cho phân tầng gốc. |
| exit | Nhãn churn cũ, dùng cho phân tầng gốc. |
| customer_segment | Bốn phân khúc, chưa rõ biến phân nhóm. |
| engagement_score | Điểm tổng hợp chưa rõ công thức, là nguồn của customer_value_score. |
| loyalty_level | Ba mức, chưa xác minh cách suy ra từ hoạt động hay thâm niên. |
| digital_behavior | Trong train seed 42, 10.317 mobile ứng với active_member đúng, 37.683 offline ứng với sai. Không xác định chiều sinh. |
| risk_score | Điểm tổng hợp chưa rõ nguồn, vẫn chịu nhiễu Full trước khi bị bỏ. |
| risk_segment | Nhóm Medium chỉ xuất hiện ở tứ phân vị risk_score cao nhất trên train kiểm tra. Chưa xác minh ngưỡng. |
| cluster_group | Bốn cụm, không có danh sách biến dùng tạo cụm. |
| customer_value_score | 0,4 × engagement_score + 0,4 × credit_sco + 0,2 × tenure_ye. Ngoài FIELDS. |
| risk_credit_ratio | risk_score / (credit_sco + 1). Ngoài FIELDS. |

Không phát hiện bản sao trực tiếp của nhóm tuổi trong mã. Quan hệ thống kê không đủ chứng minh hoặc bác bỏ việc bộ sinh dùng nhãn. Không chọn lại biến theo các chẩn đoán này.

## 4. Kiểm tra nội bộ 24 AUC tham chiếu

[validation.csv](optionB/cloud_validation/validation.csv) có đủ 24 khóa duy nhất (target, seed, condition, learner). Ghép Raw/Full, tính hiệu trước làm tròn rồi tính trung bình ba seed. Khớp [paired_validation.csv](optionB/cloud_validation/paired_validation.csv) và [means.csv](optionB/cloud_validation/means.csv) trong sai số tuyệt đối 10⁻¹⁴. Không có xác suất nguồn để tính lại ROC-AUC độc lập. **0/24 cặp môi trường đã được so sánh**, sai lệch cục bộ chưa xác định.

| Nhãn | Mô hình | Seed | Raw cloud | Full cloud | ΔAUC cloud |
|---|---|---:|---:|---:|---:|
| Gender | LR | 42 | 0,50756944 | 0,50741086 | −0,00015858 |
| Gender | LR | 43 | 0,51011689 | 0,51015546 | +0,00003856 |
| Gender | LR | 44 | 0,51037569 | 0,51011415 | −0,00026153 |
| Gender | HGB | 42 | 0,51450194 | 0,51023913 | −0,00426281 |
| Gender | HGB | 43 | 0,51236786 | 0,51059561 | −0,00177225 |
| Gender | HGB | 44 | 0,50832711 | 0,50845885 | +0,00013174 |
| Age ≥ 50 | LR | 42 | 0,68433732 | 0,68434242 | +0,00000510 |
| Age ≥ 50 | LR | 43 | 0,68815604 | 0,68800036 | −0,00015569 |
| Age ≥ 50 | LR | 44 | 0,68940831 | 0,68936391 | −0,00004440 |
| Age ≥ 50 | HGB | 42 | 0,69141261 | 0,69214703 | +0,00073442 |
| Age ≥ 50 | HGB | 43 | 0,69302982 | 0,69388397 | +0,00085415 |
| Age ≥ 50 | HGB | 44 | 0,69929717 | 0,69908214 | −0,00021503 |

| Trung bình validation tham chiếu | Raw | Full | ΔAUC |
|---|---:|---:|---:|
| Gender LR | 0,509354 | 0,509227 | −0,000127 |
| Gender HGB | 0,511732 | 0,509765 | −0,001968 |
| Age Group LR | 0,687301 | 0,687236 | −0,000065 |
| Age Group HGB | 0,694580 | 0,695038 | +0,000458 |

Cả tám trung bình khớp số người dùng cung cấp ở sáu chữ số thập phân. Chỉ số phụ phụ thuộc ngưỡng được đo ngay trên validation chọn ngưỡng nên chỉ dùng chẩn đoán. Không có CI hay kết quả chính thức cho hai thuộc tính.

## 5. Đánh giá khả thi và hướng xử lý

**Gender** phù hợp nghiên cứu rủi ro do token giữ quan hệ bằng nhau và giới hạn của đối thủ được mô hình hóa. Chưa phù hợp để dùng riêng LR/HGB chứng minh rủi ro thấp. **Age Group** có tín hiệu trên validation tham chiếu và đáng nghiên cứu tiếp, với điều kiện trình bày rõ proxy, mốc tuổi hậu nghiệm và giới hạn dữ liệu tổng hợp. Không có cơ sở coi chênh lệch nhỏ là bảo đảm riêng tư.

Giữ nguyên cả hai mục tiêu trong phạm vi. [Đề xuất B2](MULTI_ATTRIBUTE_EXPERIMENT_PROPOSAL.md) mô tả 120 tổ hợp, phương án xử lý proxy và tài nguyên. Chờ đánh giá của chủ nhiệm trước bất kỳ lần chạy tiếp theo.
