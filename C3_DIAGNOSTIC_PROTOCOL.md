# C3 · Giao thức chẩn đoán đã khóa trước fit

Nghiên cứu hậu nghiệm trên benchmark tổng hợp đã có kết quả test lịch sử. Chỉ đọc bản ghi train và validation của mỗi seed theo split_indices.csv gốc, kiểm SHA-256 tệp nguồn theo byte. Không đọc nhãn hoặc xác suất test để phân tích. Không tối ưu hoặc thêm cấu hình sau khi thấy validation.

## Thiết kế

- Seed 42, 43, 44. Mỗi seed dùng 48.000 train và 16.000 validation, giữ thứ tự. Địa lý TP.HCM và exit hồi cứu cùng 26 trường Full theo schema C2, cùng ma trận cho hai tác vụ. LR và HGB. Tuổi ≥ 50 dùng 14 trường B2. Số dư ≥ trung vị Raw train từng seed dùng 12 trường B3.3. Hai nhánh sau chỉ HGB, không ghép churn.
- Full và sáu lần bỏ một nhóm trên phần giao schema. G1 tên và địa chỉ gồm token. G2 age, gender, married, occupation. G3 balance và monthly_ir. G4 credit_sco và risk_score. G5 created_date, last_active_date, last_transaction_month. G6 nums_card, nums_service, active_member và tenure_ye (thời gian gắn bó, xếp vào quan hệ sản phẩm). Các điểm và phân đoạn có công thức sinh CSV chưa rõ ngoài nhóm chỉ định giữ như baseline, kể cả engagement_score. Không suy diễn quan hệ từ tên cột.
- Bỏ cả hậu duệ đã biết theo protocol.release_features. G3 bỏ balance_income_ratio. G4 bỏ risk_credit_ratio và customer_value_score. G6 bỏ customer_value_score. Trường không thuộc schema không được thêm. Không ablate nhóm rỗng. File locked_protocol.json ghi đủ từng khóa và thứ tự cột.
- Full như protocol.py với sigma 0,01, seed-and-field theo vị trí cột và dòng gốc, dùng dòng đệm trống ngoài phạm vi. Tách nhãn, tên và trường cấm theo schema trước phép biến đổi, dùng hằng kỹ thuật khi hàm yêu cầu. Token 128 bit theo seed và vị trí gốc, cấp trên train theo thứ tự CSV. Mã hóa khi áp dụng cho khóa mới bằng phần tiếp theo của cùng luồng, không cập nhật fit hay nhóm tần suất. Với hai nhánh phụ dừng nếu địa chỉ chưa gặp. Lấy lát cột từ cùng Full cho ablation sau khi đã loại toàn bộ hậu duệ. Kiểm bất biến khi đổi nguồn đích và khi xóa nhóm.
- Chỉ dùng lại artifact đúng schema, nguồn, split, tham số và biến đổi train-only. Xác suất Full lịch sử của nhánh chính dùng từ điển toàn CSV, không chứng minh trùng mã theo train, không có bộ biến đổi đã lưu để đối chiếu. Dựng Full chẩn đoán riêng. B2 tuổi chỉ dùng lại khi bộ biến đổi cũ cho cùng xác suất validation trên biểu diễn C3 (sai số tuyệt đối ≤ 10⁻¹²), kiểm tra nhãn, thứ tự và khóa. Nếu khác do thứ tự cấp token toàn CSV thì fit baseline train-only. B3.3 số dư dùng lại Full chính và Full bỏ monthly_ir (G3) sau đối chiếu đúng xác suất, schema, ngưỡng và SHA-256. Không dùng model không rõ nguồn.

## Chỉ số và cách đọc

Dùng evaluation.make_model nguyên bản, fit xử lý số, mode, grouping, encoder và mô hình chỉ trên train. LR LBFGS C=1 tối đa 1.000 vòng, HGB 150 vòng, 15 lá, learning rate 0,08 và L2=1, không early stopping. Một luồng mỗi fit, CPU. Chọn ngưỡng theo evaluation.choose_threshold trên validation (BA cao nhất trên ROC và 0,5, hòa theo isclose ưu tiên gần 0,5 rồi nhỏ hơn). Chỉ số phụ thuộc ngưỡng có thể lạc quan.

ROC-AUC chính. AP, BA, F1, recall, precision, Brier, log loss, FP, FN phụ. Mỗi hiệu là bỏ nhóm trừ Full cùng seed, tác vụ và mô hình. Trung bình, SD mẫu ba seed. Chỉ xét Pareto mô tả theo từng mô hình trên cặp địa lý thấp và churn cao, có ít nhất một chiều tốt hơn và không kém chiều kia. Không đặt biên, không gộp trọng số, không kiểm định.

Chẩn đoán token theo từng trường. So nhóm bằng nhau, tỷ lệ dòng thuộc khóa lặp và khóa phân biệt lặp, độ phủ theo dòng và theo khóa, tra giới từ tên như B1 và địa lý từ địa chỉ bằng mode train (hòa chọn 0). Đối chiếu sau grouping thật của LR và HGB. Bỏ qua mã chưa gặp khi tính đúng có điều kiện, ghi mẫu số. Chỉ lưu tổng hợp. Kiểm tra ngày và trạng thái trên train. Không xác định danh tính hoặc đảo token.

## Ngân sách và dừng

Tối đa 84 + 42 = 126 cấu hình kể cả dùng lại. Mỗi khóa chỉ thử fit một lần. Không GPU, Transformer, test, V2 hoặc thay đổi kết quả lịch sử. Dừng toàn bộ nếu khóa chung hoặc dấu vân tay sai. Dừng nhánh bị ảnh hưởng nếu sai split, nhãn, schema, nguồn, rò nhãn trực tiếp, lớp thiếu, xác suất không hợp lệ, lỗi solver hay ConvergenceWarning. Lưu lỗi, không thay tham số hoặc bù cấu hình. Chỉ tiếp tục các nhánh độc lập. Lỗi kỹ thuật trước fit có thể sửa ngoài giao thức, ghi nhật ký. Không tính hiệu khi thiếu Full.
