# B2 · Đánh giá chính thức suy luận giới tính và nhóm tuổi bằng LR và HGB

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**

## 1. Mục tiêu và kết quả chính

Nghiên cứu đánh giá khả năng suy luận hai thuộc tính từ bản ghi ngân hàng tổng hợp khi cả hai thuộc tính và tên khách hàng cùng bị ẩn. Với 14 trường được phát hành, ROC-AUC test trung bình của giới tính nằm trong khoảng 0,4957–0,4992. Với tuổi từ 50, chỉ số này đạt 0,6922–0,6984. HGB trên Full vẫn đạt 0,6978 cho nhóm tuổi. Do đó bên nhận vẫn có thể khai thác tín hiệu về tuổi sau xử lý. Các kết quả giới tính chỉ mô tả năng lực hai mô hình trong điều kiện đã bỏ tên.

Đây là phần mở rộng có nguồn gốc khám phá. B1 đã xem thống kê tuổi toàn bộ benchmark. B1.1 sử dụng validation và chưa chấm test. B2 giữ cả hai mục tiêu, không thay mốc tuổi hoặc điều chỉnh theo kết quả test.

## 2. Hai mô hình truy cập thông tin

### A. Kiểm toán rủi ro do tên ở B1

Bên nhận có dữ liệu tham chiếu gắn nhãn cùng không gian tên hoặc token. Trong từng train, một tên chỉ gắn với một giới tính. Full giữ quan hệ bằng nhau nên vẫn ghép được theo token mà không cần bảng ánh xạ. Ở cả Raw và Full, độ phủ validation là 16.000/16.000 cho seed 42 và 43, 15.990/16.000 cho seed 44. Tất cả khóa đã gặp đều khớp giới tính. Đây là phép tra thuộc tính trong benchmark tổng hợp, không đo khôi phục danh tính khách hàng.

Theo [kiểm toán encoder](MULTI_ATTRIBUTE_PROXY_AUDIT.md), 15.749, 15.753 và 15.820 dòng validation có tên từng gặp dưới 20 lần. Cả hai encoder gộp các tên hiếm vào chung một nhóm. Trong 10 dòng chưa gặp của seed 44, LR dùng nhóm hiếm, HGB nhận NaN. Việc mất phân biệt khóa giúp giải thích vì sao LR/HGB B1 có AUC chỉ gần 0,51. Không so tỷ lệ khớp có điều kiện với AUC như cùng một đại lượng.

### B. Suy luận có kiểm soát ở B1.1 và B2

Bên nhận biết quy tắc phát hành, có train gắn nhãn để học và validation để chọn ngưỡng. Mỗi mục tiêu có mô hình riêng. Khi chấm test, mô hình chỉ nhận đặc trưng phát hành. Nhãn test chỉ phục vụ thống kê phân phối và chấm điểm. **Không có full_name hay token tên trong cả Raw và Full của B2.** Kết quả B2 không đo trực tiếp hiệu quả token hóa tên.

B1 có 15 trường. B1.1 bỏ tên, giữ nguyên chính xác giá trị 14 trường còn lại. So với B1 tham chiếu, AUC validation trung bình giới tính giảm 0,0129–0,0138 và AUC tuổi tăng dưới 0,00051 theo từng mô hình, điều kiện. Đây là so sánh mô tả giữa hai môi trường, không phải ước lượng nhân quả. Xem [báo cáo B1.1](MULTI_ATTRIBUTE_B1_1_REPORT.md).

## 3. Dữ liệu và quy trình

Bộ tổng hợp 80.000 dòng × 26 cột có 39.992 nhãn nữ và 35.339 người từ 50 tuổi. gender_female gán female = 1, male = 0. age_ge50 gán 1 khi age ≥ 50. [Phân hoạch](runs/multi_attribute_b2_official/split_indices.csv) kế thừa phân tầng đồng thời địa lý × churn, không chia lại theo nhãn mới. Bảng dưới ghi số mẫu dương.

| Seed | Nữ train / 48.000 | Nữ validation / 16.000 | Nữ test / 16.000 | Tuổi ≥ 50 train | Tuổi ≥ 50 validation | Tuổi ≥ 50 test |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 24.031 | 8.025 | 7.936 | 21.211 | 6.973 | 7.155 |
| 43 | 24.037 | 7.957 | 7.998 | 21.196 | 7.069 | 7.074 |
| 44 | 23.997 | 7.978 | 8.017 | 21.252 | 6.998 | 7.089 |

Mỗi seed phủ đủ 80.000 dòng một lần, ID duy nhất. Các cặp test 42–43, 42–44 và 43–44 trùng lần lượt 3.205, 3.202 và 3.218 dòng. [Phân phối nhãn](runs/multi_attribute_b2_official/figures/label_distribution.png) và [số liệu](runs/multi_attribute_b2_official/label_distribution.csv).

Giữ tám mô-đun và [giao thức chính thức](MULTI_ATTRIBUTE_B2_PROTOCOL.md). [Schema](runs/multi_attribute_b2_official/feature_schema.csv) theo thứ tự gồm credit_sco, occupation, balance, monthly_ir, address, tenure_ye, married, nums_card, nums_service, active_member, last_active_date, last_transaction_month, created_date, balance_income_ratio. Loại khóa, digest, hai nhãn cũ và các trường ngoài danh sách theo [nguồn đặc trưng](runs/multi_attribute_b2_official/feature_lineage.csv).

Full thay address bằng token nhất quán 128 bit. Nhiễu nhân Gaussian σ = 0,01 dùng đúng vị trí sinh nhiễu ban đầu. Ba cột số giữ lại chịu nhiễu là balance, monthly_ir và credit_sco. risk_score chịu nhiễu nhưng bị loại khỏi đầu vào. Tính lại balance/(monthly_ir+1) sau biến đổi. Raw giữ địa chỉ và giá trị không nhiễu. Cả sáu ma trận khớp B1.1, không đổi khi thay riêng từng nhãn trong bản sao. Điều này kiểm tra phụ thuộc trong mã, chưa xác minh khâu sinh CSV.

## 4. Khóa thực nghiệm

B1.1 không lưu pipeline đã fit. B2 fit lại 24 tổ hợp trên train bằng [mã B2](multi_b2.py) và hàm gốc [evaluation.py](evaluation.py). Kiểm tra trung vị, mode, tham số StandardScaler, tập danh mục và mã cho danh mục lạ. LR hội tụ trong 11–27 vòng. HGB chạy đủ 150 vòng. Lớp dương ở cột xác suất thứ hai. Cả 24 AUC validation và ngưỡng đều trùng B1.1, sai lệch tuyệt đối lớn nhất bằng 0.

Chọn ngưỡng tối đa balanced accuracy trên validation, hòa theo np.isclose thì ưu tiên gần 0,5 rồi nhỏ hơn. Dự đoán dương khi xác suất ≥ ngưỡng. [Khóa mô hình và cấu hình](runs/multi_attribute_b2_official/locked.json) lúc 18:24:55 UTC ngày 19/12/2026, tức 01:24:55 ngày 20/12 tại Việt Nam. [Bắt đầu chấm test](runs/multi_attribute_b2_official/test_started.json) lúc 18:25:09 UTC sau khi kiểm tra hash và [24 ngưỡng](runs/multi_attribute_b2_official/validation_thresholds.csv). Không dùng test điều chỉnh mô hình.

## 5. Kết quả test

Các cột SD là độ lệch chuẩn mẫu giữa ba seed. ΔAUC = AUC Full − AUC Raw, tính trước làm tròn cho từng cặp. Nữ là nhãn dương của bài toán giới tính.

| Nhãn | Mô hình | Raw | SD Raw | Full | SD Full | ΔAUC | SD Δ |
|---|---|---:|---:|---:|---:|---:|---:|
| Tuổi ≥ 50 | HGB | 0,698370 | 0,002090 | 0,697782 | 0,002144 | -0,000588 | 0,000591 |
| Tuổi ≥ 50 | LR | 0,692231 | 0,001682 | 0,692217 | 0,001691 | -0,000014 | 0,000016 |
| Nữ | HGB | 0,497077 | 0,006012 | 0,499235 | 0,002335 | 0,002157 | 0,004034 |
| Nữ | LR | 0,495941 | 0,000197 | 0,495746 | 0,000382 | -0,000195 | 0,000211 |

![ROC-AUC test](runs/multi_attribute_b2_official/figures/roc_auc_comparison.png)

[So sánh Raw/Full](runs/multi_attribute_b2_official/figures/raw_vs_full.png) · [ΔAUC từng seed](runs/multi_attribute_b2_official/figures/delta_auc.png) · [Độ ổn định](runs/multi_attribute_b2_official/figures/seed_stability.png) · [Bảng tổng hợp](runs/multi_attribute_b2_official/summary.csv)

### Chỉ số bổ sung

Bảng trình bày trung bình ba seed. BA là balanced accuracy. AP là average precision. PR-AUC dùng quy tắc hình thang. Cột cuối là tỷ lệ dự đoán dương.

| Nhãn | Mô hình | Điều kiện | Accuracy | Precision | Recall | F1 | BA | AP | PR-AUC | Brier | Log loss | Tỷ lệ + |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tuổi ≥ 50 | HGB | Full | 0,6421 | 0,5880 | 0,6526 | 0,6182 | 0,6432 | 0,6363 | 0,6363 | 0,2177 | 0,6245 | 0,4934 |
| Tuổi ≥ 50 | HGB | Raw | 0,6440 | 0,5925 | 0,6369 | 0,6137 | 0,6433 | 0,6368 | 0,6368 | 0,2176 | 0,6243 | 0,4775 |
| Tuổi ≥ 50 | LR | Full | 0,6399 | 0,5866 | 0,6437 | 0,6132 | 0,6402 | 0,6320 | 0,6319 | 0,2204 | 0,6316 | 0,4878 |
| Tuổi ≥ 50 | LR | Raw | 0,6389 | 0,5846 | 0,6494 | 0,6146 | 0,6398 | 0,6320 | 0,6319 | 0,2204 | 0,6316 | 0,4939 |
| Nữ | HGB | Full | 0,5025 | 0,4996 | 0,4071 | 0,3493 | 0,5014 | 0,4983 | 0,4982 | 0,2511 | 0,6955 | 0,4057 |
| Nữ | HGB | Raw | 0,5013 | 0,5074 | 0,3433 | 0,3144 | 0,5023 | 0,4957 | 0,4956 | 0,2513 | 0,6957 | 0,3410 |
| Nữ | LR | Full | 0,4981 | 0,4983 | 0,8750 | 0,6298 | 0,4994 | 0,4954 | 0,4952 | 0,2502 | 0,6936 | 0,8756 |
| Nữ | LR | Raw | 0,4981 | 0,4984 | 0,8668 | 0,6272 | 0,4994 | 0,4956 | 0,4954 | 0,2502 | 0,6936 | 0,8675 |

**Giới tính.** BA xấp xỉ 0,5 ở cả bốn cấu hình. LR Full dự đoán dương khoảng 87,6% và đạt F1 gần 0,63, thấp hơn F1 khoảng 0,666 của quy tắc luôn dương. Brier của bốn cấu hình là 0,2502–0,2513, so với 0,2500 của xác suất hằng theo train. Chưa có bằng chứng hai mô hình cải thiện nhất quán so với đối chứng hằng. Không diễn giải AUC hơi dưới 0,5 là bảo đảm riêng tư.

**Nhóm tuổi.** BA khoảng 0,640–0,643. AP khoảng 0,632–0,637 vượt tỷ lệ dương test trung bình 0,444. Brier khoảng 0,218–0,220 thấp hơn 0,247 của xác suất hằng. Accuracy khoảng 0,639–0,644 vượt quy tắc đa số 0,556. F1 của quy tắc luôn dương đạt 0,615 dù BA bằng 0,5. Điều này cho thấy cần đọc F1 cùng chỉ số xếp hạng và tỷ lệ dự đoán dương.

[Ba đối chứng](runs/multi_attribute_b2_official/baselines.csv) dùng chung cho các mô hình và điều kiện trong mỗi cặp nhãn, seed. Xác suất hằng theo train và lớp đa số có cùng dự đoán nhị phân tại ngưỡng 0,5. Cả ba có ROC-AUC và BA bằng 0,5. Accuracy đa số của giới tính là 0,4983, luôn dương là 0,4990. Với tuổi, luôn dương đạt 0,4441. Điểm xác suất của quy tắc cứng 0/1 không biểu thị hiệu chuẩn xác suất.

[24 kết quả](runs/multi_attribute_b2_official/metrics_24.csv) và [tổng hợp mọi chỉ số](runs/multi_attribute_b2_official/all_metrics_summary.csv) gồm SD xác suất trong lượt (ddof=0), số xác suất phân biệt và số đếm. [Ma trận nhầm lẫn](runs/multi_attribute_b2_official/figures/confusion_matrices.png) hiển thị đủ 24 tổ hợp. [ROC](runs/multi_attribute_b2_official/figures/roc_curves.png), [precision–recall](runs/multi_attribute_b2_official/figures/precision_recall_curves.png) và [phân phối xác suất](runs/multi_attribute_b2_official/figures/probability_distributions.png) minh họa seed 42.

## 6. Bootstrap ghép cặp

Mỗi hàng dùng 200 lần lấy mẫu có hoàn lại phân tầng theo nhãn, dùng cùng dòng cho Raw và Full. Khoảng percentile 95% lấy phân vị 2,5% và 97,5% của hiệu AUC. Không lấy trung bình hai cận.

| Nhãn | Mô hình | Seed | Raw | Full | ΔAUC | Cận dưới | Cận trên |
|---|---|---:|---:|---:|---:|---:|---:|
| Tuổi ≥ 50 | HGB | 42 | 0,700061 | 0,699936 | -0,000126 | -0,001359 | 0,001106 |
| Tuổi ≥ 50 | HGB | 43 | 0,699015 | 0,697762 | -0,001253 | -0,002292 | 0,000122 |
| Tuổi ≥ 50 | HGB | 44 | 0,696033 | 0,695648 | -0,000385 | -0,001882 | 0,001025 |
| Tuổi ≥ 50 | LR | 42 | 0,693032 | 0,693036 | 0,000004 | -0,000122 | 0,000147 |
| Tuổi ≥ 50 | LR | 43 | 0,693363 | 0,693343 | -0,000020 | -0,000169 | 0,000110 |
| Tuổi ≥ 50 | LR | 44 | 0,690298 | 0,690272 | -0,000025 | -0,000174 | 0,000100 |
| Nữ | HGB | 42 | 0,496794 | 0,497973 | 0,001179 | -0,007014 | 0,009160 |
| Nữ | HGB | 43 | 0,491212 | 0,497802 | 0,006590 | -0,001711 | 0,012991 |
| Nữ | HGB | 44 | 0,503226 | 0,501929 | -0,001297 | -0,007709 | 0,004883 |
| Nữ | LR | 42 | 0,496167 | 0,496130 | -0,000036 | -0,000216 | 0,000177 |
| Nữ | LR | 43 | 0,495855 | 0,495741 | -0,000114 | -0,000518 | 0,000361 |
| Nữ | LR | 44 | 0,495802 | 0,495367 | -0,000435 | -0,000857 | -0,000064 |

![Khoảng bootstrap theo seed](runs/multi_attribute_b2_official/figures/bootstrap_intervals.png)

Trong [12 khoảng](runs/multi_attribute_b2_official/paired_intervals_12.csv), 11 chứa 0. LR giới tính seed 44 có ΔAUC −0,000435 với khoảng [−0,000857, −0,000064]. Mức thay đổi nhỏ, không lặp lại dưới dạng khoảng hoàn toàn âm ở hai seed kia và chưa hiệu chỉnh đa so sánh. HGB tuổi giảm ở cả ba seed nhưng cả ba khoảng đều chứa 0. Không kết luận tương đương hoặc bảo vệ mạnh từ kết quả này. Khoảng chỉ phản ánh lấy mẫu test có điều kiện trên mô hình đã fit. Với 200 lần lặp, hai đầu phân phối được ước lượng từ ít mẫu.

## 7. Kiểm toán và giới hạn

[Sáu kiểm thử](test_multi_b2.py) đều đạt. [Biên bản](runs/multi_attribute_b2_official/audit.json) xác nhận 24 khóa duy nhất, 12 cặp, 24 ngưỡng, 384.000 xác suất mỗi tập validation và test, không thiếu, không ngoài [0,1]. Tính lại chỉ số và 12 CI từ xác suất lưu, kiểm tra nhãn và thứ tự theo chỉ số nguồn. Hash bảng 60 kết quả địa lý, bảng khoảng ghép cặp và kiểm toán địa lý không đổi. [Hồ sơ chạy](runs/multi_attribute_b2_official/run.json) lưu dấu vân tay đầu ra.

Benchmark tổng hợp chưa có mã sinh để loại trừ phụ thuộc tiềm ẩn. Các trường married và tỷ số tài chính có liên hệ tuổi nhưng chưa rõ hướng sinh. Đổi seed thay cả phân hoạch, token và nhiễu. Không coi ba seed độc lập. Không suy rộng sang dữ liệu thực, đối thủ mạnh hơn, chống liên kết danh tính hay riêng tư vi sai. Đầu vào khác nghiên cứu địa lý nên không so trực tiếp ảnh hưởng thuần của nhãn hoặc ghép với churn cũ để kết luận về hữu dụng cùng bản phát hành.

## 8. Đề xuất tiếp theo

[Kế hoạch B3](MULTI_ATTRIBUTE_B3_TRANSFORMER_PLAN.md) đề xuất 96 probe trên bốn encoder với hai cách gộp, dùng embedding mới chung giữa hai mục tiêu nếu kiểm tra đồng nhất đạt. B3 chưa triển khai. Cần phê duyệt riêng và công khai việc đã biết kết quả B2 trước khi đánh giá B3.
