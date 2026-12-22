# Đối chứng thăm dò · Vai trò của monthly_ir trong suy luận nhóm số dư

**Validation B3.2.** So sánh 12 lượt giữ monthly_ir thuộc nhánh chính với 12 lượt phụ bỏ trường này. Không tính nhánh phụ vào ma trận chính thức. Dùng cùng seed, mô hình, nhãn, dòng, điều kiện, thứ tự và cấu hình. Cả hai bỏ balance và balance_income_ratio trước xử lý học. Đã đối chiếu chính xác 11 trường chung sau biến đổi. Bỏ dữ liệu monthly_ir ở vị trí RNG cố định bằng đệm kỹ thuật rồi loại cột, nên không dịch nhiễu trường khác.

## 1. Hiệu AUC ghép cặp

ΔAUC monthly_ir = AUC có monthly_ir − AUC không có monthly_ir. Không nhầm với hiệu Full − Raw. Bảng ghi trung bình của ba seed và SD mẫu của hiệu.

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,900128 | 0,872329 | 0,027799 | 0,002445 |
| HGB | Raw | 0,900274 | 0,872358 | 0,027916 | 0,001917 |
| LR | Full | 0,897137 | 0,873294 | 0,023843 | 0,001749 |
| LR | Raw | 0,897184 | 0,873264 | 0,023920 | 0,001770 |

![Thay đổi AUC](runs/extended_attribute_b3_2/figures/monthly_ir.png)

Cả 12 hiệu đều dương, từ 0,02222 đến 0,03039. Mức giảm khi bỏ trường lớn hơn về trị tuyệt đối so với mức thay đổi AUC trung bình Raw–Full dưới 0,00015 của nhánh chính. Đây là hai phép so sánh khác nhau. Khi bỏ monthly_ir, AUC trung bình vẫn từ 0,8723 đến 0,8733. Chưa thể quy phần tín hiệu còn lại cho riêng nghề nghiệp hoặc biến cụ thể.

## 2. Chỉ số hỗ trợ

### Balanced Accuracy

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,813091 | 0,787169 | 0,025922 | 0,001516 |
| HGB | Raw | 0,814235 | 0,786829 | 0,027406 | 0,001560 |
| LR | Full | 0,812247 | 0,787487 | 0,024760 | 0,001488 |
| LR | Raw | 0,812728 | 0,787459 | 0,025269 | 0,001457 |

### F1

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,807119 | 0,777514 | 0,029605 | 0,004287 |
| HGB | Raw | 0,810665 | 0,780131 | 0,030535 | 0,001103 |
| LR | Full | 0,808750 | 0,780633 | 0,028117 | 0,003953 |
| LR | Raw | 0,809528 | 0,778929 | 0,030599 | 0,002136 |

### Brier Score

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,128327 | 0,144888 | -0,016561 | 0,001273 |
| HGB | Raw | 0,128208 | 0,144864 | -0,016656 | 0,000965 |
| LR | Full | 0,130113 | 0,144311 | -0,014199 | 0,001100 |
| LR | Raw | 0,130080 | 0,144326 | -0,014246 | 0,001117 |

### Log Loss

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,395901 | 0,442524 | -0,046624 | 0,004556 |
| HGB | Raw | 0,395629 | 0,442460 | -0,046831 | 0,003578 |
| LR | Full | 0,405409 | 0,440878 | -0,035469 | 0,003611 |
| LR | Raw | 0,405336 | 0,440918 | -0,035582 | 0,003591 |

### SD xác suất dương trong từng lượt

| Mô hình | Điều kiện | Có | Bỏ | Có − bỏ | SD hiệu |
|---|---|---|---|---|---|
| HGB | Full | 0,347464 | 0,322691 | 0,024773 | 0,000906 |
| HGB | Raw | 0,347427 | 0,322696 | 0,024732 | 0,000789 |
| LR | Full | 0,341589 | 0,323076 | 0,018513 | 0,000743 |
| LR | Raw | 0,341731 | 0,323205 | 0,018527 | 0,000719 |

Khi giữ monthly_ir, BA và F1 trung bình cao hơn, Brier và log loss thấp hơn. Chênh lệch Brier và log loss âm có lợi cho nhánh giữ trường. SD xác suất lớn hơn chỉ mô tả độ phân tán. Các ngưỡng quyết định được chọn riêng trên cùng validation nên BA và F1 chỉ dùng chẩn đoán.

## 3. Quan hệ với B3.1

Trong [B3.1](EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT.md), khóa có ≥ 20 dòng tham chiếu và ≥ 95% cùng lớp được chọn trên 32.000 dòng đầu train. Chúng phủ 3.365–3.440/16.000 dòng đối chứng nội bộ train, đúng 97,44–97,70% trong nhóm được phủ. Các con số này không đại diện toàn tập và không phải ROC-AUC validation. B3.2 dùng toàn validation của mỗi seed cho so sánh mô hình.

Quan sát phù hợp với monthly_ir mang tín hiệu mạnh. Không có bằng chứng mới trong pipeline cho thấy nó được tính trực tiếp từ balance, nhưng thiếu công thức sinh CSV nên chưa thể loại trừ nguồn phụ thuộc chung. Không diễn giải nhân quả, không gán đơn vị hoặc nghĩa nghiệp vụ chưa xác nhận. Không tính CI test, không tái dựng số dư, không đo trực tiếp hiệu quả Gaussian noise trên balance.

[12 lượt phụ](runs/extended_attribute_b3_2/ablation_12.csv) · [Hiệu từng cặp](runs/extended_attribute_b3_2/monthly_ir_paired.csv) · [Thông tin pipeline và xác suất](runs/extended_attribute_b3_2/validation_manifest.csv).
