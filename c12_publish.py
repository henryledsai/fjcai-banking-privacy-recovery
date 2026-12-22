from c12_reports import *
report(2,f"""
## Phân biệt rủi ro còn lại và thay đổi do bảo vệ

[Tổng hợp từ 360 kết quả](../data/residual_context.csv) giữ riêng nhiệm vụ và schema. Bảng dưới dùng Full của HGB, ba seed. Số cuối tên schema là số trường trước mã hóa mô hình.

{table(data('residual_context').query('method=="HistGradientBoosting"')[['target','feature_schema','primary_metric','mean','std']],['Thuộc tính','Schema','Chỉ số','Trung bình','SD mẫu'])}

- Địa lý còn AUC 0,586649 sau bảo vệ dù Δ trung bình âm. Dự đoán TP.HCM so với phần còn lại không xác định địa chỉ cụ thể.
- Tuổi ≥ 50 còn AUC 0,697782. Nhóm số dư phân đôi ở trung vị train Raw từng seed còn AUC 0,896071. Đây là phân biệt hai nhóm, không khôi phục chính xác tuổi hay số dư. Các quan hệ còn lại giữa trường có thể mang tín hiệu.
- Nghề đạt Macro F1 0,381093 trên mười lớp. Đây là chỉ số quyết định đa lớp, không so trực tiếp với ROC-AUC. Các cặp Transformer của nghề giảm trong B4 trong khi trung bình HGB tăng nhẹ. Mô hình bảng xử lý số và nhóm phân loại, còn probe sử dụng chuỗi token và biểu diễn đóng băng. Thay từ bằng token, biểu diễn chữ số, chiều dài chuỗi hoặc pooling có thể làm phản ứng khác nhau. Chưa có can thiệp cô lập từng cơ chế.
- Giới có AUC HGB gần 0,5 trong schema 14 trường đã bỏ tên. Kiểm toán B1 trong MULTI_ATTRIBUTE_PROXY_AUDIT.md cho thấy tra cứu tên hoặc token từ train khớp 16.000, 16.000 và 15.990 trên 16.000 dòng validation, đúng toàn bộ phần khớp. Cần dữ liệu gán nhãn và cùng ánh xạ nếu dùng token. Độ đúng có điều kiện này không phải AUC và không áp cho khóa chưa gặp.
- Với bốn mã hôn nhân chưa có nghĩa nghiệp vụ xác nhận, [bảng lớp](../data/married_check.csv) lấy đều tám probe × hai điều kiện, mỗi ô ban đầu đã trung bình ba seed. Mã 1 chiếm 67,0875% nhãn thật nhưng 99,824% dự đoán. Recall mã 0, 2 và 3 chỉ khoảng 0,146%, 0,034% và 0,018%. Hiệu quả thấp có thể đi kèm tập trung vào một lớp.

## Đối chứng monthly_ir đã thực hiện trước C1

Kiểm tra 12 hiệu có trừ bỏ từ ablation B4 với điểm chính từng seed. Cả 12 CI đã lưu đều dương. [Bảng sau](../data/monthly_ir_context.csv) dùng AUC trung bình khi bỏ và hiệu có trừ bỏ.

{table(data('monthly_ir_context'),['Mô hình','Điều kiện','AUC bỏ trường','Hiệu có − bỏ'])}

Bỏ trường vẫn để lại AUC Full trên 0,866 ở cả hai mô hình. Không suy ra nhân quả hoặc gán ý nghĩa nghiệp vụ cho monthly_ir khi thiếu nguồn xác nhận. Schema số dư không chứa balance và tỷ lệ phụ thuộc trực tiếp vào balance. Không gán tiện ích churn của C1 cho nhánh này.

## Độ nhạy hậu nghiệm của Balance Group

[Phép tính](../data/sensitivity_videberta.csv) lấy trung bình đều các Δ ghép cặp trong paired_main_180, mỗi phương pháp ba seed. Hai pooling của ViDeBERTa luôn thuộc kết quả chính.

{table(data('sensitivity_videberta'),['Phạm vi','Số phương pháp','Cặp','Raw','Full','Δ chung','Δ 42','Δ 43','Δ 44'],7)}

Độ lớn trung bình giảm từ 0,051905 xuống 0,013005 trong phép tính sáu phương pháp. Chênh lệch 0,038900 cho thấy kết quả gộp nhạy với thành phần nhóm. Dấu âm vẫn còn ở cả ba seed. Không chọn lại mô hình theo test, không gán mức giảm của ViDeBERTa cho các encoder khác. Đây chỉ là bối cảnh cho C1, không phải điểm ghép thứ bảy.
""")
report(3,"""
## Có thể kết luận đến đâu?

1. **Churn hồi cứu.** Hai mô hình còn AUC khoảng 0,853–0,855 sau Full. Xếp hạng gần Raw trên benchmark. Chi phí lỗi chưa biết, chưa chứng minh tiện ích kinh doanh được bảo toàn.
2. **Địa lý.** Trung bình giảm 0,000264 với LR và 0,000122 với HGB. Ba điểm giảm và ba điểm tăng. Không bảo đảm giảm cho mọi lần chia.
3. **Thành phần lớn nhất.** Xét trị tuyệt đối của hiệu trung bình so với Raw, xóa tên và địa chỉ lớn nhất ở địa lý HGB và cả hai mô hình churn. Nhiễu lớn nhất ở địa lý LR. Trong gói Full, hiệu quan sát gần nhánh chỉ nhiễu.
4. **Chưa tách được.** ID và digest không vào learner nên không đánh giá độc lập được băm hoặc việc loại ID so với mô hình có ID. Chưa tách tên khỏi địa chỉ hay từng trường nhiễu khỏi đặc trưng phụ thuộc.
5. **Suy luận gián tiếp.** Sau xóa trực tiếp, HGB địa lý còn AUC 0,585349 và LR khoảng 0,580366. Không có bằng chứng đã loại hết tín hiệu gián tiếp. Không xác định được proxy nào chịu trách nhiệm chỉ từ AUC.
6. **Nhiễu.** σ = 0,01 tạo hiệu AUC trung bình nhỏ và khác dấu theo nhiệm vụ, mô hình hoặc seed. Chưa có đường đáp ứng theo cường độ nhiễu.
7. **Khả năng liên kết.** Token nhất quán giữ nhóm giá trị bằng nhau trong cùng ánh xạ. Liên kết khóa bằng nhau khác với khôi phục tên gốc hay xác định duy nhất một người.
8. **Bảng và Transformer.** Cách biểu diễn đầu vào khác nhau là sự kiện đã kiểm tra. Chênh lệch do tokenizer, độ dài hoặc tối ưu là giả thuyết. Chưa có churn cho encoder.
9. **Đã xác minh.** Khóa, biểu diễn, split, ngưỡng và hiệu số thuộc các artifact tái dựng này. Các kết quả có thể truy ngược theo [chỉ mục](../audit/evidence_index.csv).
10. **Cần thêm bằng chứng.** Hiệu thực tiễn, chuyển dịch theo thời gian, cơ chế proxy và hiệu quả trên ngân hàng thật chưa được xác lập.
11. **Khuyến nghị.** Nên lập phương án cải tiến hẹp để đánh giá sau phê duyệt. Chưa đủ căn cứ thay pipeline chuẩn hoặc mở rộng ma trận.

## Các mối đe dọa đối với độ tin cậy

- **Phụ thuộc mẫu.** Test 42–43, 42–44 và 43–44 giao nhau lần lượt 3.205, 3.202 và 3.218 dòng trên 16.000. Cùng seed còn dùng chung dòng giữa mô hình, điều kiện và tác vụ. SD mẫu ba seed chỉ mô tả độ phân tán. Không coi sáu điểm là sáu thử nghiệm độc lập.
- **Bất định.** CI địa lý percentile ghép cặp 200 lần theo lớp là CI lịch sử điều kiện trên fit và ngưỡng. Không áp sang churn, đối chứng thành phần hay tương tác. Không thực hiện bootstrap hoặc kiểm định mới, không suy p-value. CI chứa 0 và AUC gần nhau không chứng minh tương đương. Chưa có biên thực tiễn định trước.
- **Khả năng tái lập.** Không có mã sinh dữ liệu gốc. RNG seed-and-field thuộc giả định tái dựng. B4 xác nhận 47/122 ô khớp mức in. Các số ở C1–C2 mô tả bản tái dựng. Xác minh lại xác suất đã lưu không chứng minh đã khôi phục mã ban đầu.
- **Giá trị ngoại suy.** Dữ liệu tổng hợp, phân hoạch ngẫu nhiên và churn hồi cứu không cung cấp temporal validation. Chưa đo dự báo tương lai, tác nhân có thông tin phụ khác hoặc ngân hàng thật.
- **Phạm vi bảo vệ.** Đánh giá có kiểm soát một số đối thủ. Không có bảo đảm riêng tư hình thức, không chứng nhận ẩn danh và không chuyển AUC thành phần trăm thông tin được bảo vệ. Không cộng AUC và Macro F1.
""")
report(4,"""
**Đề xuất để xét duyệt. Chưa triển khai C3 hay thay đổi pipeline.**

## Ưu tiên nghiên cứu

Nên chuẩn bị một phương án tối thiểu hóa dữ liệu theo mục đích bên cạnh đường cơ sở đã khóa. HGB địa lý còn khả năng phân biệt sau xóa trực tiếp, token giữ liên kết và nhóm số dư vẫn có AUC cao khi bỏ monthly_ir. Tăng nhiễu đồng loạt chưa có căn cứ. Trong phạm vi tốt nghiệp, ưu tiên chẩn đoán trước khi quyết định có cần hiện thực hóa phương án mới.

| Câu hỏi | Thiết kế đề xuất sau khi duyệt | Điều kiện đánh giá |
|---|---|---|
| Cần giữ liên kết nào? | Xác định mục đích phát hành, phạm vi ánh xạ và dữ liệu phụ của đối thủ. Đo độ phủ và độ đúng trong phần khớp trên train/validation. | Không coi khóa hiếm hoặc chưa thấy là an toàn |
| Trường nào dư thừa? | Kiểm kê nguồn gốc và đồ thị phụ thuộc. Đề xuất bỏ từng nhóm không cần thiết cùng biến dẫn xuất ở cả hai nhiệm vụ tương thích. | Cùng schema, cùng phân hoạch, kiểm tra rò nhãn trước fit |
| Xếp hạng hay quyết định gây thay đổi? | Định trước chính sách ngưỡng và chi phí FP/FN, so sánh calibration và sai số song song AUC, AP. | Khóa chính sách trước đánh giá, không dùng test để chọn |
| Có nên thay nhiễu? | Chỉ sau chẩn đoán mới xem xét một cấu hình nhiễu theo trường có căn cứ nghiệp vụ, giữ bản gốc làm đối chứng. | Kiểm tra miền giá trị và biến dẫn xuất, không hứa bảo đảm hình thức |

## Kế hoạch thống kê có điều kiện

1. Xác định trước tác vụ chính, chiều hiệu, biên suy giảm tiện ích chấp nhận được và mức giảm suy luận có giá trị. Cần căn cứ chi phí hoặc bên nghiệp vụ. Nếu thiếu biên, tiếp tục chỉ mô tả.
2. Nếu được duyệt, đăng ký số lần lấy mẫu thống nhất, ví dụ 2.000. Đánh giá hai hiệu đồng thời bằng tái lấy mẫu ghép cặp theo cùng dòng cho hai tác vụ và hai điều kiện. Xét phân tầng theo tổ hợp hai nhãn trong từng seed. Lưu kết quả riêng với CI cũ.
3. Khi tổng hợp qua lần chia, giữ liên kết cùng ID bằng trọng số lấy mẫu chung theo cụm và báo từng seed. Phân biệt bất định test có điều kiện với biến thiên huấn luyện. Chỉ ba seed chưa đủ kết luận về biến thiên fit. Định trước họ so sánh, cân nhắc khoảng đồng thời hoặc Holm nếu sau này có kiểm định hợp lệ.
4. Chỉ phát triển ứng viên trên train/validation. Test lịch sử đã được xem, cần tập đánh giá độc lập chưa sử dụng cho tuyên bố xác nhận. Nếu không có, ghi rõ thăm dò. Không chuyển churn hồi cứu thành dự báo tương lai khi chưa có mốc thời gian và dữ liệu thích hợp.

## Điểm dừng

Giữ tám mô-đun, sáu thuộc tính và sáu họ hiện có. Trước bất kỳ thực nghiệm mới nào cần xét duyệt mục đích, đối chứng, dữ liệu đánh giá, chi phí và tiêu chí dừng. Nếu chưa đủ bằng chứng, sử dụng C1–C2 làm kết quả luận văn và để phương án cải tiến ở phần hướng phát triển.
""")
def guidance():
 for path in guides:
  s=read(path)
  if '## C1–C2 ·' in s:continue
  assert sha(path)==js(A/'before.json')[path.name]
  root=C.as_posix()
  note=f"""## C1–C2 · Đã hoàn thành, dừng chờ đánh giá

[C1]({root}/reports/{files[0]}) đã ghép đúng 24 dòng địa lý và churn hồi cứu của LR/HGB thành sáu điểm. [C2]({root}/reports/{files[1]}) đối chiếu chín điều kiện, năm biểu diễn, 60 fit và 108 dòng chỉ số. Đây là phân tích lại bản tái dựng. Không cộng thêm vào ma trận B4. Không ghép churn sang Transformer hoặc schema khác.

AUC churn trung bình thay đổi −0,000204 với LR và +0,000037 với HGB. AUC địa lý thay đổi −0,000264 và −0,000122. Đọc cùng sai số tại ngưỡng đã khóa. Chưa có biên tương đương. [C3]({root}/reports/{files[4]}) chỉ là đề xuất, chưa được triển khai. Giữ nguyên pipeline và kết quả lịch sử.

## B4 · Cơ sở đã kiểm toán"""
  s=s.replace('## B4 · Tổng hợp đã hoàn tất, dừng chờ đánh giá',note).replace('[Phase C](runs/multi_attribute_b4_final/reports/B4_PRIVACY_UTILITY_ANALYSIS_PLAN.md) mới có kế hoạch ghép LR/HGB địa lý và churn hồi cứu. Chưa triển khai. Chờ phê duyệt trước khi tiếp tục.','[Kế hoạch Phase C tại B4](runs/multi_attribute_b4_final/reports/B4_PRIVACY_UTILITY_ANALYSIS_PLAN.md) được lưu để đối chiếu.').replace('**Dừng sau B4.** Chờ đánh giá trước Phase C.','**Dừng sau C1–C2.** Chờ đánh giá, chưa triển khai C3–C5.').replace('và dự kiến phân tích hữu dụng','và phân tích hữu dụng')
  lines=s.splitlines()
  for i,l in enumerate(lines):
   if l.startswith('| 1. Privacy–Utility Trade-off Analysis'):
    lines[i]=f'| 1. Privacy–Utility Trade-off Analysis | Hoàn tất C1 và C2 | [Sáu điểm]({root}/data/privacy_utility_6.csv), [96 đối chứng]({root}/data/component_contrasts.csv) và [kiểm toán]({root}/audit/audit.json). C3 mới là đề xuất. |'
  path.write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':guidance()
