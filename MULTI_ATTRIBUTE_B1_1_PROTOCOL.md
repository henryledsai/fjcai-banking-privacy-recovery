# B1.1 · Giao thức khóa trước khi fit

**Phạm vi** · Pilot khám phá trên dữ liệu tổng hợp, chỉ validation. Không thay đổi tám mô-đun. Giữ [bằng chứng B1](MULTI_ATTRIBUTE_B1_AUDIT.md). Không chạy B2, Transformer hay nạp embedding. Dấu SHA-256 của giao thức được lưu trước khi fit.

## A · Rủi ro do proxy xác định

Tái tạo 15 trường B1 bằng [pilot_b.features](optionB/pilot_b.py). Kiểm tra quan hệ tên → giới tính trong train. Đo độ phủ và số sai trên validation bằng ánh xạ train cho Raw và Full. Chỉ fit phần tiền xử lý gốc của [LR/HGB](evaluation.py) trên train. Đếm riêng tên đã thấy dưới 20 lần, chưa thấy và nhóm mã hóa thực tế. Không huấn luyện bộ phân loại nhánh A, không tối ưu tra cứu.

## B · Suy luận có kiểm soát

- Hai nhãn nhị phân tách biệt, gender_female = 1 nếu female, 0 nếu male và age_ge50 = 1 nếu tuổi ≥ 50. Giữ mốc khám phá đã chọn sau khi xem phân phối tuổi. Bên nhận biết chính sách, có train gắn nhãn và validation cùng phân phối, không nhận bảng ánh xạ token.
- Ghim CSV theo DATA_SHA256, dùng nguyên split_indices.csv của final_reconstruction (đối chiếu verified_run và make_split). Seed 42/43/44 phân tầng địa lý × churn, mỗi seed 48.000 train, 16.000 validation, 16.000 test. Chỉ kiểm tra cấu trúc test và tính nhất quán biến đổi toàn bảng, không dự đoán hay đánh giá test. Chỉ train được dùng để sàng lọc biến.
- Bỏ gender, age và full_name **trước** release_features, giữ chỉ số vị trí gốc của DIRECT và NOISE, sigma = 0,01. Loại origin_province, exit, khóa và digest theo pipeline. Raw giữ địa chỉ, Full thay bằng token. Không đưa index vào học. B1 có tên hoặc token tên, địa lý dùng 26 giá trị V2 có cả tuổi và giới tính. Cấm dùng lại biểu diễn địa lý.
- Chốt chung theo thứ tự cho hai nhãn và hai điều kiện gồm **credit_sco, occupation, balance, monthly_ir, address, tenure_ye, married, nums_card, nums_service, active_member, last_active_date, last_transaction_month, created_date, balance_income_ratio**. Tỷ số tính sau biến đổi. Giữ liên hệ thống kê nếu không chứng minh được sao chép nhãn. Tiếp tục loại toàn bộ biến tổng hợp chưa rõ nguồn đã loại ở B1.
- Trước mọi fit phân loại, kiểm tra schema, nguồn biến, dãy chỉ số, khớp chính xác B1 trừ tên, đổi riêng từng nhãn và kiểm tra nhóm giá trị lặp trong train cho mỗi trường. Dừng khi có phụ thuộc nhãn trực tiếp hoặc proxy xác định có độ phủ lặp đáng kể chưa giải quyết. Giá trị liên tục đơn nhất không đủ chứng minh proxy. Không tự sửa danh sách theo kết quả.
- 24 fit = 2 nhãn × 2 điều kiện × 2 mô hình × 3 seed. Giữ nguyên make_model, fit pipeline chỉ trên train. LR C=1, LBFGS, tối đa 1.000 vòng. HGB 150 vòng, learning rate 0,08, 15 lá, L2=1, không dừng sớm. Một luồng, dừng nếu không hội tụ. Không điều chỉnh theo B1.
- ROC-AUC chính. Tính AP, PR-AUC hình thang, độ lệch chuẩn xác suất (ddof=0), ngưỡng, accuracy, precision, recall, F1, balanced accuracy và tỷ lệ dự đoán dương. Tối đa balanced accuracy trên validation theo choose_threshold, hòa ưu tiên gần 0,5 rồi nhỏ hơn, dương khi p ≥ ngưỡng. Các số phụ thuộc ngưỡng chỉ dùng chẩn đoán trên cùng validation.
- Báo trung bình và SD mẫu (ddof=1) của ba seed, hiệu Full − Raw ghép theo seed. Đối chiếu mô tả với 24 dòng B1 cloud theo khóa nhãn, mô hình, seed, điều kiện. Không suy luận nhân quả hoặc coi các seed độc lập. Không công bố kết quả test.
