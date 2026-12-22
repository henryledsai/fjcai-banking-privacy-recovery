from c4_reports import *
report(5,f"""
## Phạm vi chứng cứ

Đã đọc bản thảo FJCAI 2027, hướng dẫn dự án, hồ sơ tái dựng, C1–C2 và C3. Đối chiếu manifest, mã, bản ghi, phiên bản thư viện, ma trận đặc trưng và ngưỡng đã lưu. Số liệu so sánh dùng tệp máy đọc, không dùng số làm tròn hoặc Raw test.

| Mốc kiểm tra | Giá trị |
|---|---|
| SHA-256 khóa C3 khớp yêu cầu | `{c3hash}` |
| SHA-256 [khóa C4](../protocol/locked_protocol.json) | `{sha(P4/'locked_protocol.json')}` |
| Khóa C4 theo UTC | {ck['timestamp_utc']} |
| Lượt mới đầu tiên theo UTC | {cv.start_utc.min()} |
| Dữ liệu tổng hợp 80.000 × 26 | `{sha(pr.DATASET)}` |
| Phân hoạch đã khóa | `{sha(S)}` |

[Kiểm toán](../audit/audit.json) · [Nguồn trước và sau](../audit/source_integrity.csv) · [Hội tụ](../audit/convergence.csv). Mỗi dấu vân tay cấu hình gắn với mô hình, seed, tác vụ, danh sách trường, khóa và mã. Tham số chi tiết mới áp dụng cho V2. Chỉ số cột danh mục của mô hình cũ theo schema tương ứng. Không thay bất kỳ bản ghi lịch sử nào.

## Quy trình kiểm tra

1. Chỉ nạp dòng train và validation theo split đã kiểm tra. Mỗi seed có 48.000 và 16.000 dòng rời nhau. Đối chiếu số ca dương theo nhãn và cả 36 bản ghi C3 với kết quả từng lượt, hội tụ và thứ tự trường. C3 chỉ lưu tổng hợp ở nhánh chính, nên xác minh bằng mã, nguồn cố định, khóa, schema và bản ghi. Không có xác suất cũ để kiểm lại từng dự đoán. Không fit lại.
2. Kiểm tra 3.840.000 ô phát hành qua ba seed, so schema với phép chiếu của C3, thay độc lập nguồn cấm và tính lại công thức. Kiểm tra [chính sách](../data/feature_release_matrix.csv). Không dùng bảng tuổi hoặc số dư làm đối chứng.
3. LR và HGB dùng nguyên evaluation.make_model với một luồng CPU. Học trung vị, chuẩn hóa và mã hóa danh mục trên train. LR one-hot, HGB ordinal. Kiểm tra tên cột học và trung vị với train từng seed. Sáu LR hội tụ sau {int(cv[cv.model=='LR'].n_iter.min())}–{int(cv[cv.model=='LR'].n_iter.max())} vòng, sáu HGB chạy đủ 150 vòng theo cấu hình. Không tăng trần. Tổng thời gian fit {cv.fit_seconds.sum():.2f} giây, không tính kiểm tra và ghi tệp.
4. Lưu riêng 12 pipeline và 12 tệp xác suất validation trong workspace. Kiểm SHA-256, nạp lại pipeline, kiểm xác suất theo row_index, nhãn và ngưỡng, đối chiếu chỉ số. Kiểm các hiệu trong seed, tương tác hai cách và SD mẫu. Không đóng gói mô hình, xác suất hoặc dòng cá nhân. Hồ sơ có đủ số liệu để tính lại các đối chiếu tổng hợp.
5. Không chạy Transformer, CUDA, chấm test, thêm giả thuyết xác nhận hoặc thay CI cũ. Không dùng tổng có trọng số và không quy đổi AUC thành tỷ lệ người được bảo vệ.

## Độ tin cậy và giới hạn

- C3 dùng lại validation để chọn hướng A. Test lịch sử đã được xem từ trước. C4 tiếp tục cùng phân hoạch. Các train giao nhau 28.844–28.869 dòng, validation giao nhau 3.167–3.234 dòng. Một dòng có thể là train ở seed này và validation ở seed khác. Ba seed không phải ba mẫu độc lập.
- Chọn và báo lỗi tại ngưỡng trên cùng validation có thể lạc quan. Các phép phân rã mô tả không xác định hiệu ứng nhân quả. Chưa có chi phí hay biên tương đương nghiệp vụ. SD không phải khoảng tin cậy.
- Dữ liệu tổng hợp thiếu mã sinh và mốc chốt thông tin. Sáu biến nguồn chưa xác minh và biến thời gian có thể giữ thông tin gián tiếp hoặc dùng trạng thái sau biến cố. Churn là phân loại hồi cứu. Không có bằng chứng chuyển sang dự báo tương lai hay ngân hàng thật.
- Không có bảo đảm riêng tư hình thức. H3 giới hạn ở hai khóa không phát hành. Chỉ đo trực tiếp địa lý và churn. Chưa xác nhận bảo vệ cả sáu thuộc tính hoặc sẵn sàng sản xuất.
""")
report(6,"""
**Chưa triển khai C5.** Nên giữ Candidate A làm ứng viên để xét xác nhận nếu có dữ liệu và tiêu chí phù hợp. Không công nhận V2 tốt hơn V1 ở giai đoạn này.

## Điều kiện để xác nhận

1. Xác định bên nhận và mục đích hồi cứu. Kiểm tra quyền sử dụng, thời điểm sẵn có, định nghĩa địa lý và churn, nguồn của các phân đoạn, hoạt động và điểm tổng hợp. Xác định có cần nối bản ghi hay không. Nếu thay đổi mục đích, đánh giá lại chính sách từ đầu.
2. Chọn tập mới chưa quan sát, không trùng khách hàng với tập phát triển. Ưu tiên nguồn độc lập có quy trình tạo được mô tả. Một mẫu khác của cùng bộ sinh chỉ kiểm tra được phạm vi bộ sinh đó. Muốn kết luận cho ngân hàng thật cần thẩm định trên dữ liệu phù hợp, được phép sử dụng. Kiểm tra phân phối và cách ghi nhãn trước khi khóa.
3. Đăng ký trước mô hình, mẫu, cỡ mẫu, độ chính xác cần đạt, tiêu chí dừng và cách xử lý thiếu. Thống nhất với nghiệp vụ chi phí FP, FN, ưu tiên recall, mức giảm suy luận có giá trị và biên mất hữu dụng. Không đặt ngưỡng dựa trên kết quả đã thấy.
4. So Full V1 với A trên cùng mẫu theo từng mô hình. Vì C3 không có pipeline Full chính đã lưu, cần phê duyệt ngân sách dựng cặp mô hình phát triển tương thích và lưu cả hai vế trước khi mở dữ liệu xác nhận. Cùng nguồn, thứ tự và chính sách cho khóa mới. Chỉ học biến đổi trên train. Chọn và khóa ngưỡng trên phần phát triển, không chọn trên tập xác nhận.
5. Ưu tiên ΔAUC địa lý và churn. Báo AP, PR-AUC, Brier, log loss, calibration, recall, BA, F1 và bốn số đếm. Ghi nhận thay đổi quyết định trên cặp dòng thật khi có xác suất hai vế. Đăng ký phương pháp bất định ghép cặp theo khách hàng, phân cụm khi có quan sát lặp, cách xử lý đa so sánh và phụ thuộc giữa mô hình. Đo riêng bất định do lấy mẫu và do fit. Kiểm tra trường bị cấm, không báo độ đúng tra tên khi không có khóa.
6. Dừng nếu có giao mẫu, rò nhãn, sai schema, nguồn không kiểm chứng, lỗi biến đổi hoặc hội tụ. Báo cả kết quả bất lợi. Không dùng tập xác nhận để chọn lại biến. Nếu chuyển sang dự báo tương lai phải xác định ngày cắt, cửa sổ quan sát và thời hạn churn, sau đó mới đánh giá theo thời gian.

## Khi chưa có dữ liệu độc lập

Giữ C4 ở mức thăm dò và dùng cho chương thực nghiệm với giới hạn công khai. Có thể đề xuất một vòng kiểm tra độ bền được phê duyệt riêng, chẳng hạn đánh giá lồng nhau trong tập phát triển, toàn bộ tiền xử lý và lựa chọn ngưỡng nằm trong nếp trong, nếp ngoài dùng để đánh giá. Do hướng A đã hình thành sau khi quan sát benchmark, quy trình này không xóa được thiên lệch lựa chọn trước đó. Đổi seed hoặc dùng lại test cũ không tạo xác nhận độc lập. Nếu không đủ nguồn lực, khóa hồ sơ C4 và hoãn tuyên bố xác nhận.

## Về Candidate B

Không đề nghị mở B lúc này. Nếu có yêu cầu giữ nhóm tuổi và chứng cứ A không đáp ứng tiêu chí đã khóa, cần một đề bài và phê duyệt riêng. Việc tiết lộ nhóm tuổi có chi phí riêng tư trực tiếp cần được cân nhắc.
""")
for path in guides:
 s=read(path)
 if '## C4 ·' in s:continue
 assert sha(path)==js(A4/'before.json')[path.name]
 root=O.as_posix()
 note=f"""## C4 · Đã hoàn thành validation Candidate A

[Candidate A]({root}/reports/{files[2]}) là nhánh thử nghiệm riêng gồm 20 trường thay cho 26 của Full C3. Loại đồng thời G1 và G2 theo mục đích churn hồi cứu. [Kiểm toán]({root}/reports/{files[5]}) ghi 36 kết quả tái sử dụng và 12 fit CPU mới, tách khỏi 126 cấu hình C3 và 360 tổ hợp chính. Giữ nguyên tám mô-đun và V1.

AUC địa lý validation giảm trung bình 0,048571 với LR và 0,050151 với HGB. AUC churn giảm tương ứng 0,000101 và 0,000241. [Thay đổi lỗi và ngưỡng]({root}/reports/{files[3]}) cần được xét cùng AUC. Chưa xác nhận tương đương hay sẵn sàng vận hành. Không triển khai B hoặc C. [C5]({root}/reports/{files[6]}) chỉ là kế hoạch, dừng để đánh giá.

"""
 s=s.replace('## C3 ·',note+'## C3 ·',1).replace('chờ phê duyệt. Không triển khai V2 hoặc C4–C6.', 'là hồ sơ đề xuất trước C4. Chỉ A được duyệt để chẩn đoán validation.').replace('**Dừng sau C3.** Chờ đánh giá trước C4.','**Dừng sau C4.** Chờ đánh giá trước C5.')
 path.write_text(s,encoding='utf8')
(O/'REVIEW.md').write_text("""# Hồ sơ C4

Đọc [kết quả](reports/C4_CANDIDATE_A_VALIDATION_REPORT.md), [chi phí lỗi](reports/C4_PRIVACY_UTILITY_COMPARISON.md) và [kiểm toán](reports/C4_SCIENTIFIC_AUDIT_REPORT.md). C4 dùng lại validation. Không có kết quả test mới.

Trong bảng paired_comparisons, mỗi chỉ số là vế trái trừ vế phải. Trong interaction_effects, chỉ số là tương tác. Các cột delta của validation_metrics_48 so với Full. G1 và G2 chỉ nhóm đã bỏ. Các cột privacy và utility là hai ROC-AUC riêng.

Trong ZIP, SHA256SUMS bao phủ mọi thành phần khác. audit/manifest.json ghi dấu vân tay workspace kể cả mô hình và xác suất chỉ lưu cục bộ. Cờ packaged cho biết tệp nào có trong ZIP. Các đường dẫn nguồn lịch sử chỉ dùng để truy vết trong workspace.
""",encoding='utf8')
