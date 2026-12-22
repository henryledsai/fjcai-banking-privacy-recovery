from c51_plans import *
tem=data('temporal_audit')
report(6,f"""
## Kết luận

Giữ tên **Retrospective Churn Prediction**. Không có bằng chứng đủ để coi đây là dự báo churn tương lai. C3 không thấy last_active_date trước created_date trong ba train. Điều này chỉ kiểm tra thứ tự hai ngày, không kiểm tra được thời điểm so với exit. Không có timestamp xác định exit, ngày chốt quan sát, ngày tính các biến hoặc mã sinh. Chưa kết luận trường nào chắc chắn gây leakage.

## Mức độ chứng cứ

**Đã xác minh** gồm sự hiện diện trong allowlist, phép đổi ngày và số mức trên ba train C3. **Nghi vấn** là cơ chế có thể dùng dữ liệu sau biến cố. **Chưa xác định** là thứ tự thời gian thật và công thức nguồn. Ưu tiên cao thể hiện nhu cầu kiểm tra, không phải xác suất rò rỉ. [Bảng chi tiết](../data/temporal_audit.csv) kèm mức độ, kiểm tra và AUC theo chiều giá trị khi có.

{table(tem,'field train_levels_min train_levels_max priority mechanism required_evidence','Trường|Min mức|Max mức|Ưu tiên|Cơ chế có thể xảy ra|Cần xác minh')}

C3 đo AUC theo thứ tự giá trị trên train khoảng 0,280–0,283 với engagement_score, 0,416–0,417 với active_member, 0,412–0,413 với last_transaction_month. Giá trị dưới 0,5 có thể chỉ ra quan hệ ngược chiều với exit. Đây không phải bằng chứng biến xuất hiện sau nhãn. AUC chưa có ở các trường khác được để NA. Không huấn luyện thêm để lấp khoảng trống.

## Điều kiện để chuyển sang đánh giá theo thời gian

Xác định mốc t0, định nghĩa rời dịch vụ, thời hạn theo dõi và quy tắc kiểm duyệt. Với mỗi trường, yêu cầu ngày xảy ra, ngày có thể truy cập, phiên bản tính toán và ngày chốt. Chỉ dùng thông tin có thể nhận trước hoặc tại t0. Tách khách hàng và thời gian giữa phát triển và đánh giá, kiểm tra giao cửa sổ và cấm tính phân đoạn từ dữ liệu tương lai. Xem xét cả customer_value_score thừa hưởng tenure_ye và engagement_score. Thiếu các bằng chứng này thì tiếp tục mô tả hồi cứu, không thay đổi Candidate A trong C5.1.
""")
report(7,f"""
## Cấu hình máy và giới hạn dự toán

Theo EXTENDED_ATTRIBUTE_RESOURCE_ESTIMATE.md và nhật ký cũ, máy Windows có khoảng 15,63 GiB RAM vật lý và RTX 3050 Laptop 4 GiB. Không dùng CUDA trong C5.1. Không coi RAM trống, dung lượng đĩa hay hiệu năng ở thời điểm cũ là hiện trạng. Ưu tiên chạy tuần tự, một luồng mỗi fit, không nạp embedding. Các số sau là dự phòng sau phê duyệt, không phải đo lượt chạy mới.

{table(data('resource_scenarios'),'plan lr_fits hgb_fits probe_fits inner_predictions outer_evaluations paired_outer','Phương án|Fit LR|Fit HGB|Probe|Dự đoán trong|Đánh giá ngoài|Cặp ngoài')}

Phương án chính có 15 nếp × 2 pipeline × 2 nhiệm vụ × 2 mô hình. Có 120 fit, 120 lượt dự đoán validation trong và 120 lượt dự đoán ngoài, mỗi lượt trên 8.202 dòng. Hai chính sách ngưỡng dùng cùng xác suất. Có 60 cặp V2/V1 theo chỉ tiêu xếp hạng và 120 đối chiếu quyết định nếu đếm hai chính sách. Chính sách thứ hai chỉ thêm 60 lần tính chỉ số V2. Không fit mới do đổi ngưỡng. Tổng cộng 1.968.480 dự đoán theo dòng nếu lưu cả trong và ngoài.

## Căn cứ thời gian

{table(data('timing_basis'),'phase model observations basis mean_s min_s max_s projected_runs','Nguồn|Mô hình|Mẫu|Bộ đếm|TB giây|Min|Max|Lượt dự kiến')}

C3 đo thời gian xử lý cấu hình gồm cả một số bước ngoài fit. C4 đo riêng fit. Ngoại suy 30 lượt mỗi dòng bảng trên cho khoảng 111 giây thời gian tuần tự tham chiếu. Cỡ fit cũ 48.000 lớn hơn 24.606 ở phương án mới, nhưng I/O và kiểm toán nhiều hơn. Không đồng nhất 111 giây với CPU time chính xác. Dự trù **2–6 phút CPU cho fit và dự đoán, 10–30 phút toàn quy trình trước bootstrap** gồm chuẩn bị bảng, kiểm tra, ghi tệp và báo cáo. Dành khoảng 4–6 GiB RAM trống, 1–2 GiB đĩa. Kiểm tra thực tế trước chạy. Nếu thiếu RAM, xử lý từng nếp và giải phóng, không đổi cấu hình.

C4 lưu 12 pipeline khoảng 0,80 MiB và 12 tệp xác suất khoảng 2,45 MiB. Với 120 pipeline và hai phần dự đoán, phép nhân tuyến tính gợi ý khoảng 8 MiB mô hình A tương đương và 25 MiB xác suất. V1 có danh mục lớn hơn. Đây chỉ là mốc dưới dạng ước tính, ngân sách đĩa cần tính thêm checkpoint kỹ thuật, log, audit, biểu đồ và bản sao.

**Bất định.** 2.000 lượt × 120 bảng điểm ngoài = 240.000 lần tính lại bộ chỉ số, không fit lại. Ước lượng kỹ thuật nếu mỗi lần 5–25 ms là 20–100 phút CPU; cần đo thử ngoài dữ liệu đánh giá sau phê duyệt. Chia lô và dùng lại thứ tự xếp hạng, không lưu toàn bộ ma trận trọng số. Nếu vượt ngân sách, dừng và xin duyệt lại, không tự giảm số lần theo kết quả. Không thực hiện bootstrap ở C5.1.

## Phương án ngoài ngân sách chính

- Nested ba nếp trong và refit cần 480 fit, 360 lần dự đoán trong và 120 ngoài. Dự trù 8–24 phút CPU fit và dự đoán, 30–90 phút trước bootstrap, 4–6 GiB RAM trống, 2–4 GiB đĩa khi chạy tuần tự.
- Năm đích V2 bổ sung với hai learner có 150 fit, chưa có đối chứng V1 tương thích. Ước tính dự phòng 10–45 phút CPU, 4–8 GiB RAM, 1–3 GiB đĩa do hai nhiệm vụ đa lớp. Đánh giá phơi lộ số dư trực tiếp có 15 lượt tính theo nếp, không có fit.
- Bốn encoder × hai pooling × hai pipeline × hai tác vụ × 15 nếp tạo 480 probe, 240 cặp. Chia sẻ forward theo hai tác vụ và hai pooling khi đúng cùng biểu diễn, giả định 120 lần mã hóa toàn bộ 41.010 dòng. B4 ghi tổng khoảng 21.597 giây forward cho 48 biểu diễn 80.000 dòng. Ngoại suy tuyến tính khoảng 7,7 giờ forward, dự trù 9–18 giờ gồm tuần tự hóa, probe và kiểm tra. Với hai vector 768 chiều float32, cache toàn bộ khoảng 28,2 GiB chưa tính trọng số và overhead. Dự phòng 35–50 GiB nếu giữ đủ, hoặc xử lý và giải phóng từng nếp. RAM trống 7–10 GiB và VRAM trống 3–4 GiB là mức dự phòng lịch sử, cần đo lại. Không khuyến nghị ở C5.2.

[Chi tiết các giả định](../data/resource_scenarios.csv). Các lựa chọn thay thế không tự cộng vào ngân sách chính.
""".replace('CPU; cần','CPU. Cần'))
report(8,"""
## Quyết định cần xem xét sau C5.1

**CONDITIONAL GO cho đánh giá độ bền nội bộ. NO-GO cho xác nhận độc lập với dữ liệu hiện có.** Chưa có phê duyệt thực thi. Đây là kế hoạch và không phải giao thức đã khóa.

### Phạm vi đề nghị

V1 Full tương thích C3 và Candidate A hiện hành, hai nhiệm vụ Geographic Attribute Inference và Retrospective Churn Prediction, LR và HGB. Giữ tám mô-đun, 26/20 cột, siêu tham số, nhiễu, chính sách loại trường và hai quy tắc điểm cắt đã mô tả. Không thêm ứng viên, đích hoặc Transformer. Không dùng lại mô hình C3/C4 cho các nếp có train khác. Không đưa kết quả nội bộ vào ma trận chính 360.

### Các cổng ra quyết định

| Cổng | Phải có trước bước tiếp theo | Dừng khi |
|---|---|---|
| Phê duyệt | Chấp thuận riêng ngân sách 120 fit CPU, 60 cặp ngoài và phạm vi CI dự kiến | Chưa có phê duyệt |
| Nguồn | Khớp SHA-256, loại 38.990 dòng từng là test trên cả ba seed, còn 41.010, không mở nhãn test | Sai danh sách, không đủ lớp hoặc phát hiện khóa khách hàng lặp cần chia nhóm |
| Thiết kế | Khóa thời gian, seed, giao thức, tiêu chí, danh sách cấu hình, bộ điều phối ba phần và kiểm thử bằng dữ liệu giả | Sai vị trí RNG, học từ ngoài, rò nhãn hoặc khác schema |
| Thực hiện | 15 nếp hợp lệ, 8 fit mỗi nếp, xác suất và ngưỡng có dấu vân tay, đủ 120 lượt đánh giá ngoài | Lỗi hội tụ, nếp thiếu, hash thay đổi hoặc ngoài ngân sách |
| Tổng hợp | Đủ cặp, kiểm tra hai chính sách, số đổi lớp, độ tin cậy xác suất, chi phí và khoảng điều kiện | Thiếu dữ liệu ghép hoặc thay đổi tiêu chí sau khi xem kết quả |
| Kết luận | Báo mức độ ổn định và ngoại lệ, không chọn theo ngoài, không tuyên bố xác nhận | Cần tuyên bố nghiệp vụ nhưng thiếu chi phí, biên hoặc mẫu độc lập |

Nếu chưa có biên nghiệp vụ, vẫn có thể khảo sát nội bộ mô tả. Không đặt điều kiện thành công dựa trên AUC C4. Tách kiểm toán phơi lộ số dư và các đích bổ sung thành đề xuất riêng. Nếu sau này có nguồn độc lập, lập giao thức khác trước mở nhãn và đánh giá lại tính hợp lệ theo khách hàng, thời gian và cỡ mẫu.

### Sản phẩm dự kiến khi được phê duyệt

Khóa và manifest, bảng phân hoạch riêng tư, kiểm tra leakage và hội tụ, xác suất OOF cục bộ, bảng kết quả từng nếp và lần lặp, báo cáo hiệu ghép, chi phí, calibration và rủi ro còn lại. ZIP chỉ chứa số liệu tổng hợp. Nếu chưa duyệt, giữ nguyên C4 làm kết quả khám phá và dùng C5.1 làm hồ sơ điều kiện nghiên cứu tiếp theo.
""")
for p in guides:
 s=read(p)
 if '## C5.1 ·' in s:continue
 assert sha(p)==js(A/'before.json')[p.as_posix()]
 note=f"""## C5.1 · Hoàn tất kiểm toán và thiết kế, chưa chạy C5.2

[Đánh giá điều kiện xác nhận]({T.as_posix()}/reports/{files[0]}) chưa tìm thấy mẫu độc lập đủ bằng chứng trong dự án. Ba tập test lịch sử có hợp 38.990 dòng. 41.010 dòng còn lại đều từng tham gia train hoặc validation. Giữ kết quả C4 ở mức khám phá hồi cứu.

[Đề xuất C5.2]({T.as_posix()}/reports/{files[8]}) chỉ có thể triển khai sau phê duyệt riêng. Phương án chính là kiểm tra độ bền nội bộ với V1 Full và A cố định, 3 lần × 5 fold ngoài cùng validation bên trong, 120 fit CPU dự kiến. Chưa tạo fold, fit, chạy Transformer hoặc chấm test. Không thay đổi pipeline hay đối chứng lịch sử.

"""
 s=s.replace('## C4 ·',note+'## C4 ·',1).replace('[C5](runs/privacy_candidate_a_c4/reports/C5_CONFIRMATION_PLAN.md) chỉ là kế hoạch, dừng để đánh giá.','[Kế hoạch từ C4](runs/privacy_candidate_a_c4/reports/C5_CONFIRMATION_PLAN.md) được giữ để đối chiếu.').replace('**Dừng sau C4.** Chờ đánh giá trước C5.','**Dừng sau C5.1.** Chờ đánh giá trước C5.2.')
 p.write_text(s,encoding='utf8')
(T/'README.md').write_text("""# Hồ sơ rà soát C5.1

Bắt đầu từ [quyết định](reports/C5_1_CONFIRMATION_READINESS_AUDIT.md), [đối chiếu dữ liệu](reports/C5_1_DATA_INDEPENDENCE_AUDIT.md) và [đề xuất C5.2](reports/C5_2_EXECUTION_PROPOSAL.md). Theo liên kết cuối mỗi tài liệu để đọc đủ chín báo cáo.

- Bảng trong data dùng UTF-8, dấu chấm thập phân và NA khi không áp dụng. partition_overlap có cả hai chiều, cột fraction_first chia cho kích thước phía thứ nhất. exposure_patterns đếm số lần đóng mỗi vai trò qua ba seed.
- cost_scenarios và cost_summary là phép tính hậu nghiệm từ FP/FN validation C4, không phải chi phí thực. Các bảng thiết kế và ngân sách chưa có kết quả thực nghiệm.
- audit chứa [kết quả kiểm tra](audit/audit.json), chỉ mục tài liệu, dấu vân tay và manifest. Đường dẫn workspace chỉ để truy nguồn. SHA256SUMS bao phủ mọi tệp còn lại. Kiểm tra sau giải nén bằng cách đối chiếu SHA-256 từng đường dẫn với SHA256SUMS.
- Không có dữ liệu khách hàng, phân hoạch theo dòng, xác suất, mapping, mô hình hay embedding. Không có lệnh thực thi C5.2.
""",encoding='utf8')

