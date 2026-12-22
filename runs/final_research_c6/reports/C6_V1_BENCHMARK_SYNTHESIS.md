# V1 · Suy luận theo thuộc tính và biểu diễn

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

B4 gồm sáu đích × mười phương pháp × Raw/Full × ba seed. Bảng chọn trung bình cao nhất riêng từng điều kiện để mô tả đối thủ mạnh nhất đã thử. Hai cột có thể chọn phương pháp khác nhau. Để đo thay đổi, dùng đúng cặp cùng phương pháp và seed.

| target | metric | best_raw | best_raw_value | best_full | best_full_value |
|---|---|---|---|---|---|
| Geographic | roc_auc | HistGradientBoosting | 0.586771 | HistGradientBoosting | 0.586649 |
| Gender | roc_auc | ViDeBERTa Mean | 0.501169 | ViDeBERTa Mean | 0.503178 |
| Age Group | roc_auc | HistGradientBoosting | 0.698370 | HistGradientBoosting | 0.697782 |
| Encoded Marital Status | macro_f1 | ViDeBERTa First | 0.202725 | ViDeBERTa First | 0.203176 |
| Occupation | macro_f1 | HistGradientBoosting | 0.380528 | HistGradientBoosting | 0.381093 |
| Balance Group | roc_auc | HistGradientBoosting | 0.895992 | HistGradientBoosting | 0.896071 |

![Ma trận phương pháp](../figures/01.png)

## Ảnh hưởng của Full

| target | largest_reduction | largest_reduction_value |
|---|---|---|
| Geographic | XLM-R Mean | -0.010274 |
| Gender | XLM-R First | -0.003293 |
| Age Group | XLM-R Mean | -0.024305 |
| Encoded Marital Status | mDeBERTa-v3 First | -0.000262 |
| Occupation | XLM-R First | -0.088805 |
| Balance Group | ViDeBERTa First | -0.176237 |

Đây là cực trị hậu nghiệm của Full trừ Raw. Ví dụ cùng đích số dư, ViDeBERTa First giảm khoảng 0,176237 trong khi HGB Full vẫn đạt 0,896071. Với nghề, 24 cặp encoder đều giảm nhưng hai learner bảng tăng nhẹ về trung bình. Mức giảm của một cách mã hóa không mô tả được mọi đối thủ.

| target | negative_ci | includes_zero | positive_ci |
|---|---|---|---|
| Age Group | 17 | 13 | 0 |
| Balance Group | 21 | 9 | 0 |
| Encoded Marital Status | 1 | 29 | 0 |
| Gender | 1 | 29 | 0 |
| Geographic | 5 | 25 | 0 |
| Occupation | 24 | 6 | 0 |

69 khoảng hoàn toàn âm, 111 chứa 0, không khoảng nào hoàn toàn dương. Mỗi CI là percentile ghép theo lớp trong một test, 200 lượt cho ba đích đầu và 2.000 lượt cho ba đích mở rộng. Không kiểm định đồng thời 180 cặp. [Toàn bộ trung bình và độ lệch](../data/summary_120.csv) và [hiệu cùng phương pháp](../data/paired_summary_60.csv) giữ cả các mức tăng.

## Biểu diễn và chi phí

First lấy vị trí 0, Mean lấy trung bình subword nội dung theo mask, bỏ padding và token đặc biệt theo giao thức. Encoder đóng băng, probe tuyến tính học riêng trên train. Full mDeBERTa Mean hơn First khoảng 0,0328 Macro F1 cho nghề nhưng thấp hơn khoảng 0,0051 AUC địa lý. Không có pooling luôn tốt hơn.

![Pooling](../figures/02.png)

| family | forward_s | representations | peak_ram_mib | reserved_mib |
|---|---|---|---|---|
| mdeberta | 6316.01 | 12 | 5115.53 | 1414.00 |
| phobert | 5374.95 | 12 | 3933.62 | 656.00 |
| videberta | 5477.23 | 12 | 2949.77 | 1050.00 |
| xlmr | 4428.66 | 12 | 4045.07 | 1200.00 |

Tổng xấp xỉ 21.597 giây forward cho 48 biểu diễn trong bảng chi phí B4. Đây là thời gian mã hóa đã ghi, không bao gồm toàn bộ fit và kiểm toán. Không cộng thời gian lặp khi dùng chung embedding. RAM và bộ nhớ GPU dự trữ có đơn vị MiB. Không có số vòng thực tế cho 12 cấu hình địa lý LR/HGB. Giao thức V2 của mDeBERTa nâng trần probe lên 5.000 sau lỗi First Raw 42. Ngoại lệ B3.4.1 riêng cho bảy ViDeBERTa và ba XLM-R.

## Khi điểm có thể đánh lừa

- PhoBERT fine-tuning địa lý seed 42 có AUC 0,513769→0,501627, xác suất gần hằng. Bốn lượt chẩn đoán G/H của ViDeBERTa không đạt bài thử ghi nhớ 16 dòng. Không đồng nhất lỗi tối ưu hoặc dự đoán gần hằng với hiệu quả bảo vệ.
- Trong 48 probe mã hôn nhân, 28 lượt thiếu ít nhất một lớp dự đoán. Không nhầm thiếu lớp với cờ collapse toàn phần. Full trung bình mười phương pháp dự đoán mã 1 khoảng 99,84%. BA gần 0,25 dù accuracy khoảng 0,67. Mã là danh nghĩa. [Theo lớp](../data/b4_per_class.csv).
- HGB Full có Brier địa lý 0,241932, giới 0,251146 và số dư 0,130756. Đọc cùng tỷ lệ lớp, log loss và AUC. Brier đo sai số xác suất, chưa chứng minh hiệu chuẩn hoàn hảo. Không có ECE đồng bộ cho mọi nhánh cũ. [Chỉ số phụ](../data/secondary.csv).
