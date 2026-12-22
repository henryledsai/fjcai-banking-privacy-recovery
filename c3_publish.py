from c3_reports import *
candidates=[
dict(candidate='A',strategy='Purpose-based minimization',fields='full_name,address,age,gender,married,occupation',modules='2,3,6,7,8',retained='financial, credit, products, dates, remaining CSV scores',evidence='G1 lookup + G2 geographic changes',utility='Combined effect unknown. Check AP, FP and FN.',privacy='Remove name/address equality and direct G2 inputs. Residual proxies remain.',budget_fits=12,stop='schema mismatch, leakage, missing provenance, convergence, utility guardrail',status='proposal only'),
dict(candidate='B',strategy='Controlled generalization',fields='full_name,address,age,gender,married,occupation',modules='2,3,6,7,8',retained='A plus train-derived age bands, if age use justified',evidence='G2 change is joint, age contribution unresolved',utility='May retain predictive information. Check sensitivity and fairness.',privacy='Age band reveals membership and may retain geographic signal.',budget_fits=12,stop='no documented need, sparse bins, leakage, convergence, utility guardrail',status='conditional proposal only')]
save(D/'candidate_comparison.csv',candidates)
report(4,"""
## Quyết định đề xuất

Ưu tiên đánh giá ứng viên A khi có phê duyệt. Chỉ xét B nếu có lý do cụ thể cần tuổi theo nhóm. Không triển khai ở C3. [Bảng ứng viên](../data/candidate_comparison.csv) không chứa điểm dự báo giả định.

## A · Tối thiểu hóa theo mục đích

**Vấn đề và căn cứ.** Không có nhu cầu nối dòng cho mục đích đã nêu. B1 và C3 cho thấy kênh tra giới qua tên có độ phủ rất cao. G1 không có lợi thế giữ token về trung bình AUC churn. Bỏ G2 giảm AUC địa lý 0,048825–0,051091, đồng thời giảm AUC churn trung bình 0,000323–0,000460. C1 cho thấy phải xét thêm sai số ở ngưỡng. C2 cho thấy xóa tên và địa chỉ riêng chưa loại hết tín hiệu.

**Thay đổi dự kiến.** Mô-đun 2 dùng danh sách trường cho phép, không phát full_name, address, age, gender, married, occupation. Mô-đun 3 không tạo token của trường đã loại. Mô-đun 6 kiểm phụ thuộc và loại mọi hậu duệ đã xác nhận. Mô-đun 7 và 8 ghi FP/FN, AP, AUC và biên quyết định. Duy trì kiểm tra đầu vào, chính sách khóa và nhiễu gốc. Giữ tài chính, tín dụng, sản phẩm, thời gian và các trường còn lại để cô lập đối chứng, không mặc nhiên xác nhận chúng cần cho sản xuất.

**Giả thuyết.** Mất liên kết trực tiếp theo hai token và giảm tín hiệu địa lý. Có thể mất utility hoặc đổi chi phí lỗi khi kết hợp. Chưa được cộng hai hiệu riêng. Các điểm tổng hợp chưa rõ nguồn vẫn có thể mang thông tin. Không tuyên bố bảo vệ giới hoặc tuổi nếu chưa đo riêng theo schema hợp lệ.

**Chi phí và dừng.** Tối đa 12 fit CPU cho hai tác vụ, hai mô hình và ba seed ngoài baseline dùng chung. Dừng nếu không xác nhận được schema, hậu duệ, thời điểm sẵn có, hội tụ hay ràng buộc tiện ích được duyệt. Không đưa vào vận hành nếu chưa giải thích trường có nguy cơ hậu nghiệm.

## B · Khái quát hóa có kiểm soát

**Vấn đề và căn cứ.** G2 bị loại đồng thời nên chưa biết có thể giữ một phần thông tin tuổi nào hữu ích cho churn. Đây là giả thuyết có điều kiện, chưa có bằng chứng tuổi riêng là thiết yếu.

**Thiết kế.** Trên nền A, chỉ khi có mục đích rõ ràng mới bổ sung một trường khoảng tuổi thay cho tuổi chính xác. Mô-đun 2 xác định chính sách và tiếp tục không phát năm trường còn lại, mô-đun 3 giữ như A. Mô-đun 6 lấy hai ngưỡng tam phân vị từ train từng seed, đóng băng trước validation, mở hai biên ngoài và không giữ tuổi số. Mô-đun 7 và 8 kiểm số lượng theo nhóm, thay đổi AUC, lỗi và nguy cơ lộ nhãn qua biên nhóm. Không áp dụng trường này cho đánh giá suy luận tuổi B2.

**Đánh đổi.** Có thể giữ một phần utility nhưng tiết lộ trực tiếp nhóm tuổi và giữ proxy địa lý. Không gán ý nghĩa an toàn cho một khoảng. So với A và Full trên cùng dòng, tối đa 12 fit CPU bổ sung. Dừng nếu thiếu căn cứ sử dụng, ngưỡng trùng, có nhóm thưa theo quy tắc đã phê duyệt, để lộ nhãn bị cấm, sai schema, không hội tụ hoặc vi phạm ràng buộc utility.

## Vì sao chưa đề xuất C

G3 cho thấy liên hệ mạnh với tuổi và số dư, nhưng ảnh hưởng đến churn và gồm cả trường dẫn xuất ở nhánh chính. C3 chưa cô lập biến, độ nhạy theo mức nhiễu hoặc ràng buộc miền giá trị. Không có căn cứ chọn cường độ nhiễu theo trường hay tăng nhiễu đồng loạt. Cần thêm bằng chứng về nguồn và đơn vị trước khi cân nhắc.
""")
report(5,f"""
## Phạm vi và khóa

A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation giữ tám mô-đun. C3 là chẩn đoán hậu nghiệm, tách khỏi 360 tổ hợp chính và 12 ablation. [Giao thức](../C3_DIAGNOSTIC_PROTOCOL.md) và [khóa máy đọc](../locked_protocol.json) lập lúc {lock['locked_utc']}. SHA-256 của khóa là `{sha(Q/'locked_protocol.json')}`. Thời điểm bắt đầu đầu tiên {rd(A/'convergence.csv').start.min()}.

Đọc trực tiếp DOCX, mã và giao thức V2 tái dựng, B2, B3.2 và B3.3. Đối chiếu schema B4 với bảng ánh xạ C1–C2 và khóa gốc. C1–C2 và B4 chỉ cung cấp bối cảnh lịch sử và kiểm tra nguồn. Kết quả test đã được quan sát trong các giai đoạn cũ. Không dùng test để chọn giải pháp C3. Không đánh giá hàm băm, không đảo token và không thu thập danh tính.

## Phân hoạch và tái sử dụng

- Dữ liệu có SHA-256 `{pr.DATA_SHA256}`, split_indices.csv có SHA-256 `{sha(S)}`. Kiểm tra tệp gốc theo byte, chỉ nạp bản ghi train/validation cho mỗi seed. Dòng khác là vị trí trống khi sinh nhiễu. Cột bị cấm không được đưa vào ma trận. Giữ cùng bảng chính ở hai tác vụ. Không fit gộp train và validation.
- Giữ thuật toán token hóa 128 bit và vị trí RNG. Từ điển theo thứ tự CSV trong train, áp dụng cho validation. Khóa tên mới nhận token mới từ phần tiếp theo của cùng luồng khi áp dụng, không cập nhật tham số học. Địa chỉ validation đều đã có trong train.
- Full địa lý và churn cũ cấp token theo thứ tự toàn CSV, không có bộ biến đổi đã lưu để xác nhận cùng mã train-only. Do đó 12 baseline chính fit riêng. Ba mô hình B2 đã kiểm hash và thứ tự nhãn nhưng xác suất khi đưa biểu diễn C3 vào mô hình cũ không khớp trong dung sai 10⁻¹². Khác thứ tự cấp token là lý do nghi ngờ, chưa chứng minh nguyên nhân duy nhất. Không dùng lại xác suất này. Fit ba Full tuổi theo cùng thuật toán, cùng schema. Trong [đối chiếu sau fit](../audit/baseline_alignment.csv), sai lệch xác suất lớn nhất mỗi seed khi áp mô hình tuổi cũ cho token mới là 0,19975–0,202864. Sau fit riêng, AUC và ngưỡng tuổi trùng B2 cả ba seed. So với Full validation tái dựng, chênh AUC tuyệt đối tối đa của địa lý dưới 0,00000069 và churn dưới 0,00000143. Không ghép chéo xác suất hai phiên bản.
- Cả sáu HGB Full và G3 số dư B3.3 khớp mã kiểm tra mô hình, xác suất, ngưỡng, nhãn, thứ tự, schema, trung vị và dự đoán validation bằng mô hình đã khóa. Tái sử dụng cả sáu, không fit lại. Tổng 120 fit mới, 6 lượt tái sử dụng, 84 chính và 42 bổ sung. Không cấu hình ngoài khóa.
- [Hội tụ](../audit/convergence.csv) ghi LR 70–143 vòng, HGB 150 vòng theo cấu hình không dừng sớm. Không có ConvergenceWarning. Tổng thời lượng các bước xử lý cấu hình khoảng 125 giây trên CPU, không tính toàn bộ khâu chuẩn bị. Không chạy Transformer, CUDA hay tạo embedding.

## Kết quả kiểm tra

[Kiểm tra đầu vào](../audit/leakage_checks.csv) ghi theo cấu hình. Kiểm tra lại phép đổi nguồn đích, đảo giá trị nhóm bị loại và so chính xác các cột còn lại với Full. Thử bất biến ở bảng chung áp dụng cho cả hai mô hình và tác vụ chính. [Rà soát train](../audit/train_proxy_checks.csv) kiểm tra sao chép nhãn trực tiếp và nhóm giá trị trùng. Không phát hiện cột sao chép nhãn đang dự báo. Cột gần duy nhất không cho phép loại trừ proxy, quan hệ ẩn hoặc rò rỉ thời gian. Tra giới theo tên là chẩn đoán riêng, không đưa tên vào schema tuổi và số dư.

Cả 126 cấu hình có ROC-AUC, AP, BA, F1, recall, precision, Brier, log loss, FP và FN. Ngưỡng chọn trên validation theo evaluation.choose_threshold. Các chỉ số phụ thuộc ngưỡng có thể lạc quan. Các chỉ số trong hồ sơ là thống kê đã lưu tại thời điểm tính. Không đóng gói xác suất từng dòng. [Bảng kiểm toán](../audit/audit.json) và [dấu vân tay](../audit/source_integrity.csv) ghi phạm vi đối chiếu.

## Giới hạn

- Benchmark tổng hợp không có mã sinh, từ điển đầy đủ hoặc mốc dự báo. Không suy ra hiệu quả trên ngân hàng thật. Cách sinh nhiễu theo trường thuộc giả định tái dựng.
- [Giao tập](../audit/overlap.csv) cho thấy 28.844–28.869 dòng chung giữa các train, 3.167–3.234 giữa các validation và 9.556–9.620 khi so train với validation khác seed. B4 ghi test từng đôi giao 3.205, 3.202 và 3.218 dòng. Đổi seed không tạo bằng chứng độc lập. Không ước lượng CI mới hoặc kiểm định giả thuyết.
- Nhiều đối chứng thăm dò trên cùng validation làm tăng rủi ro chọn theo nhiễu. Tương quan, cơ chế thay thế và hậu duệ chung khiến hiệu bỏ nhóm phụ thuộc phần còn lại. Không quy nhân quả hoặc cộng hiệu.
- Không ghép tuổi hay số dư với churn. Không đặt biên tương đương, không định nghĩa điểm riêng tư chung. Không coi AUC gần 0,5 hoặc không phát hiện rò nhãn trực tiếp là bảo đảm an toàn.
""")
report(6,"""
**Đề xuất chờ phê duyệt. C3 dừng ở chẩn đoán.**

## C4 · Đánh giá có kiểm soát

1. Xác nhận mục đích hồi cứu, nhu cầu nối dòng, nguồn và thời điểm hình thành các điểm, mã và biến hoạt động. Định trước chi phí FP/FN, mức giảm tiện ích tối đa và mức giảm suy luận có giá trị. Nếu chưa có căn cứ, giới hạn báo cáo ở mô tả.
2. Khóa trước đối chứng Full C3 và ứng viên A. Chỉ thêm B nếu có lý do sử dụng tuổi trước khi xem kết quả mới. Không thêm nhiệm vụ, mô hình hoặc thay tham số sau khi xem validation. So A với Full, B với A và Full nếu được phê duyệt. Mỗi cấu hình dùng cùng schema cho địa lý và churn. Kiểm tra loại hậu duệ, token, khóa, dấu vân tay, lớp, thứ tự, tỷ lệ thiếu và thời gian.
3. LR và HGB, ba seed cũ, train-only, validation riêng. Dùng lại Full nếu phù hợp với mục tiêu so sánh và nguồn đã xác minh. 12 khóa mỗi nhánh, tổng tối đa 36 kể cả Full. Không dùng test lịch sử làm căn cứ chọn. Không gán tiện ích churn cho schema khác. Ghi thời gian CPU và kiểm tra cảnh báo như C3.
4. Chỉ số chính là hai ΔAUC có dấu, báo cả AUC tuyệt đối. Phụ gồm AP, Brier, log loss, BA, F1, precision, recall, FP và FN. Giữ từng seed, SD mẫu, Pareto riêng theo mô hình và báo cả trường hợp bất lợi. Phân biệt điểm cắt validation với chi phí vận hành. Kiểm tra sự tồn tại của kênh liên kết tên/địa chỉ, tránh diễn giải cột đã loại là độ đúng bằng 0.
5. Dừng nhánh khi sai phân hoạch, rò nhãn, sai nguồn hoặc không hội tụ. Nếu vượt chi phí đã khóa, không chuyển tiếp. Đóng băng phương án trước xác nhận, kể cả quyết định không chọn ứng viên. Không dùng xác suất test để chỉnh tham số.

## C5 · Xác nhận độc lập nếu có dữ liệu

Cần mẫu mới chưa xem, nguồn và định nghĩa trường tương thích, không trùng khách hàng hoặc khóa liên kết với tập phát triển. Kiểm tra dịch chuyển phân phối, quyền sử dụng, tiêu chí loại, số quan sát cần thiết và biên thực tiễn trước mở nhãn. Nếu chuyển sang dự báo tương lai phải định nghĩa thời điểm cắt, khoảng quan sát và cửa sổ churn, phân chia theo thời gian và thẩm định riêng. C3 chỉ hỗ trợ phân loại hồi cứu.

Đăng ký trước số lần lấy mẫu lại và cách đo bất định nếu cần. Dùng cùng chỉ số lấy mẫu cho hai tác vụ và hai điều kiện, bảo toàn cụm khách hàng, xem xét phụ thuộc theo seed và hiệu chỉnh họ so sánh đã định. Không sinh lại CI lịch sử. Đánh giá một lần theo cấu hình khóa, báo cả thất bại. Khi thiếu dữ liệu độc lập, giữ mức bằng chứng khám phá và công bố rõ giới hạn. Không gọi lần chia mới của cùng CSV là xác nhận độc lập.
""")
for path in [P('PROJECT_SCOPE.md'),P('THESIS_ROADMAP.md')]:
 s=read(path)
 if '## C3 ·' in s:continue
 assert sha(path)==js(A/'before.json')[path.name]
 root=Q.as_posix()
 heading=f"""## C3 · Chẩn đoán validation đã hoàn thành

[Kiểm toán C3]({root}/reports/{files[5]}) xác nhận 126 cấu hình gồm 120 fit mới và 6 lượt dùng lại từ B3.3. Chỉ train và validation, tách khỏi B4. [Bỏ từng nhóm]({root}/reports/{files[1]}) cho thấy G2 giảm AUC địa lý trung bình 0,048825 với LR và 0,051091 với HGB, đi cùng giảm AUC churn 0,000323 và 0,000460. Chưa có biên chấp nhận.

[Đề xuất V2]({root}/reports/{files[4]}) và [kế hoạch C4–C5]({root}/reports/{files[6]}) chờ phê duyệt. Không triển khai V2 hoặc C4–C6. Giữ tám mô-đun, pipeline gốc và kết quả lịch sử.

## C1–C2 · Đã hoàn thành"""
 s=s.replace('## C1–C2 · Đã hoàn thành, dừng chờ đánh giá',heading).replace('[C3](runs/privacy_utility_c1_c2/reports/C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL.md) chỉ là đề xuất, chưa được triển khai.','[Đề xuất C3 ban đầu](runs/privacy_utility_c1_c2/reports/C3_DIAGNOSTIC_AND_IMPROVEMENT_PROPOSAL.md) được giữ làm căn cứ.').replace('C3 mới là đề xuất.','C3 đã hoàn tất chẩn đoán validation.').replace('**Dừng sau C1–C2.** Chờ đánh giá, chưa triển khai C3–C5.','**Dừng sau C3.** Chờ đánh giá trước C4.')
 path.write_text(s,encoding='utf8')

