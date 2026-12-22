# Bảy khoảng phụ C5.3

**Giữ nguyên cảnh báo. Chưa xác nhận lỗi triển khai.** Đọc 595 dòng data/c53_bootstrap_intervals.csv của C6, lọc mean ngoài [lo, hi] với dung sai 1e-12 theo c6_claims. Khớp từng khóa task, method, metric, reference=none với interval_flags.csv, scientific_limitations.flagged_intervals, data/bootstrap_intervals.csv của C5.3 và cận từ audit/ci_raw.csv hoặc extra.csv. Tính trung bình từ 15 số tổng hợp outer trong fold_metrics.csv hoặc direct_balance.csv khớp từng điểm trong dung sai. Mỗi CI có 2.000 lượt hợp lệ. Không đọc dự đoán để chấm lại.

| Tác vụ | Phương pháp | Chỉ số | Điểm | P2,5 | P97,5 |
|---|---|---|---:|---:|---:|
| balance | LR | ece | 0.011952768691979586 | 0.013551561014071083 | 0.01683001498587354 |
| balance | HGB | ece | 0.017139842844900492 | 0.017324756235167705 | 0.021215216781594756 |
| balance | prior | ece | 0.003226855238559701 | 0.0035808794994139103 | 0.00769454348187529 |
| age | HGB | ece | 0.013532281697600703 | 0.014761757372888006 | 0.019574881084062603 |
| age | prior | ece | 0.0035438510932293004 | 0.0036249376278986055 | 0.00783672149267655 |
| geography | prior | ece | 3.541018571591575e-18 | 0.002673922351284391 | 0.00649986417666519 |
| direct | A | spearman | 0.9999560457905556 | 0.9999530684345007 | 0.9999549037406086 |

## Đối chiếu thuật toán

c53_boot.draws53 lấy mẫu 41.010 vị trí có hoàn lại, RNG 53101. Cùng một trọng số cho mỗi dòng qua các lần lặp. Giới hạn trọng số trước ép uint8. Từng fold dùng tổng trọng số thực, trung bình đều 15 thống kê rồi lấy phân vị, không lấy trung bình các cận. c53_tables.summary ghép 1–1. Không giả định 15 fold độc lập.

- c53_eval.score và c53_boot.bootstats cùng dùng min(9, floor(10p)). Điểm là tổng theo bin của trị tuyệt đối tổng sai số p−y chia n. Bootstrap thay tổng bằng tổng có trọng số và n bằng tổng trọng số. Khi sai số gần triệt tiêu, trị tuyệt đối làm phân phối mẫu lặp dịch lên, đặc biệt prior địa lý là xác suất train cố định với ECE gần 0. Cả sáu điểm dưới cận thấp. Khoảng percentile không bắt buộc chứa điểm.
- exposure dùng scipy spearmanr. c53_extra.direct_stats dùng số lần lặp tích lũy C, tần số nhóm đồng hạng c và tổng W. Hạng trung bình trừ tâm là C−c/2−W/2, đúng với (C−c+1+C)/2−(W+1)/2. Tương quan có trọng số trên hai hạng đã tâm hóa phù hợp với nhân bản dòng. Điểm cao hơn cận trên khoảng 1,14205 × 10⁻⁶. Biên gần 1 và đồng hạng khi lấy lặp có thể góp phần, chưa đủ chứng cứ quy nguyên nhân.

Kiểm tra chéo AUC/F1 trong bootstats không chứng thực từng mẫu ECE hoặc Spearman. D1 không tái bootstrap, không đánh giá độ phủ. Nếu cần xác nhận sau phê duyệt riêng, đối chiếu công thức trọng số với mở rộng tần số trên fixture có tie và bin rỗng. Không sửa số hoặc thay CI. Không dùng bảy khoảng để xác nhận hiệu chuẩn hay bảo toàn hạng. Cờ không xuất hiện ở AUC/Macro F1 chính và tỷ lệ giữ nhóm. UI giữ cảnh báo ở Audit, không tự thêm CI Spearman vào direct_balance_exposure.
