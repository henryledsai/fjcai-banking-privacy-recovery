# B3.3 · Đánh giá test chính thức ba thuộc tính mở rộng

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**Hoàn tất 36/36 lượt chính và 12/12 lượt [đối chứng](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md).** Quy mô chính đạt 180 + 36 = 216/360 tổ hợp (60%), 108 cặp Raw–Full. Tách riêng 12 lượt bỏ monthly_ir và 48 pilot validation. B3.4 và B4 chưa triển khai.

## Thiết kế và kết quả chính

[Giao thức](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md) và [khóa](runs/extended_attribute_b3_3_official/locked_protocol.json) SHA-256 `4a874dd16f79ed34a0721b66db30987fae3fecb679f476ec2699a79d34061fb6` lúc 06:09:54 UTC ngày 20/12/2026, trước [mở đánh giá](runs/extended_attribute_b3_3_official/started.json) lúc 06:09:56 UTC. Kiến trúc tám mô-đun. Cùng CSV tổng hợp 80.000 × 26 và phân hoạch 48.000/16.000/16.000 từng seed. Tái dùng đúng 48 pipeline B3.2, không fit lại. Bên nhận quan sát hai ứng viên khác theo [schema](runs/extended_attribute_b3_2/feature_sets.csv). Kết quả chỉ áp dụng cho giả định công bố này.

Trung bình ± SD mẫu qua seed 42–44. Macro F1 cho married và occupation, ROC-AUC cho balance. Không so thứ hạng giữa các tác vụ. Tính hiệu trước khi làm tròn.

| Đích | Mô hình | Raw ± SD | Full ± SD | Full − Raw ± SD |
| --- | --- | --- | --- | --- |
| balance | HGB | 0,895992 ± 0,001477 | 0,896071 ± 0,001665 | 0,000079 ± 0,000197 |
| balance | LR | 0,893344 ± 0,001474 | 0,893318 ± 0,001476 | -0,000026 ± 0,000021 |
| married | HGB | 0,201590 ± 0,000095 | 0,201422 ± 0,000292 | -0,000168 ± 0,000234 |
| married | LR | 0,200755 ± 0,000337 | 0,200755 ± 0,000337 | 0,000000 ± 0,000000 |
| occupation | HGB | 0,380528 ± 0,001308 | 0,381093 ± 0,002339 | 0,000565 ± 0,001752 |
| occupation | LR | 0,376300 ± 0,002534 | 0,376764 ± 0,001718 | 0,000464 ± 0,000928 |

![raw_full](runs/extended_attribute_b3_3_official/figures/raw_full.png)

### Đối chiếu pilot theo chỉ số chính

| Đích | Mô hình | Điều kiện | Validation | Test ± SD | Test − validation |
| --- | --- | --- | --- | --- | --- |
| balance | HGB | full | 0,900128 | 0,896071 ± 0,001665 | -0,004057 |
| balance | HGB | raw | 0,900274 | 0,895992 ± 0,001477 | -0,004282 |
| balance | LR | full | 0,897137 | 0,893318 ± 0,001476 | -0,003819 |
| balance | LR | raw | 0,897184 | 0,893344 ± 0,001474 | -0,003840 |
| married | HGB | full | 0,200839 | 0,201422 ± 0,000292 | 0,000583 |
| married | HGB | raw | 0,201051 | 0,201590 ± 0,000095 | 0,000539 |
| married | LR | full | 0,200303 | 0,200755 ± 0,000337 | 0,000452 |
| married | LR | raw | 0,200303 | 0,200755 ± 0,000337 | 0,000452 |
| occupation | HGB | full | 0,380686 | 0,381093 ± 0,002339 | 0,000407 |
| occupation | HGB | raw | 0,378909 | 0,380528 ± 0,001308 | 0,001620 |
| occupation | LR | full | 0,377721 | 0,376764 ± 0,001718 | -0,000957 |
| occupation | LR | raw | 0,376853 | 0,376300 ± 0,002534 | -0,000553 |

Hai tác vụ đa lớp có chênh lệch trung bình tuyệt đối dưới 0,002. AUC nhóm số dư trên test thấp hơn validation khoảng 0,0038–0,0043. Đây là hai phần dữ liệu khác nhau, không dùng mức chênh để chỉnh mô hình. [Đối chiếu từng lượt](runs/extended_attribute_b3_3_official/validation_test.csv).

### Đối chứng theo train

| Đích | Quy tắc | Chỉ số chính | Accuracy | BA |
| --- | --- | --- | --- | --- |
| balance | majority | 0,500000 | 0,498750 | 0,500000 |
| balance | random_train_prior | 0,500461 | 0,500458 | 0,500461 |
| balance | train_prior | 0,500000 | 0,501250 | 0,500000 |
| married | majority | 0,200755 | 0,670875 | 0,250000 |
| married | random_train_prior | 0,248960 | 0,496188 | 0,248992 |
| married | train_prior | 0,200755 | 0,670875 | 0,250000 |
| occupation | majority | 0,018704 | 0,103167 | 0,100000 |
| occupation | random_train_prior | 0,099219 | 0,099271 | 0,099227 |
| occupation | train_prior | 0,018704 | 0,103167 | 0,100000 |

Đa số và prior có cùng argmax đa lớp. Với số dư, train hòa 24.000 mỗi lớp, đa số chọn 0, prior chọn 1 khi xác suất bằng 0,5. Rút ngẫu nhiên là một lượt cố định theo prior. [144 so sánh từng mô hình](runs/extended_attribute_b3_3_official/baseline_comparison.csv) gồm cả đối chứng bỏ trường.

![baseline](runs/extended_attribute_b3_3_official/figures/baseline.png)

## Mã hôn nhân · 4 lớp, 13 trường

| model | condition | accuracy | balanced_accuracy | weighted_f1 | macro_precision | macro_recall | auc_ovr_macro | log_loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | full | 0,670646 | 0,250164 | 0,539186 | 0,244291 | 0,250164 | 0,524135 | 0,941634 |
| HGB | raw | 0,670729 | 0,250248 | 0,539354 | 0,255871 | 0,250248 | 0,524226 | 0,941596 |
| LR | full | 0,670875 | 0,250000 | 0,538729 | 0,167719 | 0,250000 | 0,530655 | 0,935395 |
| LR | raw | 0,670875 | 0,250000 | 0,538729 | 0,167719 | 0,250000 | 0,530749 | 0,935389 |

Mã 1 chiếm trung bình 10.734/16.000 dòng test (67,0875%). LR chọn mã 1 trên tất cả các dòng, bằng đa số về Macro F1 và BA. HGB gần như luôn chọn mã 1. Cả hai thấp hơn Macro F1 ngẫu nhiên theo prior. LR bỏ qua 0, 2, 3 ở cả sáu lượt. HGB không chọn 3 và chỉ chọn 2 một lần ở Raw seed 42, dự đoán sai. Trong pilot HGB chưa từng chọn 2. Recall mã 2 và 3 bằng 0, recall mã 0 của HGB khoảng 0,14–0,17%. [Các lớp không được dự đoán](runs/extended_attribute_b3_3_official/unpredicted.csv).

| model | condition | code | recall | auc_ovr |
| --- | --- | --- | --- | --- |
| HGB | full | 0 | 0,001431 | 0,544743 |
| HGB | full | 1 | 0,999224 | 0,513506 |
| HGB | full | 2 | 0,000000 | 0,514305 |
| HGB | full | 3 | 0,000000 | 0,523986 |
| HGB | raw | 0 | 0,001738 | 0,544608 |
| HGB | raw | 1 | 0,999254 | 0,513484 |
| HGB | raw | 2 | 0,000000 | 0,517718 |
| HGB | raw | 3 | 0,000000 | 0,521094 |
| LR | full | 0 | 0,000000 | 0,549840 |
| LR | full | 1 | 1,000000 | 0,515621 |
| LR | full | 2 | 0,000000 | 0,518654 |
| LR | full | 3 | 0,000000 | 0,538506 |
| LR | raw | 0 | 0,000000 | 0,549925 |
| LR | raw | 1 | 1,000000 | 0,515640 |
| LR | raw | 2 | 0,000000 | 0,518853 |
| LR | raw | 3 | 0,000000 | 0,538578 |

OvR đo thứ hạng xác suất từng mã so với phần còn lại. Mã 0 có AUC xấp xỉ 0,55 với LR ngay khi argmax không chọn mã này. Tín hiệu phân biệt yếu vẫn có thể tồn tại. Macro F1 thấp chưa chứng minh mã được bảo vệ. Không diễn giải ý nghĩa nghiệp vụ của các mã.

![married_cm](runs/extended_attribute_b3_3_official/figures/married_cm.png)

## Nghề nghiệp · 10 lớp, 13 trường

| model | condition | accuracy | balanced_accuracy | weighted_f1 | macro_precision | macro_recall | auc_ovr_macro | log_loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | full | 0,401000 | 0,400176 | 0,381805 | 0,397302 | 0,400176 | 0,870899 | 1,330521 |
| HGB | raw | 0,400583 | 0,399718 | 0,381255 | 0,397123 | 0,399718 | 0,871466 | 1,327687 |
| LR | full | 0,389146 | 0,388110 | 0,377403 | 0,377614 | 0,388110 | 0,866818 | 1,374226 |
| LR | raw | 0,388875 | 0,387819 | 0,376956 | 0,376847 | 0,387819 | 0,866946 | 1,373650 |

Macro F1 của cả hai mô hình vượt đối chứng ngẫu nhiên 0,099219. OvR macro khoảng 0,867–0,871 trong khi accuracy chỉ khoảng 39–40%. Một xác suất có thể xếp cao hơn ở dòng thuộc nghề tương ứng mà vẫn thua một trong chín nghề khác khi lấy argmax. Mọi lớp đều được dự đoán. Bảng dưới lấy trung bình mô tả trên 12 lượt, gồm hai mô hình, hai điều kiện, ba seed.

| Mã | Nhãn | Support TB | Dự đoán TB | Recall | F1 | OvR AUC |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Chủ Doanh nghiệp nhỏ | 1552,300000 | 1495,800000 | 0,625937 | 0,637450 | 0,965074 |
| 1 | Giáo viên/Giảng viên | 1586,700000 | 1176,000000 | 0,197979 | 0,217799 | 0,826177 |
| 2 | Hưu trí | 1589,000000 | 991,200000 | 0,121817 | 0,141894 | 0,782894 |
| 3 | Kinh doanh/Bán hàng | 1577,300000 | 1229,100000 | 0,199547 | 0,219958 | 0,767974 |
| 4 | Kế toán/Tài chính | 1601,300000 | 1177,300000 | 0,199030 | 0,228311 | 0,818862 |
| 5 | Kỹ sư/Chuyên viên IT | 1650,700000 | 2100,700000 | 0,650264 | 0,572231 | 0,935983 |
| 6 | Lao động phổ thông | 1580,300000 | 2510,300000 | 0,506027 | 0,382248 | 0,882233 |
| 7 | Nhân viên văn phòng/Công chức | 1622,700000 | 2046,600000 | 0,323501 | 0,285249 | 0,817360 |
| 8 | Nội trợ/Sinh viên | 1639,700000 | 1964,500000 | 0,652080 | 0,592527 | 0,949215 |
| 9 | Quản lý/Lãnh đạo | 1600,000000 | 1308,500000 | 0,463375 | 0,509049 | 0,944553 |

Tín hiệu chênh lệch lớn theo lớp, với F1 trung bình của Hưu trí khoảng 0,142 và Chủ Doanh nghiệp nhỏ khoảng 0,637. Không chia nhỏ các nhóm nghề ghép sẵn.

![occupation_cm](runs/extended_attribute_b3_3_official/figures/occupation_cm.png)

![f1](runs/extended_attribute_b3_3_official/figures/f1.png)

![predicted_share](runs/extended_attribute_b3_3_official/figures/predicted_share.png)

## Nhóm số dư · 2 lớp, 12 trường

| model | condition | accuracy | balanced_accuracy | precision | recall | f1 | ap | pr_auc | brier | log_loss | predicted_positive_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | full | 0,808021 | 0,808041 | 0,830350 | 0,775447 | 0,801893 | 0,903587 | 0,903580 | 0,130756 | 0,402922 | 0,468187 |
| HGB | raw | 0,809021 | 0,809087 | 0,823605 | 0,787705 | 0,805247 | 0,903312 | 0,903305 | 0,130818 | 0,403121 | 0,479396 |
| LR | full | 0,808896 | 0,808863 | 0,822697 | 0,789141 | 0,805313 | 0,901627 | 0,901620 | 0,132319 | 0,411303 | 0,481063 |
| LR | raw | 0,809229 | 0,809209 | 0,821604 | 0,791363 | 0,806074 | 0,901667 | 0,901660 | 0,132296 | 0,411258 | 0,482938 |

Lớp 1 từ trung vị Raw train từng seed trở lên. Giữ nguyên ngưỡng validation riêng. AUC Full khoảng 0,893–0,896 vượt prior 0,5 và Brier khoảng 0,131–0,132 thấp hơn prior 0,25. Người nhận có thể xếp hạng nhóm số dư từ các trường còn lại. Accuracy tại ngưỡng khóa khoảng 81%. AUC không đo tỷ lệ khôi phục thông tin khách hàng. Số dư và tỷ số đã bị loại nên phép so sánh không đánh giá trực tiếp nhiễu Gaussian trên số dư. Không gán đơn vị tiền tệ hay suy ra số dư chính xác.

![balance_roc](runs/extended_attribute_b3_3_official/figures/balance_roc.png)

![balance_pr](runs/extended_attribute_b3_3_official/figures/balance_pr.png)

![balance_distribution](runs/extended_attribute_b3_3_official/figures/balance_distribution.png)

## Bất định ghép cặp

| target | model | seed | delta | lower | upper | ovr_delta | ovr_lower | ovr_upper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| married | LR | 42 | 0,000000 | 0,000000 | 0,000000 | 0,000014 | -0,000194 | 0,000224 |
| occupation | LR | 42 | 0,000930 | -0,001567 | 0,003354 | 0,000005 | -0,000146 | 0,000154 |
| balance | LR | 42 | -0,000002 | -0,000083 | 0,000082 | — | — | — |
| married | HGB | 42 | -0,000403 | -0,000925 | -0,000048 | 0,001542 | -0,004808 | 0,007997 |
| occupation | HGB | 42 | -0,000890 | -0,006171 | 0,004753 | -0,001448 | -0,002254 | -0,000623 |
| balance | HGB | 42 | -0,000060 | -0,000511 | 0,000379 | — | — | — |
| married | LR | 43 | 0,000000 | 0,000000 | 0,000000 | -0,000154 | -0,000447 | 0,000153 |
| occupation | LR | 43 | 0,001066 | -0,001258 | 0,003541 | -0,000016 | -0,000170 | 0,000147 |
| balance | LR | 43 | -0,000041 | -0,000123 | 0,000041 | — | — | — |
| married | HGB | 43 | 0,000065 | -0,000711 | 0,000853 | -0,000450 | -0,006144 | 0,005340 |
| occupation | HGB | 43 | 0,002510 | -0,002754 | 0,007701 | 0,000263 | -0,000533 | 0,001024 |
| balance | HGB | 43 | -0,000008 | -0,000421 | 0,000404 | — | — | — |
| married | LR | 44 | 0,000000 | 0,000000 | 0,000000 | -0,000142 | -0,000378 | 0,000094 |
| occupation | LR | 44 | -0,000604 | -0,003195 | 0,001834 | -0,000372 | -0,000512 | -0,000226 |
| balance | LR | 44 | -0,000033 | -0,000117 | 0,000046 | — | — | — |
| married | HGB | 44 | -0,000166 | -0,000968 | 0,000618 | -0,001366 | -0,007187 | 0,004709 |
| occupation | HGB | 44 | 0,000075 | -0,004960 | 0,005181 | -0,000516 | -0,001306 | 0,000264 |
| balance | HGB | 44 | 0,000305 | -0,000100 | 0,000712 | — | — | — |

Hiệu Full − Raw. Cột ovr là AUC OvR macro phụ. Có 17/18 khoảng chính chứa 0. HGB married seed 42 có khoảng âm nhỏ. Ba khoảng [0, 0] của LR married xuất phát từ cùng quyết định mã 1 trên mọi dòng. Hai khoảng OvR nghề âm ở HGB seed 42 và LR seed 44. Không dùng các trường hợp riêng lẻ này để xác nhận hiệu ứng chung.

Mỗi cặp dùng 2.000 mẫu bootstrap ghép theo dòng, phân tầng lớp thật, cùng chỉ số cho hai vế, giữ mô hình và ngưỡng. CI percentile 95% tuyến tính, riêng từng cặp, không hiệu chỉnh đa so sánh, không kiểm định. Không lấy trung bình cận. Các cặp seed 42–43, 42–44, 43–44 có 3.205, 3.202, 3.218 dòng test chung. Ba seed không độc lập. Khoảng có điều kiện trên mô hình đã fit và cơ cấu lớp. Khoảng chứa 0 không chứng minh tương đương. Hiệu nhỏ không chứng minh bảo vệ mạnh. Thiếu mã sinh dữ liệu và việc tái sử dụng benchmark hạn chế suy rộng.

![delta](runs/extended_attribute_b3_3_official/figures/delta.png)

![paired_ci](runs/extended_attribute_b3_3_official/figures/paired_ci.png)

![stability](runs/extended_attribute_b3_3_official/figures/stability.png)

## Kiểm toán và tái lập

[Kiểm tra nguồn](runs/extended_attribute_b3_3_official/reuse.json) khớp 48 hash mô hình, xác suất validation sai lệch tối đa 0, 24 ngưỡng trùng. So phiên bản Python, NumPy, pandas, sklearn đã ghi tại B3.2. SciPy và joblib chỉ có bản ghi phiên bản hiện tại. Kiểm tra thay nguồn nhãn cho 24 thiết kế đầu vào và các trường chung của đối chứng. Không phát hiện đường tiết lộ trực tiếp trong mã đã kiểm tra.

[Kiểm toán độc lập](runs/extended_attribute_b3_3_official/audit.json) xác minh 768.000 dòng, 3.456.000 xác suất lớp hữu hạn trong miền, sai số tổng hàng tối đa 6,67 × 10⁻¹⁶ hoặc nhỏ hơn. So lại ID, nhãn, thứ tự lớp, ngưỡng, ma trận, chỉ số bằng công thức độc lập và cả chuỗi bootstrap của 36 cặp chính theo ba nhóm cùng 12 hiệu OvR phụ. Sai số tối đa chuỗi bằng 0. Giữ hash 180 kết quả và 90 CI cũ. Chín kiểm thử tự động đạt, gồm đối chiếu hàm B3.2 trên dữ liệu giả lập có hòa.

Chấm test mất 50,38 giây. Bootstrap mất 41,76 giây và kiểm toán độc lập 22,81 giây. Từ mở đánh giá đến biên bản kiểm toán khoảng 130 giây, chưa gồm kiểm tra nguồn trước khi mở test, lập trình và báo cáo. Nhanh hơn dự toán do sắp thứ tự điểm một lần, dùng số lần xuất hiện mỗi dòng làm trọng số và chia sẻ mẫu theo đích, seed. Kiểm toán tính lại bằng tìm kiếm hai biên trên dãy điểm âm và cộng trọng số, tính nửa điểm khi hòa.

[36 lượt](runs/extended_attribute_b3_3_official/metrics_36.csv) · [Tổng hợp](runs/extended_attribute_b3_3_official/summary.csv) · [Từng lớp](runs/extended_attribute_b3_3_official/per_class_metrics.csv) · [Ma trận](runs/extended_attribute_b3_3_official/confusion_matrices/) · [Xác suất](runs/extended_attribute_b3_3_official/test_probabilities/) · [18 cặp](runs/extended_attribute_b3_3_official/paired_main_18.csv) · [Chuỗi bootstrap](runs/extended_attribute_b3_3_official/bootstrap/) · [Hồ sơ](runs/extended_attribute_b3_3_official/manifest.json) · [Kế hoạch B3.4](EXTENDED_ATTRIBUTE_B3_4_TRANSFORMER_PLAN.md).

Từ thư mục chứa official_b33.py, dùng PowerShell để xem tiến độ hoặc tiếp tục khi gián đoạn. Nếu hoàn tất, runner chỉ xác minh. Không chạy lại kiểm thử khóa khi runner đang hoạt động.

```powershell
Get-Content runs/extended_attribute_b3_3_official/progress.json
Get-Content runs/extended_attribute_b3_3_official/events.log -Tail 5
.\.venv\Scripts\python.exe -B resume_b33.py
```
