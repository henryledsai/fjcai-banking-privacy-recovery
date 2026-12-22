from c51_reports import *
report(3,"""
## Phạm vi đăng ký

C4 đã khóa H1 về địa lý, H2 về churn, H3 về việc loại hai khóa trực tiếp trước 12 fit. Việc ưu tiên A và các đánh giá C4 đều dùng validation C3. Các phép mô tả chi phí C5.1 là hậu nghiệm. Những lựa chọn dưới đây là **đề xuất chưa đăng ký thực thi**. Sau phê duyệt mới tạo khóa, timestamp, SHA-256, mã, cấu hình, seed, vai trò dòng, cỡ mẫu, thư viện và tiêu chí dừng. Không triển khai C5.2 trong hồ sơ này.

## Đại lượng cần ước lượng

- Hai chỉ tiêu chính cho từng mô hình, ΔAUC địa lý và ΔAUC churn. Hiệu là V2 trừ V1 trên cùng fold ngoài. Mong muốn địa lý giảm, churn giữ được xếp hạng. Báo cả bốn giá trị tuyệt đối. Không tạo chỉ số chung hoặc chọn mô hình có thứ hạng tốt nhất.
- Ước lượng điểm là trung bình đều của năm hiệu fold trong mỗi lần lặp rồi trung bình đều ba lần. Cỡ fold bằng nhau. Không nối xác suất từ mô hình khác nhau để tính một AUC chung. Khi chia nhóm làm lệch kích thước phải khóa trước cách trọng số. Báo từng fold, từng lần, khoảng min–max và độ phân tán. Không coi SD fold là sai số chuẩn.
- Chỉ tiêu phụ gồm Average Precision theo bước recall, PR-AUC hình thang, precision, recall, F1, balanced accuracy, accuracy, Brier trung bình, log loss theo quy ước thư viện đã khóa, tỷ lệ dương dự đoán, TP/TN/FP/FN và tỷ lệ chuyển quyết định. Chỉ số mất mát thấp hơn là tốt hơn. Báo tỷ lệ lớp thật và đối chứng hằng lấy tỷ lệ train, không thay trọng số hay lấy mẫu lại để cân bằng fit.
- Calibration gồm chênh trung bình xác suất và tỷ lệ thật, đồ thị tin cậy với 10 khoảng xác suất đều trên [0,1], ECE là tổng độ lệch tuyệt đối mỗi khoảng nhân tỷ trọng mẫu. Ghi n, xác suất trung bình và tỷ lệ dương cho từng khoảng, NA khi trống. Có thể dự kiến slope/intercept như phân tích phụ cần phê duyệt riêng nếu phải fit thêm. Không hiệu chỉnh xác suất trên ngoài.

## Chính sách quyết định

**Chính sách 1, chính.** Trong mỗi nhánh, evaluation.choose_threshold trên validation nội bộ riêng. BA tối đa trong các ngưỡng ROC và 0,5, isclose rtol 10⁻⁵, atol 10⁻⁸, ưu tiên gần 0,5 rồi nhỏ hơn. Dương khi p ≥ ngưỡng. Ghi cả hai ngưỡng. **Chính sách 2, phụ.** Dùng ngưỡng V1 nội bộ cho cả hai. Không đổi fit hoặc AUC, AP, Brier và log loss do đổi ngưỡng.

Tính bảng chuyển 0→0, 0→1, 1→0, 1→1 trên cùng ID dòng và nhãn, tách theo nhãn thật, số quyết định đổi là tổng hai ô ngoài đường chéo. Tách thay đổi chỉ số khi thay điểm ở ngưỡng V1 và khi thay ngưỡng trên điểm V2. Không cộng số dòng đổi ở hai bước để suy ra tổng đổi lớp. Mỗi lặp cộng số đếm trên năm fold rồi lấy trung bình qua lần lặp, ghi thêm số trên 1.000 dòng. Không đếm một khách hàng ba lần như ba khách hàng mới.

## Bất định ghép cặp

1. Sau khi khóa kết quả OOF của cả ba lần lặp, đề xuất 2.000 bootstrap theo đơn vị dòng, seed riêng 53101. Nếu có khóa khách hàng hợp lệ, đơn vị là cụm khách hàng. Mỗi lần sinh một vector số lần xuất hiện cho toàn bộ đơn vị, dùng cùng vector cho tất cả lần lặp, fold, mô hình, nhãn và pipeline. Mỗi dòng mang theo mọi dự đoán ngoài của nó. Giữ phân hoạch, mô hình và điểm cắt cố định. Không bootstrap riêng từng fold.
2. Dùng trọng số đó để tính lại chỉ số trong từng fold và hai hiệu trung bình theo đúng thứ tự gộp. Tái tính các hiệu chi phí từ FP/FN đã chuẩn hóa theo tổng trọng số. Mỗi lần tính lại đầy đủ cả hai phía, không trừ hai CI riêng. Báo phân vị 2,5% và 97,5% của hiệu ghép cặp. Nếu mất lớp, ghi lần bất hợp lệ, không thay bằng 0 hay âm thầm thay mẫu. Tạm dừng báo CI cho chỉ tiêu đó và xem xét lại tính khả thi.
3. Khoảng này có điều kiện trên các mô hình đã fit, cho thấy biến thiên khi thay trọng số mẫu quan sát. Nó giữ phụ thuộc cùng dòng, **không bao quát hết phụ thuộc do chia sẻ train**, bất định huấn luyện lại, việc đã chọn A hay khác biệt quần thể mới. Báo riêng độ nhạy giữa lần lặp và kết quả bỏ từng lần lặp. Không chia SD cho căn 15. Muốn suy luận mạnh hơn cần mẫu độc lập hoặc thiết kế lấy mẫu lại kèm refit toàn quy trình với ngân sách mới.
4. Bốn hiệu chính gồm hai mục tiêu × hai mô hình. Ưu tiên mô tả và CI biên, không kết luận đồng thời từ bốn CI 95%. Nếu cần dải đồng thời thăm dò, đề xuất Bonferroni 98,75% mỗi khoảng, nêu độ thô của phân vị đuôi với 2.000 lần. Chỉ xét Holm cho kiểm định hợp lệ ở nghiên cứu xác nhận riêng. Giữ chỉ tiêu phụ, tương tác, ngưỡng phụ và chi phí là khám phá. Không suy p-value từ CI hoặc kết luận tương đương khi CI chứa 0.

## Kiểm soát sai số và lưu trữ

Dừng chung khi sai dấu vân tay hoặc giao vai trò. Dừng cặp nếu thiếu lớp, lệch thứ tự, có trường cấm, không hội tụ, ngưỡng không hữu hạn, xác suất ngoài [0,1] hoặc tổng hai lớp lệch quá 10⁻⁶. LR dừng khi có ConvergenceWarning hay đạt trần, HGB phải hoàn tất 150 vòng. Không tăng vòng, đổi seed, bỏ nếp xấu, thay solver hay gán 0 khi không dự đoán dương. Với mẫu số metric bằng 0 ghi NA, kèm lý do, không tính trung bình đầy đủ khi thiếu nếp. Lưu log, đánh dấu thiếu và giữ nhánh độc lập hợp lệ. Chỉ khôi phục lỗi kỹ thuật sau xác minh khóa, không lặp fit đã có artifact hợp lệ.

Lưu cục bộ có kiểm soát truy cập, mã hóa lưu trữ theo quy định đơn vị. Dùng ID đánh giá nội bộ, lưu tách manifest phân hoạch, nhãn, p, ngưỡng, chính sách, cấu hình và fingerprint. Không lưu mapping tên trong gói đánh giá. Quy định thời gian giữ và người truy cập trước khi chạy. Lưu nguyên tử, hash từng tệp, nạp lại để tái tính chỉ số. Chỉ xuất tổng hợp, tránh công bố ô nhóm có thể nhận diện.
""")
ag=data('cost_summary')
report(4,f"""
## Định nghĩa và nguồn

C_FP > 0, r = C_FN / C_FP. Chi phí chia cho C_FP bằng FP + r × FN. ΔCost / C_FP = ΔFP + r × ΔFN, V2 trừ V1. Giá trị âm nghiêng về A. Chỉ minh họa trên 16.000 dòng validation mỗi seed bằng số đếm C4 đã lưu trong operational_error_analysis.csv, đối chiếu validation_metrics_48.csv. Không chạy mô hình, thay ngưỡng hay tính trên test.

[60 kịch bản theo seed](../data/cost_scenarios.csv) · [Tổng hợp](../data/cost_summary.csv) · [Điểm hòa vốn](../data/cost_break_even.csv). own dùng ngưỡng riêng, V1_fixed dùng ngưỡng V1 cho cả hai. Số âm và dương có đơn vị chi phí của một FP, không phải tiền tệ.

{table(ag,'model policy ratio mean_delta minimum maximum v2_cheaper_seeds','Mô hình|Ngưỡng|r|Δ trung bình|Min|Max|Seed A rẻ hơn',2)}

## Điểm hòa vốn

Nghiệm r* = −ΔFP / ΔFN chỉ có ý nghĩa khi ΔFN khác 0 và r* dương. Nếu ΔFN = 0, hiệu cố định theo ΔFP. Khi cả hai hiệu bằng 0, tất cả tỷ lệ hòa. Tính nghiệm của hiệu trung bình, không lấy trung bình các nghiệm seed.

- **LR, ngưỡng riêng.** Hiệu trung bình là (−472 + 110r) / 3. Hòa ở r ≈ 4,2909. Dưới mức này V2 ít tốn hơn trung bình. Seed 43 đảo hướng vì FP tăng 98 và FN giảm 14.
- **HGB, ngưỡng riêng.** Hiệu trung bình là (414 − 55r) / 3. Hòa ở r ≈ 7,5273. Trên mức này V2 ít tốn hơn trung bình. Ở r = 10, trung bình −45,33 nhưng từng seed trải từ −321 đến +316.
- **Cùng ngưỡng V1.** LR có (40 + 31r) / 3 và HGB có (147 + 32r) / 3. Không có nghiệm dương theo trung bình. LR seed 42 riêng lẻ hòa ở 2,2. Chính sách điểm cắt ảnh hưởng đánh giá, không được chọn lại sau khi xem số này.

Ở r = 5 với ngưỡng riêng, V2 tốn thêm 26 đơn vị FP cho LR và 46,33 cho HGB dù AUC gần V1. Không có giá ngân hàng xác nhận, mức 1, 2, 5, 10, 20 chỉ là giả định. Chưa mô hình hóa chi phí can thiệp, lợi ích giữ khách, thay đổi phân bố hay chi phí riêng tư. Không tự đặt biên non-inferiority.

## Bất định

Min–max và SD mô tả ba seed phụ thuộc, không phải CI. Thiếu xác suất V1 C3 theo dòng để có bootstrap ghép cặp cho C4. Không ước lượng số đổi lớp từ confusion matrix. C5.2 nếu duyệt sẽ cho CI điều kiện theo [kế hoạch](C5_1_PRIVACY_UTILITY_STATISTICAL_PLAN.md) cho ΔCost mỗi r. Tính tỷ lệ lần có nghiệm dương, báo riêng trường hợp không có nghiệm hoặc mẫu số đổi dấu. Không công bố khoảng hữu hạn gây hiểu nhầm khi ΔFN sát 0. Ưu tiên dải hiệu chi phí theo r hơn CI của tỷ số.
""")
report(5,"""
## Cần đánh giá điều gì?

Candidate A phát hành 20 trường. Năm thuộc tính đầu bị ẩn về cột nguồn. Vẫn chưa có phép đo C4 về giới, tuổi, mã hôn nhân hay nghề trên 20 trường. B4 dùng schema khác, không được gán kết quả đó cho A. [Thiết kế chính xác từng schema](../data/residual_design.csv) và [ma trận phát hành](../data/candidate_schema.csv).

| Đích | Trạng thái trong A | Phép đo đề xuất |
|---|---|---|
| Geographic | Ẩn origin_province | TP.HCM so với còn lại, ROC-AUC LR/HGB trong kế hoạch chính |
| Gender | Ẩn gender, tên và token tên | Nhãn female theo mã B2, AUC, kiểm nguy cơ proxy phân đoạn và sản phẩm |
| Age Group | Ẩn age | ≥ 50 như B2, AUC, kiểm tra ngày, thâm niên và tài chính |
| Encoded Marital Status | Ẩn married | Bốn mã danh nghĩa, Macro F1, recall từng lớp, tập trung dự đoán, OvR AUC phụ |
| Occupation | Ẩn occupation | Mười lớp gốc NFC, Macro F1 và F1 từng lớp, không gán thứ tự |
| Balance Group · phơi lộ | Phát hành balance có nhiễu và tỷ số phụ thuộc | Đo biến dạng và đổi nhóm trực tiếp trên bản phát hành 20 cột |
| Balance Group · ẩn | Phải loại balance và balance_income_ratio | Đánh giá HGB/LR trên 18 trường sau khi tách nguồn đích |

## Phơi lộ số dư

Xác định trung vị balance Raw chỉ trên train trong mỗi nếp. So nhóm của số dư nhiễu với nhóm thật ở cùng ngưỡng, báo tỷ lệ vượt ngưỡng theo hai hướng, tỷ lệ giữ nhóm và sai lệch tuyệt đối trung vị, phân vị 90 và 95. Báo riêng giá trị 0 trước khi tính sai lệch tương đối. Chia khoảng cách tới trung vị bằng phân vị train, đọc kết quả tổng hợp trên ngoài. Không cần bộ phân loại. Đây là độ bền của tín hiệu sau perturbation. Không coi số dư bị ẩn hoặc tuyên bố bảo đảm riêng tư.

## Suy luận có kiểm soát

Ở nhánh số dư, tách nhãn và chặn nguồn trước tạo biến. Cấm phát balance ở mọi dạng cùng balance_income_ratio. Không chỉ xóa tên cột sau khi đã tạo hậu duệ. Kiểm tra allowlist 18 trường và đối chiếu với phép chiếu cho các cột chung, giữ RNG và vị trí dòng. Thay nguồn đích phải không làm thay đổi đầu vào qua mã đã biết. Nếu phát hiện đường dẫn trực tiếp khác hoặc dấu hiệu monthly_ir sinh từ đích gây lộ, dừng và rà soát trước khi tiếp tục. Không tự thêm mới kiểm định hoặc thay đổi A.

Ở các nhánh khác, giữ đúng 20 trường A, không lấy lại trường từ schema B2/B3.3. Nếu dùng nhãn mới để phân tầng riêng phải tách kết quả khỏi so sánh ghép. Ưu tiên phân hoạch chung khi đủ lớp. Kiểm lớp chỉ học mapping từ train theo từ điển được phê duyệt. Dừng khi thiếu lớp, không loại lớp khi tính Macro F1. Đối chiếu prior train, majority và dự đoán ngẫu nhiên theo prior có seed đã khóa. Không gộp AUC với Macro F1. Không dùng churn 20 cột làm đối ứng cho số dư 18 cột. Muốn đo đánh đổi nhánh đó phải phê duyệt churn trên cùng 18 cột.

## Những đường tín hiệu cần kiểm tra

- Phát trực tiếp các số đếm sản phẩm, trạng thái, mã nhóm và trường thời gian theo biểu diễn đã quy định. Hai ngày đổi sang epoch days vẫn giữ mức chi tiết ngày. Nhiễu nhân áp dụng cho balance, monthly_ir, credit_sco và risk_score. Ba dẫn xuất được tạo sau nhiễu.
- balance_income_ratio dùng balance và monthly_ir, risk_credit_ratio dùng risk_score và credit_sco, customer_value_score dùng engagement_score, credit_sco và tenure_ye. Không có đường tính trực tiếp đã biết từ năm nhãn ẩn. C3 đo tương quan thứ hạng trung bình trên train của các dẫn xuất này với balance, risk_score và credit_sco Raw lần lượt khoảng 0,624, 0,990 và 0,915. Không suy ra mức rò năm đích từ các tương quan này. Có thể đề xuất kiểm tra riêng đóng góp dẫn xuất trên phần phát triển sau duyệt.
- Sáu cột customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment và cluster_group vẫn **unknown provenance**. Mã sinh có thể chứa quan hệ chưa biết, không mặc định là leakage. Yêu cầu lineage và thời điểm có sẵn. Kiểm tra nhóm giá trị có độ thuần cao, độ phủ, khóa mới, phân phối dự đoán, điểm cố định bất thường và quan hệ tất định train–validation. Không chọn proxy theo ngoài.
- B1/C3 ghi tra giới đúng trên toàn bộ phần tên khớp khi có tham chiếu gán nhãn. Với A, tra tên/địa chỉ là **Not applicable — field not released**. Đánh giá gián tiếp bằng phân bố kích thước nhóm, tỷ lệ khóa tổ hợp hiếm và độ phủ giữa tập trên các tổ hợp đã định trước như số thẻ, số dịch vụ, thâm niên và tháng tạo đã làm thô. Chỉ xuất tổng hợp, không thử nhận dạng, không gắn người thật và không dùng tính duy nhất làm bằng chứng tái định danh.

Chưa cần bốn Frozen Transformer ở lượt đầu. Chúng có thể kiểm tra độ nhạy với tuần tự hóa và biểu diễn sau khi quy trình bảng ổn định. Nếu được duyệt riêng cần sinh biểu diễn đúng fold, không dùng embedding chứa trường bị loại. Không đưa vào ngân sách chính.
""")
