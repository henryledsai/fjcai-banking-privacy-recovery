from c6_reports import *
px=table('c53_proxy_summary')
write('RESIDUAL_PRIVACY_FINAL_REPORT','Rủi ro còn lại và điều kiện so sánh',f"""
## A khi nguồn đích bị ẩn

{tab(pm,'task method metric mean std lo hi')}

![Suy luận](../figures/06.png)

Cột lo và hi là CI biên 95% có điều kiện. Bốn nhiệm vụ nhị phân dùng AUC. Macro F1 đo hai nhiệm vụ đa lớp. Với giới, cả hai khoảng chứa 0,5. Với tuổi, 0,646896 và 0,649554 cho thấy tín hiệu dù tuổi không được phát hành. Nghề có Macro F1 khoảng 0,38 so với random theo prior 0,098953. Với mã hôn nhân, LR dự đoán mã 1 trên mọi dòng, HGB khoảng 99,724%. Đối chứng random đạt 0,249753, cao hơn cả hai. Không lấy accuracy gần 66,5% làm bằng chứng phân biệt tốt. Bảng [chỉ số phụ](../data/residual_secondary.csv) và [theo lớp](../data/c53_class_summary.csv) cho phép xem phân phối và recall.

## Số dư trực tiếp trên 20 trường

{tab(direct[direct.metric.isin(['retained','mean_relative','low_high','high_low','mae','rmse','pearson'])],'metric mean lo hi',8)}

Tỷ lệ giữ nhóm 99,7456% khác với sai lệch tương đối tuyệt đối trung bình 0,7976%. Không có số dư 0 trong phần đánh giá này. Lấy cùng trung vị Raw train làm mốc cho hai vế. Thấp→cao chiếm 0,1170% và cao→thấp 0,1374% toàn mẫu. Tổng cộng 313 lần đổi trong 123.030 lượt có lặp. Nhóm 1% gần mốc nhất theo phân vị train có tỷ lệ đổi trung bình 24,23%. Không xác định đơn vị tiền tệ. Spearman mô tả khoảng 0,999956, CI phụ có cờ cảnh báo.

![Phơi lộ trực tiếp](../figures/07.png)

## Đường tín hiệu

{tab(px[(px.task=='balance')&px.fields.isin(['monthly_ir','monthly_ir_decile','customer_segment','cluster_group','digital_behavior','loyalty_level','risk_segment','engagement_score','customer_segment+digital_behavior+risk_segment+cluster_group'])],'fields coverage matched_accuracy pure_matched pure_correct',5)}

- **Phơi lộ trực tiếp** xảy ra khi bên nhận thấy chính giá trị hoặc bản nhiễu. **Suy luận có kiểm soát** dùng các cột còn lại sau chặn nguồn, như balance và tỷ số bị chặn trong nhánh 18 cột. AUC 0,934991 đo thứ hạng hai nhóm, không định lượng khả năng khôi phục số dư liên tục.
- **Rò trực tiếp** là đưa nhãn hay hậu duệ bị cấm vào learner. Phép thay nguồn và kiểm cột C5.3 không phát hiện đường này trong mã đã biết. **Proxy xác định** là khóa ánh xạ nhất quán sang nhãn như token tên trên phần khớp ở C3. C5.3 không phát hiện proxy xác định trong 2.400 kiểm tra giới hạn.
- **Liên hệ thống kê** thể hiện khi phân vị monthly_ir và phân đoạn dự đoán nhóm tốt hơn mốc ngẫu nhiên. Giá trị monthly_ir sau nhiễu không khớp nguyên giá trị giữa train và inner, nên độ đúng tra cứu đó không xác định. Trong B3.3, bỏ monthly_ir làm AUC HGB Full từ 0,896071 còn 0,866831. Chỉ quy mức chênh đó cho phép ablation cùng thiết kế. Không chuyển mức ảnh hưởng sang A.
- **Chưa xác minh nguồn gốc** áp dụng cho customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group. Chưa có mã sinh để xác định chiều phụ thuộc.

## Ma trận khả năng so sánh

[Chi tiết theo mô hình và đích](../data/comparability.csv) · [Hash từng fold](../data/fold_fingerprints.csv) · [Schema B4](../data/schemas.csv).

| Đích | B4 Full | C5.3 | Đối chiếu có thể dùng |
|---|---|---|---|
| TP.HCM | 26 | 20 | Ghép địa lý ngay trong C4 hoặc C5.2 riêng. B4 với C5.3 chỉ mô tả |
| Giới nữ | 14 | 20 | Chỉ mô tả. V1 Full 26 phát giới và token tên |
| Tuổi ≥ 50 | 14 | 20 | Chỉ mô tả. V1 Full 26 phát tuổi |
| Mã hôn nhân | 13 | 20 | Chỉ mô tả. V1 Full 26 phát mã |
| Nghề NFC | 13 | 20 | Chỉ mô tả. V1 Full 26 phát nghề |
| Nhóm số dư | 12 | 18 | Chỉ mô tả hai phép ẩn nguồn. V1 Full và A thực tế đều phát số dư nhiễu |

B4 HGB 0,896071 dựa trên 48.000 dòng train và 16.000 test từng seed, median Raw train tương ứng 30.984.223, 30.902.758 và 30.760.456,5. C5.3 HGB 0,934991 dùng 24.606 train và 8.202 ngoài mỗi fold trên phần còn lại sau loại hợp test. Khác cả tập người quan sát, đặc trưng, ngưỡng định nghĩa nhãn và bootstrap. Số liệu không ước lượng hiệu V2 − V1. Trong đối chiếu trực tiếp đòi hỏi cùng đơn vị, mục tiêu, vai trò mẫu, learner, ngưỡng và cơ chế bất định, chỉ thay chính sách được xét. Churn 20 trường không phải đối ứng cho balance 18 trường.
""")
claims=table('claims')
write('SCIENTIFIC_CLAIMS_AUDIT','Kiểm toán lập luận khoa học',f"""
[Ma trận đầy đủ](../data/claims.csv) ghi nguồn, giao thức, metric, độ hỗ trợ, giới hạn và hai cách diễn giải cho từng ID. Các hàng Unsupported và Requires external validation là mệnh đề được kiểm tra, không được dùng như kết quả đã chứng minh.

{tab(claims,'claim_id claim support allowed avoid')}

## Cảnh báo cần giữ trong luận văn

- Bản thảo và bản tái dựng khác dấu hiệu thống kê ở LR 42. 47 ô khớp không phải tỷ lệ chính xác của mô hình. Giữ cả hai nguồn trong bảng, không thay số bài báo bằng số tái dựng.
- Đối chiếu điểm và CI của C5.3 với dung sai 10⁻¹² phát hiện bảy trường hợp điểm nằm ngoài khoảng. Sáu ECE là thống kê phi tuyến dùng trị tuyệt đối, một Spearman gần biên 1. Khoảng percentile có thể lệch khỏi điểm gốc. Đây là cờ thận trọng về khoảng phụ, chưa xác nhận lỗi tính toán. Không tự sửa CI, không dùng để suy luận về độ chính xác hiệu chuẩn hoặc tương quan. Không có cảnh báo này cho AUC, Macro F1 chính hoặc tỷ lệ giữ nhóm.

{tab(table('interval_flags'),'task method metric mean lo hi',9)}

- Điểm cao nhất của một bảng có thể chịu thiên lệch chọn cực trị. Đọc cùng các kết quả còn lại, chi phí tính toán và thiết kế. Không tuyên bố mô hình tối ưu hay tính mới toàn cầu.
""")
write('THESIS_CONTRIBUTIONS','Đóng góp và mức độ phù hợp với đồ án',"""
| Loại | Đóng góp có thể trình bày | Minh chứng |
|---|---|---|
| Kế thừa | Mô hình đe dọa có giám sát, tám mô-đun, token, băm, nhiễu và churn hồi cứu | Bản thảo mục III–V |
| Tái lập | Cố định giả định, đối chiếu từng ô và công khai sai khác | [122 ô](../data/paper_122.csv) |
| Kỹ thuật | Theo dõi fingerprint, khóa ngưỡng, kiểm schema, khôi phục probe, quản lý biểu diễn | [Sổ bằng chứng](C6_RESEARCH_EVIDENCE_REGISTRY.md) |
| Phương pháp | Phân biệt nhãn phát trực tiếp với bài toán đã chặn nguồn, một trọng số bootstrap chung cho dòng lặp | [Khả năng so sánh](../data/comparability.csv) |
| Thực nghiệm | Phân tích sáu đích, sáu họ, hai pooling, đối chứng monthly_ir | [Ma trận](../data/v1_360.csv) |
| Phân tích rủi ro | Tách tín hiệu xác định từ tên, liên hệ thống kê và độ nhạy quanh median | [Rủi ro](C6_RESIDUAL_PRIVACY_FINAL_REPORT.md) |
| Candidate A | Thử nghiệm giảm sáu cột, kiểm tra cùng nhiễu và chi phí quyết định | [Đánh đổi](C6_PRIVACY_UTILITY_FINAL_REPORT.md) |
| Hướng phát triển | Kiểm chứng lineage, ngoại kiểm, phần mềm chạy cục bộ | [Phase D](PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) |

Đề tài phù hợp định hướng Khoa học dữ liệu và Trí tuệ nhân tạo ở các kỹ năng kiểm soát dữ liệu, thiết kế đối chứng, học biểu diễn, đánh giá thống kê, xây dựng phần mềm tái lập và diễn giải giới hạn. Giá trị học thuật nằm ở khả năng kiểm tra từng kết luận, kể cả kết quả bất lợi. Chưa có bộ tiêu chí chính thức của VKU để xác nhận đạt chuẩn. Không phân chia đóng góp cá nhân nếu thiếu nhật ký công việc và xác nhận nhóm.
""")
write('LIMITATIONS_AND_FUTURE_WORK','Giới hạn và câu hỏi còn mở',"""
1. Dữ liệu tổng hợp một nguồn, 5.100 tên và 16 địa chỉ. Không có mã sinh để xác minh tính đại diện, quan hệ nhân quả hay nguồn gốc sáu trường. Khóa dòng duy nhất chưa xác nhận độc lập khách hàng.
2. Ba tập test giao nhau lần lượt 3.205, 3.202, 3.218 dòng theo các cặp 42–43, 42–44, 43–44. Tập nội bộ gồm 17.427 dòng luôn thuộc train và 23.583 dòng từng làm validation. Loại test cũ không xóa tiếp xúc khi thiết kế A. Chưa có Independent Confirmation.
3. CI điều kiện giữ nguyên mô hình, ngưỡng và fold. Không đánh giá phân tán do fit lại. Không hiệu chỉnh đồng thời nhiều đích và mô hình. [Bảy khoảng phụ](../data/interval_flags.csv) cần thận trọng. Không chọn phương pháp theo test rồi gọi là xác nhận.
4. Bên nhận có dữ liệu gắn nhãn cùng nguồn. Hai mô hình kiểm tra A chưa giới hạn khả năng mọi đối thủ. Tra cứu trên khóa khớp không chứng minh tái định danh thực. Một mức σ không đủ khảo sát độ nhạy hay thiết lập Differential Privacy.
5. Chưa biết ngày exit và thời điểm tính biến, nhất là last_active_date, last_transaction_month, active_member và điểm hành vi. Churn hồi cứu chưa đo hiệu quả giữ chân. Chưa có tỷ lệ chi phí xác nhận, ngân sách liên hệ hay biên không thua kém.
6. Trước một nghiên cứu khác cần đăng ký nguồn mới, nhóm khách hàng, cửa sổ thời gian, endpoint, biên nghiệp vụ, cỡ mẫu, tiêu chí xử lý lỗi và ngân sách. Nếu cần đánh đổi khi ẩn số dư phải đo churn trên cùng 18 trường. Mọi fit bổ sung cần phê duyệt riêng. Không nằm trong bản đóng băng.
""")
write('REPRODUCIBILITY_REPORT','Phạm vi tái lập và cách kiểm tra hồ sơ',f"""
## Nguồn đã kiểm tra

- Dataset SHA-256 {sha(src)} và split lịch sử {sha(sp)}. Đã đếm trực tiếp số hàng, cột, ID, ô thiếu, dòng trùng và tỷ lệ nhãn. Đọc chỉ mục phân hoạch để đối chiếu, không đưa chỉ mục vào gói.
- Bản thảo SHA-256 {js(A/'manuscript.json')['sha256']}, đối chiếu trực tiếp 122 ô IV–VIII bằng chỉ số lưu sẵn. Seed 42–44, phân tầng theo 2 × địa lý + churn, chia 60/40 rồi chia đôi phần còn lại. Đây là cách tái dựng thứ tự chứ chưa biết ID gốc của tác giả.
- Token tái dựng cấp theo thứ tự xuất hiện đầu trong cột, dùng SeedSequence theo seed, 1 và vị trí. C5.2 dùng thứ tự CSV của train, tách luồng ứng dụng cho tên mới. Giả định seed-and-field của nhiễu đã có lịch sử chọn hậu nghiệm từ giai đoạn phục hồi. Không chọn lại ở C6. Ngưỡng ROC đầy đủ và 0,5, hòa isclose rtol 1e−5, atol 1e−8, gần 0,5 rồi nhỏ hơn.
- Môi trường tái dựng {js(Z/'run.json')['python']}, {js(Z/'run.json')['packages']}. Không dùng phiên bản đó để suy đoán môi trường encoder. [Phiên bản theo kết quả](../data/v1_360.csv).
- C6 kiểm {len(js(A/'historical_hashes.json')):,} hash tệp trong dự án trước và sau, kiểm các manifest B4–C5.3, đối chiếu 360 điểm theo file và số dòng nguồn, 180 cặp cùng CI, 12 ablation, trung bình C3/C4, ghép lại 60 cặp C5.2, số đếm chi phí, trung bình C5.3 và phơi lộ. Dung sai tuyệt đối 10⁻¹² cho điểm, thêm rtol 10⁻¹⁵ cho số dư gốc lớn. Sai khác khoảng 9,31 × 10⁻¹⁰ tại phân vị 99% khoảng 4,69 triệu do thứ tự cộng số thực, không ảnh hưởng chữ số báo cáo.
- Hash chỉ chứng minh tính toàn vẹn so với mốc đã có. Không nạp lại estimator hoặc tạo dự đoán ở C6. Việc tái tạo xác suất là bằng chứng lưu từ C5.2 và C5.3. Không tuyên bố phục hồi mã gốc hoặc đã chạy lại toàn bộ.

## Đọc và xác minh

Mở manifest.json trong gói. Mỗi đường dẫn dùng gốc thư mục giải nén. So SHA-256 của từng tệp với files, sau đó kiểm SHA của ZIP bằng Get-FileHash với tệp .sha256 bên cạnh. Manifest không tự băm chính nó. Bảng evidence_registry dùng dòng có tiêu đề tính là 1. Các đường dẫn nguồn lịch sử tính từ thư mục có AGENTS.md.

Bộ 13 JSON khớp 13 schema Draft 2020-12. Kiểm cục bộ các ràng buộc được phát sinh gồm kiểu, trường bắt buộc, cấm trường lạ, hằng, tập giá trị, giới hạn và số hàng. Không tuyên bố đã kiểm toàn bộ đặc tả Draft. null là thiếu hoặc không áp dụng, trừ right trong khoảng cuối khoảng cách là cận trên mở. [Danh mục 37 phần](../data/dashboard_catalog.csv). Dữ liệu tổng hợp không cần tệp mô hình để xem.
""")
write('PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL','Phase D · Đề xuất phần mềm chạy cục bộ',"""
**Đề xuất, chưa triển khai.** Ưu tiên đọc được báo cáo đã kiểm toán trên laptop Windows ngay cả khi thiếu GPU hoặc checkpoint.

## D1 · Rà soát trách nhiệm

| Mô-đun | Nguồn hiện có | Kiểm thử trước tích hợp |
|---|---|---|
| 1. Xác thực | protocol.load_data, main.load_partitions | Kiểu, tên cột, nhãn nếu đánh giá, ID, thứ tự, hash, kích thước |
| 2. Chính sách | protocol và pipeline_v2_candidate_a.INPUTS | Cột lạ không tự phát hành, chặn nhãn và hậu duệ trước tạo biến |
| 3. Token | protocol.tokenize, c3_run.token | Nhất quán, va chạm, giá trị mới, A không tạo token |
| 4. Định danh | protocol.release_features | Kiểm digest và ID vắng mặt ở đầu ra |
| 5. Nhiễu | protocol.release_features | Khớp từng trường cùng vị trí, không tái dùng seed thử nghiệm làm bí mật |
| 6. Đặc trưng | protocol, pipeline_v2_candidate_a.release | 26/20/18 theo mục đích, ngày và dẫn xuất |
| 7. Đánh giá | evaluation, c52_fit, c53_fit | Tách học và suy luận, khóa ngưỡng, xác minh model/schema |
| 8. Báo cáo | report và bảng C6 | JSON đúng schema, cùng nguồn, chỉ xuất tổng hợp |

main.run điều phối thí nghiệm có fit. Không gọi làm hàm khởi động. Một số script báo cáo chạy khi import, nên dùng bộ đọc dữ liệu độc lập. A hiện giả định vị trí chuẩn trong 80.000 dòng. Dữ liệu khác cần adapter phiên bản riêng và kiểm thử, không gán lại fingerprint benchmark.

## D2 · Kiến trúc và hợp đồng API đề nghị

Một tiến trình Python FastAPI tại 127.0.0.1, giao diện tĩnh cùng origin, SQLite lưu metadata và trạng thái công việc. Tệp C6 chỉ đọc. Thư mục công việc mới tách biệt, một worker CPU chạy lần lượt theo nhu cầu, không tải encoder lúc mở. Chọn cổng trống, kiểm origin và mã phiên ngẫu nhiên cho lệnh ghi. Không cho trình duyệt truyền đường dẫn tùy ý.

| Hoạt động | API đề xuất | Hành vi |
|---|---|---|
| Đọc | GET /v1/research, GET /v1/views/{topic} | Chỉ 13 chủ đề cho phép, kiểm hash và schema, trả phiên bản và nguồn |
| Xác thực | POST /v1/datasets/validate | Mã tài nguyên nội bộ, báo lỗi tổng hợp, giới hạn kích thước, không tự thực thi |
| Bảo vệ | POST /v1/releases | Chọn V1 hoặc A rõ ràng, kiểm chính sách, ghi ra vùng riêng, không fit |
| Suy luận | POST /v1/inference | Chỉ mô hình tin cậy có hash, tiền xử lý đi kèm, đúng schema, không chấm test lịch sử |
| Quản lý | GET /v1/jobs/{id}, POST /v1/jobs/{id}/cancel | Trạng thái chờ, chạy, hoàn tất, lỗi, hủy. Khóa chống trùng |
| Demo | GET /v1/demo | Bảng tổng hợp đã đóng băng hoặc dữ liệu giả cố định, nhãn demo rõ |
| Huấn luyện | Không có endpoint mặc định | Quy trình ngoài ứng dụng chỉ khi mở nghiên cứu và được duyệt riêng |

Dịch vụ hình ảnh trả dữ liệu tổng hợp và tên metric, đơn vị, mẫu, CI, cờ cảnh báo. Chặn so khác schema mặc định. Không dùng HTML chèn trực tiếp từ tệp. Log chỉ ghi mã công việc, thời điểm, phiên bản, hash, trạng thái, thời lượng và mã lỗi. Không ghi tên, nhãn từng dòng, token, đường dẫn nhạy cảm hoặc tham số bí mật. Từ chối tệp mô hình không tin cậy. Không tự kết nối dịch vụ ngoài.

## D3–D4 · Nghiệm thu

- Unit test bằng dữ liệu giả cho cột thiếu/trùng, sai kiểu, nhãn thiếu, ngày lỗi, RNG, projection, NaN, ngưỡng, tie, unknown category và không gọi tokenizer của A.
- Integration test từ manifest đến API và biểu đồ. So đúng 360 khóa, 180 cặp, 13 chủ đề. Mô phỏng hash sai, schema lệch, tệp thiếu, trùng yêu cầu, hết đĩa, hủy giữa chừng và khởi động lại. Trả 422 cho đầu vào sai, 409 cho xung đột phiên bản, 503 khi thiếu tài nguyên. Từ chối thay vì tự huấn luyện.
- Chạy offline trên Windows, kiểm RAM và đĩa trước việc nặng. Ghi phiên bản Python và khóa phụ thuộc, kiểm startup không gọi fit, GPU, tải model hoặc ghi runs lịch sử. Bản demo phải mở được chỉ với gói tổng hợp. Chỉ chuyển sang giao diện và báo cáo triển khai khi D được phê duyệt.
""")
