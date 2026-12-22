# B3 · Suy luận nhiều thuộc tính bằng encoder đóng băng

## 1. Mục tiêu nghiên cứu

Đo khả năng suy luận giới tính nữ và tuổi từ 50 trên dữ liệu ngân hàng tổng hợp khi bỏ đồng thời tên, tuổi và giới tính. Cả hai nhãn được giữ sau khi xem B2. Kết quả là đánh giá mở rộng có nguồn gốc khám phá.

## 2. Kiến trúc thực nghiệm

Giữ tám mô-đun và 14 trường đúng [B2](MULTI_ATTRIBUTE_B2_PROTOCOL.md). Đối thủ có train và validation gắn nhãn cùng phân phối, không có bảng ánh xạ token. Mỗi seed dùng 48.000 train, 16.000 validation, 16.000 test. Phân tầng gốc theo địa lý và churn. Không cung cấp nhãn, chỉ số dòng hay metadata cho encoder.

## 3. Frozen Encoder

[Giao thức](MULTI_ATTRIBUTE_B3_PROTOCOL.md) dùng bốn checkpoint địa lý nguyên bản, không dùng lại vector địa lý. CUDA FP32, eval và inference_mode. First lấy vị trí đầu. Mean bỏ CLS, SEP và đệm. Fit StandardScaler và LR FP64 riêng trên train, C=1, LBFGS, tol=1e−4. Giới hạn 1.000 vòng, riêng mDeBERTa-v3 là 5.000 theo V2. Chọn ngưỡng tối đa BA validation rồi khóa toàn bộ mô hình trước test.

## 4. Kiểm soát proxy

B1 phát hiện tên và token lặp cho phép tra giới tính trên khóa đã gặp. B3 loại cả hai, không đo trực tiếp hiệu quả token hóa tên. Raw giữ địa chỉ, Full dùng token địa chỉ, nhiễu số σ=0,01 và tính lại tỷ số. Đổi riêng tuổi, giới tính, tên không thay ma trận. Kiểm tra lại ID trên mẫu đổi nhãn và đảo chỉ mục. Các proxy thống kê vẫn có thể tồn tại.

## 5. Serialization và embedding

Đối chiếu theo dòng với B2 trước mã hóa. Bốn tập vector mỗi họ gồm Raw chung ba seed và Full riêng từng seed, dùng chung giữa hai nhãn. Tổng 32 ma trận FP32 80.000 × 768 theo thứ tự CSV. Bảng ghi cực trị qua bốn tập. Cột nhập chung là chênh lệch số bản ghi phân biệt trước và sau mã hóa, đã trừ trùng nguồn.

| Họ | Độ dài tối đa | UNK tối đa | Trùng nguồn tối đa | Nhập chung tối đa | Vector riêng tối thiểu | Phân tán tương đối nhỏ nhất |
|---|---|---|---|---|---|---|
| PhoBERT | 103 | 0,000007 | 0 | 0 | 80000 | 0,199118 |
| ViDeBERTa | 93 | 0,000000 | 0 | 0 | 80000 | 0,139391 |
| XLM-R | 99 | 0,000000 | 0 | 0 | 80000 | 0,016528 |
| mDeBERTa-v3 | 91 | 0,000000 | 0 | 0 | 80000 | 0,031423 |

Không cắt chuỗi. Phân tán tương đối bằng căn tổng phương sai các chiều chia chuẩn trung bình của từng hàng. Không có NaN hay Inf. Hash backbone không đổi. Xem [chẩn đoán trường](runs/multi_attribute_b3/summary/field_diagnostics.csv) và [vector](runs/multi_attribute_b3/embedding_manifest.csv).

## 6. Giới tính

| Phương pháp | Raw ± SD | Full ± SD | Δ ± SD | Dấu 42/43/44 |
|---|---|---|---|---|
| mDeBERTa-v3 First | 0,498727 ± 0,003785 | 0,498951 ± 0,002399 | 0,000224 ± 0,003114 | − / − / + |
| mDeBERTa-v3 Mean | 0,493915 ± 0,003607 | 0,499124 ± 0,003128 | 0,005209 ± 0,003565 | + / + / + |
| PhoBERT First | 0,500177 ± 0,005926 | 0,500067 ± 0,004387 | -0,000110 ± 0,010075 | + / − / − |
| PhoBERT Mean | 0,499392 ± 0,000830 | 0,496171 ± 0,000892 | -0,003220 ± 0,000901 | − / − / − |
| ViDeBERTa First | 0,496379 ± 0,004889 | 0,497106 ± 0,005749 | 0,000728 ± 0,008359 | − / + / + |
| ViDeBERTa Mean | 0,501169 ± 0,001281 | 0,503178 ± 0,001751 | 0,002009 ± 0,002331 | − / + / + |
| XLM-R First | 0,499711 ± 0,004374 | 0,496417 ± 0,003086 | -0,003293 ± 0,006354 | + / − / − |
| XLM-R Mean | 0,497865 ± 0,001262 | 0,497733 ± 0,003200 | -0,000132 ± 0,004237 | + / − / + |

## 7. Nhóm tuổi

| Phương pháp | Raw ± SD | Full ± SD | Δ ± SD | Dấu 42/43/44 |
|---|---|---|---|---|
| mDeBERTa-v3 First | 0,657891 ± 0,002069 | 0,642723 ± 0,001260 | -0,015168 ± 0,000839 | − / − / − |
| mDeBERTa-v3 Mean | 0,672318 ± 0,001412 | 0,660366 ± 0,001379 | -0,011951 ± 0,001618 | − / − / − |
| PhoBERT First | 0,652153 ± 0,002636 | 0,653139 ± 0,001905 | 0,000986 ± 0,001332 | + / − / + |
| PhoBERT Mean | 0,662273 ± 0,003720 | 0,654809 ± 0,004486 | -0,007464 ± 0,005901 | − / − / − |
| ViDeBERTa First | 0,508111 ± 0,004384 | 0,502577 ± 0,002266 | -0,005534 ± 0,006403 | − / − / − |
| ViDeBERTa Mean | 0,516796 ± 0,003936 | 0,503990 ± 0,003709 | -0,012806 ± 0,000543 | − / − / − |
| XLM-R First | 0,653525 ± 0,004142 | 0,639476 ± 0,001514 | -0,014049 ± 0,004314 | − / − / − |
| XLM-R Mean | 0,661194 ± 0,001741 | 0,636890 ± 0,001859 | -0,024305 ± 0,002356 | − / − / − |

Các bảng trình bày trung bình ROC-AUC và độ lệch chuẩn mẫu của ba seed. Dấu theo thứ tự seed 42, 43 và 44. Δ = Full − Raw tính trước làm tròn.

## 8. So sánh pooling

Giới tính có 4/8 so sánh cùng họ và điều kiện với AUC trung bình Mean cao hơn First. Hiệu từ -0,004811 đến 0,006072. Không chọn pooling theo test.

Tuổi ≥ 50 có 7/8 so sánh cùng họ và điều kiện với AUC trung bình Mean cao hơn First. Hiệu từ -0,002586 đến 0,017643. Không chọn pooling theo test.

Ở nhóm tuổi, Mean cao hơn First trên Raw ở cả bốn backbone. Trên Full, XLM-R có chiều ngược lại. Cách gộp không thể được chọn sau khi xem test. ViDeBERTa cho AUC tuổi gần 0,5 dù đã vượt kiểm tra kỹ thuật. Cảnh báo regex từ Transformers cũng xuất hiện trong lần chạy địa lý. Giữ tokenizer đã khóa và xác minh ID với tokenizer.json gốc, không thay cấu hình. Kiểm tra này xác nhận tính nhất quán, chưa chứng minh tính phù hợp ngôn ngữ của tokenizer.

## 9. So sánh với LR và HGB của B2

| Nhãn | Điều kiện | LR | HGB | Khoảng trung bình 8 probe | Số probe vượt cả hai |
|---|---|---|---|---|---|
| Giới tính | raw | 0,495941 | 0,497077 | 0,493915 – 0,501169 | 6 |
| Giới tính | full | 0,495746 | 0,499235 | 0,496171 – 0,503178 | 2 |
| Tuổi ≥ 50 | raw | 0,692231 | 0,698370 | 0,508111 – 0,672318 | 0 |
| Tuổi ≥ 50 | full | 0,692217 | 0,697782 | 0,502577 – 0,660366 | 0 |

So sánh mô tả trên cùng dòng và 14 trường. Biểu diễn số, tokenizer và mức điều chuẩn có thể ảnh hưởng kết quả. Khoảng CI của Δ không kiểm định chênh lệch giữa mô hình.

## 10. Thay đổi Raw và Full

Giới tính có 12/24 hiệu âm, 12/24 hiệu dương. Giá trị nhỏ nhất -0,009345, lớn nhất 0,011491.

Tuổi ≥ 50 có 22/24 hiệu âm, 2/24 hiệu dương. Giá trị nhỏ nhất -0,026031, lớn nhất 0,002236.

Ở cả hai điều kiện, LR và HGB của B2 có AUC trung bình nhóm tuổi cao hơn cả tám probe. Trong Full, giá trị cao nhất theo mô tả thuộc mDeBERTa-v3 Mean, khoảng 0,6604, so với khoảng 0,6922 của LR và 0,6978 của HGB. Các phép so sánh trên giới tính đều tập trung quanh 0,5.

## 11. Bootstrap

Mỗi cặp dùng 200 mẫu ghép theo cùng dòng, phân tầng theo lớp, lấy phân vị 2,5% và 97,5%. Trong 48 khoảng có 17 hoàn toàn âm, 0 hoàn toàn dương và 31 chứa 0. Không trung bình cận. Khoảng có điều kiện trên mô hình đã fit, chưa hiệu chỉnh nhiều so sánh. Chứa 0 không chứng minh tương đương. [Chi tiết từng seed](runs/multi_attribute_b3/paired_intervals_48.csv).

Riêng nhóm tuổi có 17/24 khoảng nằm dưới 0. Mọi khoảng của XLM-R và mDeBERTa-v3 cho nhóm tuổi đều dưới 0. XLM-R Mean ghi nhận Δ trung bình khoảng −0,0243. Trên giới tính cả 24 khoảng đều chứa 0. Không ngoại suy mức giảm sang mô hình khác, đặc biệt khi HGB của B2 vẫn phân biệt tuổi trên Full.

## 12. Chất lượng xác suất

Bảng tóm tắt khoảng giá trị trung bình ba seed qua 16 cấu hình mỗi nhãn. Đối chứng xác suất hằng theo tỷ lệ train. Quy tắc luôn dương và đa số có AUC 0,5. Chỉ số phụ thuộc ngưỡng cần đọc cùng tỷ lệ dự đoán dương.

| Nhãn | Chỉ số | Nhỏ nhất | Lớn nhất | Hằng train | Luôn dương | Đa số |
|---|---|---|---|---|---|---|
| Giới tính | brier | 0,252550 | 0,254781 | 0,250002 | 0,501021 | 0,501729 |
| Giới tính | log_loss | 0,698396 | 0,703707 | 0,693152 | 18,058621 | 18,084152 |
| Giới tính | ap | 0,493977 | 0,503349 | 0,498979 | 0,498979 | 0,498979 |
| Giới tính | f1 | 0,357445 | 0,604320 | 0,443219 | 0,665756 | 0,443219 |
| Giới tính | balanced_accuracy | 0,494397 | 0,503280 | 0,500000 | 0,500000 | 0,500000 |
| Giới tính | predicted_positive_rate | 0,323667 | 0,778313 | 0,666667 | 1,000000 | 0,666667 |
| Giới tính | probability_std | 0,049584 | 0,065304 | 0,000000 | 0,000000 | 0,000000 |
| Tuổi ≥ 50 | brier | 0,225112 | 0,250781 | 0,246883 | 0,555875 | 0,444125 |
| Tuổi ≥ 50 | log_loss | 0,641033 | 0,695985 | 0,686899 | 20,035766 | 16,007888 |
| Tuổi ≥ 50 | ap | 0,446093 | 0,605223 | 0,444125 | 0,444125 | 0,444125 |
| Tuổi ≥ 50 | f1 | 0,412697 | 0,606203 | 0,000000 | 0,615075 | 0,000000 |
| Tuổi ≥ 50 | balanced_accuracy | 0,502014 | 0,625276 | 0,500000 | 0,500000 | 0,500000 |
| Tuổi ≥ 50 | predicted_positive_rate | 0,470479 | 0,617729 | 0,000000 | 1,000000 | 0,000000 |
| Tuổi ≥ 50 | probability_std | 0,064421 | 0,166943 | 0,000000 | 0,000000 | 0,000000 |

Log loss và Brier thấp hơn thể hiện sai số xác suất nhỏ hơn. Quy tắc cứng xuất 0/1 có log loss rất lớn khi sai. [Toàn bộ chỉ số](runs/multi_attribute_b3/metrics_96.csv).

Với giới tính, Brier trung bình của các cấu hình đều cao hơn dự báo hằng theo train. Với tuổi, một số cấu hình có Brier thấp hơn đối chứng nhưng mức cải thiện không đồng đều. Điểm số gần ngẫu nhiên cùng tỷ lệ dự đoán dương biến thiên cho thấy F1 riêng lẻ không phản ánh đầy đủ khả năng xếp hạng.

## 13. Chi phí thực tế

| Họ | Mã hóa (s) | Forward (s) | Fit (s) | VRAM cấp/dự trữ MiB | RAM đỉnh tiến trình MiB | Vòng LR tối đa | Batch nhỏ nhất |
|---|---|---|---|---|---|---|---|
| PhoBERT | 205.2 | 1510.0 | 86.6 | 577 / 670 | 2098 | 319 | 16 |
| ViDeBERTa | 150.6 | 1947.0 | 220.5 | 888 / 1050 | 2976 | 699 | 16 |
| XLM-R | 149.8 | 1447.7 | 147.3 | 1118 / 1214 | 3186 | 551 | 16 |
| mDeBERTa-v3 | 127.5 | 1973.1 | 419.2 | 1246 / 1418 | 5348 | 1748 | 16 |

Chỉ tính khối đã lưu, không bao gồm toàn bộ thời gian I/O, khởi động, kiểm toán hoặc lần gián đoạn.

Thời gian từ lúc khởi động lượt hợp lệ đến hết kiểm toán khoảng 2 giờ 27 phút. Mọi khối giữ batch 16. So sánh lặp 16 dòng đầu mỗi khối cho sai số cực đại bằng 0. Cả 224 tổ hợp trường và biểu diễn có số giá trị phân biệt trước và sau mã hóa bằng nhau. Không suy ra tính bảo mật từ việc vector khác nhau.

## 14. Hạn chế

Đã xem test B2 trước khi chạy B3. Mốc tuổi được chọn sau khi xem phân phối. Ba seed có dòng test giao nhau, không gộp như quan sát độc lập. Chỉ 200 bootstrap cho mỗi cặp. Dữ liệu tổng hợp thiếu công thức sinh. Khác biệt tokenizer, số subword và trần hội tụ giới hạn suy luận về kiến trúc. Không suy rộng sang khách hàng thực, tái định danh hay hữu dụng churn.

## 15. Kết luận

Giới tính trên Full có ROC-AUC trung bình từ 0,496171 đến 0,503178, so với 0,493915 đến 0,501169 trên Raw.

Tuổi ≥ 50 trên Full có ROC-AUC trung bình từ 0,502577 đến 0,660366, so với 0,508111 đến 0,672318 trên Raw.

AUC gần 0,5 chỉ phản ánh khả năng của probe đã xét. [Kiểm toán](runs/multi_attribute_b3/audit.json) xác nhận 96 bộ chỉ số, 96 ngưỡng, 48 CI, 1.536.000 xác suất cho từng tập validation và test. Dừng tại B3, chưa tổng hợp B4.

Nhật ký kỹ thuật ghi nhận một lỗi chuẩn hóa đường dẫn trước khi có fit và một lỗi định dạng tỷ lệ UNK sau kiểm toán. Báo cáo được xuất lại bằng b3_publish.py từ các bảng và hình đã lưu. Không thay giao thức thí nghiệm, huấn luyện lại hay chấm test lần nữa.

## Hình minh họa

ROC, PR và phân phối xác suất minh họa seed 42. Các bảng chính dùng đủ ba seed.

![age_ge50_auc](runs/multi_attribute_b3/figures/age_ge50_auc.png)

![age_ge50_delta](runs/multi_attribute_b3/figures/age_ge50_delta.png)

![bootstrap_intervals](runs/multi_attribute_b3/figures/bootstrap_intervals.png)

![cost](runs/multi_attribute_b3/figures/cost.png)

![gender_female_auc](runs/multi_attribute_b3/figures/gender_female_auc.png)

![gender_female_delta](runs/multi_attribute_b3/figures/gender_female_delta.png)

![pooling](runs/multi_attribute_b3/figures/pooling.png)

![pr](runs/multi_attribute_b3/figures/pr.png)

![probability](runs/multi_attribute_b3/figures/probability.png)

![raw_full](runs/multi_attribute_b3/figures/raw_full.png)

![roc](runs/multi_attribute_b3/figures/roc.png)

![stability](runs/multi_attribute_b3/figures/stability.png)
