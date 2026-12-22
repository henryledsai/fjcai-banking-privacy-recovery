# Bản thảo, bản tái dựng và phần mở rộng

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

A là phần đã làm trong bài, B là tái dựng, C là đề xuất tương lai trong bài, D là mở rộng đã làm ở đồ án và E là phần còn thiếu.

| Trục | A · Bản thảo | B · Tái dựng | C / D / E · Phạm vi đồ án |
|---|---|---|---|
| Mục tiêu | Đo tín hiệu còn lại sau bảo vệ | Kiểm tra khả năng tái tạo số liệu | D mở rộng sang rủi ro theo mục đích phát hành |
| Câu hỏi | Có còn suy ra TP.HCM, churn thay đổi ra sao | Kết quả nào tái hiện được | D xét sáu đích, pooling, proxy và độ bền |
| Kiến trúc | Tám trách nhiệm trong hình 1 | Tách biến đổi, đánh giá, báo cáo | D thêm chính sách A trong cùng kiến trúc. E ứng dụng hoàn chỉnh |
| Dữ liệu | 80.000 × 26 tổng hợp | Kiểm fingerprint, schema và ID | D thêm tập con 41.010. E nguồn độc lập |
| Bên nhận | Biết chính sách, có mẫu cùng nguồn gắn nhãn | Không thấy khóa và nhãn trong learner | D phân biệt thấy nguồn, ẩn nguồn, tra token |
| Bảo vệ | Token nhất quán, SHA-256, nhiễu nhân | Khóa giả định RNG và thứ tự | D tối thiểu hóa. C độ nhạy nhiễu. E bảo đảm hình thức |
| Đặc trưng | Ngày và ba dẫn xuất | 26 trường sau loại nhãn, ID và bổ sung dẫn xuất | D schema 14/13/12 theo đích, A 20 và kiểm soát 18 |
| Mô hình | LR và HGB | Tái dựng hai learner | C bốn encoder. D đã đo First/Mean với probe |
| Nhiệm vụ | Địa lý và churn hồi cứu | Fit riêng từng nhãn | D thêm giới, tuổi, mã hôn nhân, nghề, nhóm số dư |
| Chỉ số | AUC, AP, PR-AUC, BA, F1 và ma trận | Đối chiếu 122 ô | D thêm Macro F1, hiệu chuẩn, lỗi, chi phí, phơi lộ |
| Giao thức | Ba seed, ngưỡng validation, bootstrap địa lý 200 | Tái dựng 60/20/20, khóa tie-break | D thêm bootstrap 2.000 và outer CV, E xác nhận độc lập |
| Kết quả | Địa lý LR 0,5801→0,5795 và HGB 0,5868→0,5863 | LR 0,580110→0,579846 và HGB 0,586771→0,586649 | D A giảm AUC địa lý ở mọi cặp C5.2 |
| Hữu dụng | LR 0,8550→0,8550, HGB 0,8534→0,8531 | LR 0,855032→0,854829, HGB 0,853359→0,853396 | D hiệu nhỏ nhưng số lỗi thay đổi. E dự báo tương lai |
| Giới hạn | Không rõ bộ sinh, niên đại biến | Thiếu mã, xác suất và thứ tự RNG gốc | D định lượng phần còn lại. E lineage và ngoại kiểm |
| Đóng góp | Kiểm toán có đối chứng | Lưu giả định và sai lệch | D ma trận đa thuộc tính và bản phát hành theo mục đích |

## Đối chiếu trực tiếp

Đọc toàn văn và tám bảng từ DOCX, hash trong [hồ sơ bản thảo](../audit/manuscript.json). Cột sum là số khớp, size là số ô đã kiểm, không tính cột số seed cố định.

| table | sum | size |
|---|---|---|
| IV | 8 | 16 |
| V | 8 | 16 |
| VI | 1 | 18 |
| VII | 25 | 60 |
| VIII | 5 | 12 |

**47/122 khớp, 75 khác.** Với LR seed 42, CI địa lý của bài là [−0,00194, −0,00011], tái dựng [−0,001323, 0,000684]. Vì vậy không chuyển nhận định loại trừ 0 sang bản tái dựng. Ngưỡng Raw tương ứng 0,52772 và 0,52775 sau làm tròn. Bảng VII lưu TN/FP/FN/TP theo đúng thứ tự. Không ép tham số để tăng số khớp.

![Đối chiếu](../figures/08.png)

[Chi tiết từng ô](../data/paper_122.csv). Không có căn cứ xác nhận mã gốc đã được phục hồi. Tham khảo về tác tử trong thư mục tài liệu của bài không thay đổi kiến trúc Modular Pipeline.
