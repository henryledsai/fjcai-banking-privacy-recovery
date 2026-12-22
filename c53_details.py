from c53_reports import *
logs=get53('fit_audit')
r=get53('repetition_summary')
write('STATISTICAL_AUDIT','C5.3 · Kiểm toán và độ bất định',f"""
Giao thức khóa UTC {js(lock53)['timestamp']}. Lượt đầu bắt đầu {logs.start.min()}. SHA-256 của [khóa](../protocol/locked_protocol.json) là {sha(lock53)}. Giao thức và mã tạo đặc trưng, kiểm proxy, fit được khóa trước. Mã tổng hợp và phân tích phụ được hoàn thiện sau khóa. Chỉ số chính và lịch đánh giá không thay đổi.

## Kiểm toán toàn bộ

- SHA-256 dataset {sha(pr.DATASET)}. Đã đối chiếu khóa C5.2, manifest và SHA của 15 NPZ với thứ tự tái lập. Mỗi fold gồm đúng 24.606 / 8.202 / 8.202 vị trí rời nhau, đủ lớp. Loại 38.990 vị trí từng thuộc test trước khi đọc dữ liệu phân tích. [Kiểm lớp](../audit/splits.csv) gồm hỗ trợ nhỏ nhất từng phần.
- 150 fit độc lập, LR tối đa thực tế {logs[logs.method=='LR'].iterations.max()} vòng, HGB đủ 150. Tổng thời gian trong fit kể cả preprocessing {logs.fit_seconds.sum():.2f} giây. Đỉnh tiến trình fit {logs.peak_process_MiB.max()} MiB. Mỗi tiến trình tính toán dùng một luồng, kiểm toán và bootstrap có chạy song song với các fold sau. Không dùng GPU.
- Mỗi phần có 1.230.300 dòng dự đoán mới, tương ứng 4.921.200 số float64 từ 30 × 8.202 × (2+2+2+4+10). Đã lưu cả hai xác suất nhị phân. Tái nạp 150 pipeline, xác minh SHA và [khớp chính xác](../audit/replay.csv) toàn bộ 9.842.400 giá trị. Kiểm ngưỡng bằng tích lũy theo nhóm điểm, thứ tự nhãn, lớp, median và danh mục train. Địa lý dùng lại p1 từ 30 cấu hình, suy p0 = 1 − p1. Không cộng các điểm này hoặc đối chứng vào 150 fit.
- Tính lại AUC qua tổng hạng, AP và diện tích PR qua nhóm điểm, loss qua xác suất lớp thực, ma trận đếm và chỉ số từng lớp so sklearn. Kiểm chéo địa lý với chỉ số và cả hai đầu CI C5.2. Dung sai tuyệt đối 10⁻¹².

## Trung bình từng lần lặp

{tab(r[(r.metric.isin(['roc_auc','macro_f1']))&(r.reference=='none')&r.method.isin(models)].pivot(index=['task','method','metric'],columns='repeat',values='value').reset_index().rename(columns={1:'R1',2:'R2',3:'R3'}))}

[Theo fold](../data/fold_metrics.csv) · [SD mẫu, median và cực trị](../data/fold_statistics.csv) · [Theo lần](../data/repetition_summary.csv) · [Phân tán ba lần](../data/repeat_statistics.csv).

## Bootstrap theo dòng

Dùng default_rng(53101), mỗi mẫu rút lại 41.010 vị trí đủ điều kiện có hoàn lại. Cùng trọng số cho mọi vai trò ngoài của một dòng. Trong từng fold, dùng khối lượng lớp và tổng âm dưới mỗi điểm cộng nửa khối lượng âm đồng điểm để tính AUC. Macro F1 từ ma trận có trọng số đủ K lớp. Đối với số dư giữ median train, tính lại sai số và tương quan trên cùng mẫu. Trung bình đều các fold và ba lần, tính hiệu ngay trên từng mẫu rồi lấy phân vị tuyến tính 2,5 và 97,5%. [Bảng CI](../data/bootstrap_intervals.csv) ghi reference = none cho điểm tuyệt đối, giá trị khác cho hiệu trừ baseline tương ứng.

2.000/2.000 mẫu hợp lệ, không mất lớp. Nếu mất lớp, dừng CI tương ứng và ghi chỉ mục lỗi. Kiểm chéo lấy mẫu tường minh ở lượt 1 và 1.001 cho điểm chính từng fold. Đối chiếu AP, PR-AUC và OvR ở lượt 1 fold đầu mỗi lần lặp. CI phụ mang tính khám phá. Quy tắc phân vị sai lệch dùng nội suy trên mẫu lặp, tương quan Spearman dùng hạng trung bình có trọng số.

Giữ nguyên fit, ngưỡng, nhãn theo train và lượt random. Không đo bất định của việc học lại hoặc sinh đối chứng ngẫu nhiên mới. Các fold phụ thuộc và dùng lặp bản ghi. SD mô tả biến động, không phải sai số chuẩn. CI biên không đảm bảo bao phủ đồng thời hay chứng minh tương đương.
""")
write('V1_V2_COMPARABILITY_REPORT','C5.3 · Điều kiện đối chiếu V1 và V2',"""
[Ma trận 12 dòng](../data/comparability.csv) ghi SHA dataset chung, định nghĩa nhãn, schema, LR/HGB, chỉ số và số lần bootstrap. B4 là kết quả đã lưu, không chấm lại test. Mọi nhánh B4 dùng 48.000 / 16.000 / 16.000 theo seed 42–44. C4 dùng validation lịch sử và báo mô tả ba seed. C5.2 và C5.3 dùng 41.010 dòng, ba lần năm fold cùng bootstrap 2.000 lượt theo dòng. Không ghép B4 hay C4 với C5.3.

| Đích | B4 Full, số cột / bootstrap | V1 Full 26 | A hiện tại | So ghép |
|---|---|---|---|---|
| Địa lý | 26 / 200 | Ẩn nhãn | 20 | Có, trong C5.2 |
| Giới | 14 / 200 | Phát gender và token tên | 20, ẩn cả hai | Không |
| Tuổi | 14 / 200 | Phát age | 20, ẩn age | Không |
| Mã hôn nhân | 13 / 2.000 | Phát married | 20, ẩn mã | Không |
| Nghề | 13 / 2.000 | Phát occupation | 20, ẩn nghề | Không |
| Nhóm số dư | 12 / 2.000 | Phát số dư nhiễu và tỷ số | 20 phơi lộ hoặc 18 kiểm soát | Không có cặp mô hình |

**Địa lý.** C4 có đối chứng nội bộ trên validation, LR từ 0,580484 đến 0,531913, HGB từ 0,581173 đến 0,531022. Tại C5.2, Δ AUC V2 − V1 bằng −0,046247 cho LR và −0,049189 cho HGB trên các cặp tương thích. C5.3 chỉ tái sử dụng. Không coi hai giai đoạn là mẫu độc lập.

**Bốn cột trực tiếp.** Người nhận V1 có thể đọc giá trị hoặc phân nhóm tuổi. B4 đã chặn nguồn đích theo từng schema nghiên cứu. Dùng điểm B4 thay cho độ phơi lộ của V1 nguyên trạng sẽ đổi mô hình đe dọa.

**Số dư.** V1 và A giữ cùng tín hiệu tài chính theo phép chiếu C5.2. Đối chứng 18 trường giả định bên nhận không thấy hai trường phụ thuộc. Trung vị nhãn thay đổi theo train. Không ghép churn 20 cột vào kết quả này. Muốn so mức suy luận khi cùng ẩn nguồn phải đăng ký riêng đối chứng V1 đã kiểm soát cho từng nhãn, giữ phân hoạch và cách chặn hậu duệ nhất quán. Không thực hiện thêm fit trong C5.3.
""")
write('LIMITATIONS','C5.3 · Giới hạn diễn giải',"""
- **Mẫu nội bộ.** 17.427 dòng từng ở train của cả ba seed, 23.583 dòng từng ở validation. Không có nguồn xác nhận độc lập. ID dòng duy nhất không đủ xác nhận độc lập theo khách hàng.
- **Phụ thuộc chưa biết.** Không có đủ mã sinh sáu trường phân đoạn, tương tác và hành vi. Không tìm thấy proxy xác định trong bộ kiểm tra đã chọn không loại trừ tổ hợp khác hoặc thông tin bên ngoài. Sự liên hệ với monthly_ir chưa xác định được chiều phụ thuộc.
- **Đối thủ.** Đánh giá hai họ mô hình trên mẫu tổng hợp. AUC giới gần 0,5 hoặc Macro F1 mã hôn nhân thấp không chứng minh không thể suy luận. Kết quả phụ thuộc ngưỡng, cân bằng lớp, tập đặc trưng và thuật toán. Không thử tái định danh.
- **Đối chứng.** Random là một lượt rút theo prior cố định. Macro F1 phụ thuộc số lớp và phân bố. Không quy đổi AUC hay F1 thành phần trăm dữ liệu được bảo vệ. Không có điểm riêng tư tổng hợp.
- **Ứng dụng.** A phát hành số dư có nhiễu. Nhánh 18 cột là điều kiện nghiên cứu khác, chưa đo utility cùng schema. Thiếu mốc exit và thời điểm có sẵn của biến, nên churn lịch sử chỉ là hồi cứu. Chưa có bảo đảm Differential Privacy hay xác minh đơn vị tiền.
- **Phục hồi.** Trình chạy kiểm checkpoint và tiếp tục cấu hình chưa bắt đầu hoặc phần ngoài sau khi có khóa fit. Nếu ngắt giữa fit và ghi khóa, dấu start buộc dừng để kiểm tra thủ công trước khi quyết định ngân sách. Chưa mô phỏng sự cố giữa fit. Không tự động ghi đè hoặc fit bù.
""")
write('C6_FINAL_RESEARCH_SYNTHESIS_PLAN','C6 · Kế hoạch tổng hợp nghiên cứu cuối',"""
**Chờ phê duyệt. C5.3 dừng ở bàn giao.**

1. Kiểm manifest, dựng bảng dẫn nguồn theo câu hỏi, mẫu, schema, mô hình, đích, chính sách và đơn vị bootstrap. Giữ tách 360 tổ hợp B4, 12 ablation, chẩn đoán C1–C4, thiết kế C5.1, 120 fit C5.2 và 150 fit C5.3. Ghi 30 điểm địa lý dùng lại đúng một lần.
2. Dựng chương phương pháp về tám mô-đun và mô hình đe dọa. Phân biệt phát trực tiếp, suy luận sau chặn nguồn và đánh đổi cùng schema. Không trình bày các nhánh kiểm soát như thay đổi bản phát hành.
3. Tổng hợp bằng chứng ghép cặp địa lý và churn từ C5.2, sau đó rủi ro sáu thuộc tính từ C5.3. Trình bày riêng sai lệch số dư, thay đổi gần trung vị, dự đoán tập trung và sai số từng lớp. Đặt CI cùng phạm vi hiệu lực.
4. Kiểm tra mỗi kết luận có số liệu, nguồn và giới hạn. Xác nhận mọi bảng không trộn mẫu hoặc cộng lại lượt tái sử dụng. Lập danh mục phản biện về nguồn tổng hợp, rò theo thời gian, bootstrap có điều kiện và chi phí giả định.
5. Bàn giao tổng hợp, bảng truy vết và dàn ý bảo vệ để duyệt. Nếu cần đối chứng V1 đã ẩn nguồn, churn 18 cột, xác nhận trên nguồn mới hay lineage gốc, trình giao thức riêng trước mọi thực nghiệm. Kế hoạch này không cấp phép chạy thêm.
""")
