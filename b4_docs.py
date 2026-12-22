from b4_report import *
limits="""## Cách đọc khoảng tin cậy

Mỗi khoảng percentile 95% dùng cùng chỉ số lấy lại có hoàn lại trong từng lớp ở hai vế. Khoảng điều kiện trên mô hình và ngưỡng đã khóa. Không bao quát biến thiên do huấn luyện lại. Ba tập test cùng lấy từ một nguồn. [Số dòng chung](../statistics/seed_overlap.csv) là 3.205, 3.202 và 3.218 trên 16.000 theo các cặp 42–43, 42–44 và 43–44. Nhiều phương pháp còn dùng cùng test. Không coi 180 cặp là 180 phép thử độc lập.

Có 90 CI dùng 200 lần lặp và 90 CI dùng 2.000. Nhóm đầu chỉ có khoảng năm mẫu mỗi đuôi 2,5%, nên phân vị nhạy hơn với RNG. Khác cả nhiệm vụ giữa hai nhóm, không thể quy chênh lệch số CI âm cho số lần lặp. CI chứa 0 không chứng minh tương đương. Không suy p-value hoặc kết luận xếp hạng từ CI Full − Raw.

## Phân tích độ nhạy đề xuất, chưa chạy

Đăng ký trước nhóm giả thuyết theo đích và ngưỡng thay đổi thực tiễn riêng cho từng metric. Nếu được duyệt, dùng số lần lặp thống nhất và cùng luồng lấy mẫu theo dòng trong mỗi so sánh, giữ riêng CI cũ. Xử lý phụ thuộc bằng lấy mẫu cụm theo ID giữ liên kết giữa lần chia, báo cả từng seed. Xem xét khoảng đồng thời max-T hoặc Holm trên p-value từ kiểm định hợp lệ được định trước. Đối chiếu độ lớn và CI với ngưỡng thực tiễn. Ba seed không đủ để ước lượng chắc chắn biến thiên giữa tập huấn luyện."""
(S/'statistical_limitations.md').write_text('# Giới hạn thống kê\n\n'+limits,encoding='utf8')
report(1,f"""
## Phạm vi kiểm tra

Từ [bảng nguồn](../audit/source_integrity.csv), kiểm tra 3.988 tệp trước và sau B4. 2.232 tệp có mã SHA-256 tham chiếu khớp. 1.756 tệp còn lại chỉ chứng minh được trạng thái trong cửa sổ kiểm toán. Ba tệp hướng dẫn được cập nhật có chủ đích. Bản thảo, kết quả và giao thức gốc giữ nguyên. [Chỉ mục](../audit/evidence_index.csv) dùng đường dẫn workspace. SHA-256 xác nhận tính toàn vẹn theo mốc có sẵn, không xác nhận tác giả.

## Kiểm kê và quy tắc hợp nhất

{table(x.groupby(['source_phase','source_file']).size().reset_index(name='rows'))}

[Khóa chính](../master/experiments_360.csv) gồm target, method, condition, seed. Tích Descartes đủ 360 khóa, 60 mỗi đích. Bỏ condition cho 180 cặp. Chỉ lấy một bảng địa lý và một bảng B3.4 hợp nhất. 134 probe gốc cộng 10 phục hồi V2 trong 144, chín cặp có ít nhất một vế phục hồi. Loại fit lỗi, pilot, fine-tuning và ablation khỏi ma trận. [Provenance](../master/protocol_provenance.csv) chỉ đến dòng nguồn tính cả tiêu đề, giao thức, schema, nhãn và artifact trong workspace. Số vòng thực tế không ghi cho 12 tổ hợp bảng địa lý, giữ NA. max_iter là trần, không suy ra số vòng từ trần. Trường trống khác giữ NA khi không áp dụng hoặc thiếu bản ghi.

Tính lại điểm theo loại nhiệm vụ, lấy trung bình, SD mẫu với mẫu số 2, min, max, n = 3. Lấy hiệu trong seed rồi tính SD trên ba hiệu. Kiểm tra trung bình hiệu bằng hiệu trung bình, dung sai tuyệt đối 10⁻¹². Kiểm tra Macro F1 từ 840 dòng lớp. Chỉ làm tròn khi trình bày.

## Khoảng ghép cặp

{table(ci)}

69 âm, 111 chứa 0 và 0 dương. Mỗi chiều là một cách đếm lại cùng 180 cặp. Pooling NA chỉ mô hình bảng. Đối chiếu khóa, dấu, chỉ số, nguồn, cận có thứ tự và Δ từng cặp. Đọc CI 200 lần từ tệp đã ghim, không tái sinh mẫu. Với 90 cặp 2.000 lần, tính lại hai phân vị từ mẫu lưu, gồm chín cặp phục hồi. [Giao thức từng nguồn](../statistics/bootstrap_protocols.csv) và [thống kê](../statistics/ci_summary.csv).

[12 lượt bỏ trường](../ablation/monthly_ir_12.csv) có khóa riêng. Đối chiếu 12 hiệu có trừ bỏ và sáu hiệu Full trừ Raw về AUC, Brier, log loss, balanced accuracy và F1. Cả 18 CI AUC khớp phân vị lưu. Không cộng 18 CI này vào 180.

{limits}

## Sai khác và chi phí

README cũ ghi sáu cấu hình Raw khớp Bảng VII. [Đối chiếu từng ô](../audit/paper_cells_122.csv) xác định năm, ngoại lệ LR seed 42. Đã cập nhật hướng dẫn, bảo toàn báo cáo lịch sử.

{table(rd(S/'cost.csv'))}

Thời gian forward tính bằng giây từ B3.4 cho mỗi encoder trên ba đích mới. Mỗi đích có một Raw dùng chung và ba Full. RAM và bộ nhớ GPU dự trữ là cực đại ghi nhận theo MiB. Không tính lặp theo pooling, không cộng chi phí huấn luyện probe hoặc suy ra thời gian toàn dự án.
""")
report(3,"""
## Từ bản thảo đến đồ án

Đọc trực tiếp FINAL_NCKH_FJCAI2027.docx, mục phương pháp và bảng IV–VIII. Đối chiếu 122/122 giá trị tham chiếu với bản thảo trước khi so tái dựng. [Bằng chứng từng ô](../audit/paper_cells_122.csv) lưu số công bố, chữ số in, kết quả tái dựng, sai khác và cờ khớp.

Bài báo | Tái dựng | Khớp khi in | Sai khác | Mở rộng đồ án | Khám phá hậu nghiệm
---|---|---|---|---|---
IV · phân loại địa lý | LR/HGB Raw và Full | 8/16 | Full lệch cả bốn chỉ số mỗi mô hình | Thêm tám probe | Xếp hạng theo đích
V · chỉ số bổ sung | Tổng hợp theo seed | 8/16 | Còn tám ô lệch | Lưu chỉ số phụ theo nhiệm vụ | So sánh chênh mốc
VI · ΔAUC và CI | Sáu cặp địa lý bảng | 1/18 | LR 42 đổi phân loại CI | 180 cặp chính | Đếm dấu CI, phân tách giao thức
VII · threshold và confusion | 12 cấu hình theo seed | 25/60 | LR Raw 42 và sáu Full lệch | Truy nguồn theo seed | Định vị sai khác từng ô
VIII · churn | ROC-AUC, AP, F1 | 5/12 | Bảy ô lệch | Chuẩn bị đầu vào Phase C | Chưa phân tích trade-off

**47/122 khớp và 75/122 lệch** ở độ chính xác công bố. Năm bộ Raw khớp toàn bộ Bảng VII theo từng cấu hình. LR Raw 42 có ngưỡng 0,52772 so với 0,5277496269857551. TN/FP/FN/TP từ 5453/2517/4723/3307 thành 5454/2516/4724/3306. LR Full có Recall 0,4064 so với 0,453923, F1 0,4769 so với 0,506083. HGB Full có Recall 0,3170 so với 0,333250, F1 0,4166 so với 0,430228. AUC Full HGB 0,5863 so với 0,586649. AUC gần nhau vẫn có thể cho quyết định khác tại ngưỡng đã khóa.

CI địa lý LR 42 trong bài [−0,00194, −0,00011], tái dựng [−0,00132264, +0,00068449]. Cả sáu CI tái dựng bảng địa lý chứa 0. Cách khởi tạo RNG theo seed và trường là giả định tái dựng hậu nghiệm. Chưa xác định được mã gốc hay nguyên nhân duy nhất của chênh lệch. Không hiệu chỉnh theo test để ép khớp.

## Đơn vị đếm

- Giao thức bài báo có hai tác vụ, hai mô hình, ba seed và năm biểu diễn phân biệt, thành 60 fit. Chín điều kiện kể cả bốn bí danh cho 108 dòng chỉ số tái dựng.
- 60 tổ hợp địa lý mở rộng dùng lại 12 dòng LR/HGB Raw và Full, thêm 48 probe. Đây là một phần của 360.
- 300 tổ hợp cho năm đích bổ sung đưa tổng lên 360. Mười phục hồi nằm trong tổng này. 12 ablation nằm ngoài. Không cộng fit, chỉ số, cặp hoặc các bảng dùng chung thành số thí nghiệm mới.
""")
report(4,"""
## Những đóng góp có bằng chứng

Đóng góp | Sản phẩm có thể kiểm tra | Giới hạn của tuyên bố
---|---|---
Đánh giá nhiều thuộc tính | [Sáu schema](../master/schemas.csv) và 60 tổ hợp mỗi đích | Đo sáu kịch bản, chưa đánh giá suy luận đồng thời đa nhãn
So sánh mô hình dị thể | [Mười phương pháp](../master/model_rankings.csv), HGB đứng đầu bốn đích | Hạng mô tả trên benchmark
Probe tuyến tính | [Lịch sử giao thức](../master/protocol_provenance.csv), bốn encoder × hai pooling | Chưa so sánh đồng nhất tài nguyên hay fine-tuning
Kiểm toán proxy | [RQ5](B4_RESEARCH_QUESTIONS_AND_FINDINGS.md) tách độ phủ tra cứu và phân biệt xác suất | Phụ thuộc ánh xạ và tham chiếu
Ablation | [12 hiệu](../ablation/monthly_ir_pairs_12.csv) đều dương | Bằng chứng dự đoán trên hai mô hình
Rủi ro còn lại | [Đối chiếu theo đích](../master/target_comparison.csv) tách điểm Full khỏi độ giảm | Không chứng nhận riêng tư
Khả năng kiểm toán | [Đối chiếu bản thảo](../audit/paper_cells_122.csv), dấu vân tay nguồn và 180 cặp truy xuất được | Tái dựng phương pháp còn sai khác số liệu

Đồ án hiện thực hóa hướng encoder được đề cập trong bài báo và mở rộng đo lường trên năm thuộc tính. Kết quả mạnh để trình bày khi bảo vệ là sự khác nhau giữa nghề và số dư dưới hai nhóm đối thủ. Các phân tích thứ hạng, cực trị, độ ổn định và đếm CI ở B4 là hậu nghiệm. Cần tổng quan tài liệu có tiêu chí trước khi tuyên bố tính mới khoa học. Chưa có căn cứ phân công để quy đóng góp cá nhân.
""")
report(5,"""
## Giá trị phép đo

ROC-AUC đo xếp hạng hai lớp. Macro F1 cho các lớp trọng số ngang nhau và nhạy với quy tắc quyết định. Không ghép thành chỉ số chung. Mã hôn nhân chưa giải nghĩa và thiếu dự đoán lớp thiểu số cho thấy cần đọc [recall theo lớp](../statistics/per_class.csv). Mốc ngẫu nhiên theo prior phụ thuộc phân bố và lần sinh. Chênh rất nhỏ quanh mốc chưa đủ để suy luận có hoặc không có thông tin.

## Giá trị nội tại

Schema và loại trường thay đổi theo đích. Token hóa bảo toàn quan hệ bằng nhau, nhiễu số và cách tuần tự hóa có thể tác động khác lên mô hình bảng và encoder. So sánh hai đầu Raw và Full không cô lập từng mô-đun. Trần số vòng khác nhau giữa giao thức và 10 lượt phục hồi cần được giữ trong provenance. [Đối chứng](../ablation/ablation_summary.csv) chỉ cô lập thay đổi tập trường trong thiết kế đã khóa. Không suy ra cơ chế tạo dữ liệu. Thiếu mã sinh khiến quan hệ phụ thuộc ẩn chưa loại trừ hoàn toàn.

## Giá trị ngoại tại

Dữ liệu tổng hợp, chia ngẫu nhiên và đối thủ có nhãn cùng phân phối giới hạn phép suy rộng. Chưa đo dịch chuyển thời gian, tấn công liên kết từ nguồn ngoài hay năng lực của đối thủ khác. AUC gần 0,5 không chứng minh vô danh. Churn hồi cứu không chứng minh dự báo tương lai hoặc khả năng triển khai ngân hàng.

"""+limits)
report(6,"""
**Trạng thái đề xuất. Phase C chưa triển khai.**

## Đầu vào đã chuẩn bị

[Bảng churn](../statistics/churn_input.csv) giữ 12 dòng Raw và Full từ runs/final_reconstruction/metrics.csv. [Bảng chính](../master/experiments_360.csv) có 12 dòng tương ứng khi lọc Geographic và LR/HGB. Churn là tiện ích hồi cứu, nằm ngoài sáu thuộc tính nhạy cảm. Không gán churn của mô hình bảng cho Transformer. Năm đích khác dùng schema riêng, chỉ trình bày bối cảnh.

## Quy trình sau phê duyệt

1. Khóa nguồn và kiểm tra lại SHA-256, seed, phân hoạch, thứ tự bản ghi, quy tắc nhãn, biến đầu vào, ngưỡng validation và chiều của chỉ số. Ánh xạ LR/HGB sang tên chuẩn và chuẩn hóa chữ hoa điều kiện. Yêu cầu một dòng mỗi tác vụ × mô hình × điều kiện × seed. Dừng nếu thiếu, lặp hoặc khác biểu diễn.
2. Lập sáu điểm theo mô hình × seed. Trục ngang là ΔAUC địa lý, trục dọc là ΔAUC churn, đều Full trừ Raw. Trục ngang âm biểu thị giảm phân biệt địa lý, trục dọc âm biểu thị giảm tiện ích. Giữ cả bốn AUC tuyệt đối và nguồn mỗi điểm.
3. Đọc AP, F1, balanced accuracy và FN/FP ở ngưỡng đã khóa. Phân biệt xếp hạng và chi phí lỗi. Báo trung bình và SD mẫu theo mô hình cùng từng seed. Ghi riêng CI địa lý hiện có, không gán sang churn hoặc vẽ vùng tin cậy chung khi chưa có giao thức.
4. Đặt ngưỡng chấp nhận thực tiễn trước diễn giải nếu có căn cứ nghiệp vụ. Nếu thiếu, báo chiều và độ lớn, tránh chọn cấu hình tối ưu từ test. Đề xuất phân tích độ nhạy riêng nếu cần phê duyệt.

## Điều kiện nghiệm thu dự kiến

Bảng sáu điểm truy xuất về 24 dòng, đồ thị hai trục, bảng sai số tại ngưỡng, diễn giải cả trường hợp mất hữu dụng hoặc tăng suy luận, kiểm toán không đổi nguồn. Chưa ghép, chưa tính hiệu tiện ích và chưa xây dựng phần mềm ở B4.
""")
