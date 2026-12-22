from c3_results import *
files=[k+'.md' for k in 'C3_FEATURE_NECESSITY_REPORT C3_GROUP_ABLATION_REPORT C3_RESIDUAL_PRIVACY_DIAGNOSTICS C3_TOKEN_LINKABILITY_REPORT C3_PIPELINE_V2_PROPOSAL C3_SCIENTIFIC_AUDIT C4_CONTROLLED_EXPERIMENT_PLAN'.split()]
titles=['Nhu cầu phát hành từng trường','Ảnh hưởng khi bỏ từng nhóm','Tín hiệu tuổi và số dư còn lại','Khả năng liên kết token','Đề xuất Pipeline V2','Kiểm toán khoa học C3','Kế hoạch kiểm soát C4 và C5']
def report(i,body):
 nav=' · '.join(f'[{n}]({files[j]})' for j,n in enumerate(titles) if j!=i)
 (L/files[i]).write_text(f'# {titles[i]}\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+body.strip()+'\n\n---\n\n'+nav+'\n',encoding='utf8')
def tab(a,h):
 def line(row):return '| '+' | '.join(f'{v:.6f}'.replace('.',',') if isinstance(v,float) else str(v) for v in row)+' |'
 assert len(h)==len(a.columns)
 return '\n'.join([line(h),line(['---']*len(h))]+[line(r) for r in a.itertuples(index=False,name=None)])
summary=data('summary');points=data('paired_effects');inventory=data('feature_inventory')
def stats(t,l):
 a=summary[(summary.task==t)&(summary.model==l)]
 return tab(a[['config','roc_auc_mean','roc_auc_std','delta_roc_auc_mean','delta_roc_auc_std','delta_fp_mean','delta_fn_mean']],['Bỏ nhóm','AUC','SD','Δ AUC','SD Δ','Δ FP','Δ FN'])
def rows(a,k):
 return ', '.join(f'{v:.6f}' for v in a[k])
report(0,f"""
## Phạm vi ra quyết định

Mục đích là phân loại churn hồi cứu. exit cần cho bên huấn luyện và đánh giá, luôn nằm ngoài đầu vào. Không có bằng chứng nghiệp vụ bắt buộc phải phát hành riêng bất cứ một trong 26 trường đầu vào Full. G4 có chi phí loại bỏ lớn nhất về AUC churn, kế đến G3. G2 làm thay đổi mạnh hơn khả năng suy luận địa lý so với xếp hạng churn. Chỉ biết đóng góp có điều kiện của cả nhóm, chưa tách tuổi khỏi giới, mã hôn nhân hay nghề.

[Danh mục đầy đủ](../data/feature_inventory.csv) gồm 26 cột nguồn và ba biến tạo thêm. [Thống kê train](../data/feature_train_stats.csv) giữ kiểu, số giá trị thiếu và số mức từng seed cho cả nguồn và biểu diễn. Không thiếu giá trị nguồn trên ba train. Cột vai trò có thể chồng lấp. A cần cho định nghĩa nhiệm vụ, B có thể hữu ích, C có thể dư thừa, D định danh trực tiếp hoặc trường cá nhân trực tiếp, E thuộc tính nhạy cảm hoặc nhãn, F dẫn xuất, G chưa xác minh nhu cầu nghiệp vụ. Cờ D không đòi giá trị duy nhất.

{tab(inventory[['field','roles','groups','release_necessity']].fillna('—').replace({'roles':{'x':'x'}}).apply(lambda col:col.str.replace('|',' / ',regex=False)),['Trường','Vai trò','Nhóm liên quan','Căn cứ phát hành'])}

## Đánh giá theo mục đích

- **G1** không cần thiết cho phép nối trong thiết kế một dòng mỗi bản ghi. Bỏ token tên và địa chỉ làm AUC churn tăng trung bình 0,000189 với LR và 0,000577 với HGB. Với HGB seed 43 lại giảm 0,000390. Điều này ủng hộ xem xét tối thiểu hóa, chưa chứng minh tương đương.
- **G2** là nhóm ưu tiên kiểm tra cho địa lý. Gỡ bốn trường vẫn còn tên có khả năng đại diện cho giới. Không gán tác động của cả nhóm cho từng trường hoặc coi đó là triệt tiêu proxy.
- **G3** cần cân nhắc giá trị sử dụng so với rủi ro tín hiệu tài chính. Chưa xác minh đơn vị hoặc ý nghĩa nghiệp vụ monthly_ir. **G4** liên hệ nhiều nhất với churn trong nhóm được thử. Chưa biết thời điểm tạo điểm và đầu vào sinh điểm, cần xác minh trước khi giữ.
- **G5** bỏ ba trường cho thay đổi trung bình nhỏ. **G6** giữ phạm vi đã khóa gồm số thẻ, số dịch vụ, trạng thái hoạt động, thâm niên. Không gộp engagement_score, digital_behavior, loyalty_level hay các phân đoạn chưa biết công thức vào G6. Các biến còn lại có thể thay thế thông tin đã bỏ.
- ID gốc và digest đều bị loại. origin_province dùng làm nhãn kiểm toán. Không suy ra tác dụng độc lập của băm đối với phân loại. Các nhãn và thuộc tính chỉ được dùng theo vai trò ở từng schema.

## Quan hệ phụ thuộc

[Đồ thị](../figures/png/01_lineage.png) và [danh sách cạnh](../data/feature_lineage.csv) phân biệt phép tính đã xác nhận trong protocol.py với nguồn sinh CSV chưa biết. Hai trường ngày đổi thành số ngày từ epoch. Cả ba giá trị dưới đây được tính sau bảo vệ.

| Đặc trưng | Công thức | Bỏ cùng nhóm |
|---|---|---|
| balance_income_ratio | balance / (monthly_ir + 1) | G3 |
| customer_value_score | 0,4 × engagement_score + 0,4 × credit_sco + 0,2 × tenure_ye | G4 hoặc G6 |
| risk_credit_ratio | risk_score / (credit_sco + 1) | G4 |

[Liên hệ thứ hạng hậu nghiệm](../data/derived_associations.csv) đo trên train, không dùng để thay danh sách fit. Spearman giữa risk_credit_ratio Full và risk_score Raw từ 0,989626 đến 0,989647. Tương ứng customer_value_score với credit_sco khoảng 0,915 và balance_income_ratio với balance khoảng 0,623. Phép tính duy trì thông tin về thứ hạng nguồn. Chưa đo khả năng khôi phục chính xác, cũng chưa tách riêng đóng góp của tỷ số.

## Nguy cơ thông tin tương lai

[Kiểm tra thời gian](../data/temporal_checks.csv) không thấy last_active_date trước created_date trên train. last_transaction_month có hơn 10.000 giá trị riêng ở seed 42, nên không diễn giải như tháng 1–12. AUC khi dùng nguyên chiều số làm điểm trên train khoảng 0,444–0,447 với last_active_date, 0,412–0,413 với last_transaction_month, 0,416–0,417 với active_member và 0,280–0,283 với engagement_score. Dưới 0,5 nghĩa là thứ tự ngược chiều với exit. Đây là rà soát mô tả, không huấn luyện thêm.

Thiếu mốc dự báo, thời điểm ghi nhận exit, cửa sổ tính trạng thái và mã sinh. Không xác nhận được trạng thái hoạt động, lần giao dịch cuối, thâm niên hoặc điểm có dùng thông tin sau biến cố. Cần từ điển trường, thời điểm có sẵn và quy tắc cắt lịch sử nếu chuyển sang dự báo. Việc bỏ G5 không kiểm soát hết dấu vết thời gian ở nhóm khác.
""")
report(1,f"""
## Kết luận chính

Trong sáu phép bỏ nhóm, G2 giảm AUC địa lý nhiều nhất cả ở LR lẫn HGB. AUC churn giảm trung bình lần lượt 0,000323 và 0,000460. Chưa có biên nghiệp vụ để coi mức giảm này là chấp nhận được. [Đồ thị cặp](../figures/png/03_scatter.png) · [Ảnh hưởng trung bình](../figures/png/02_effect.png) · [Độ phân tán](../figures/png/05_stability.png).

## Thiết kế

[Khóa trước fit](../C3_DIAGNOSTIC_PROTOCOL.md) · [126 cấu hình](../data/ablation_configurations.csv) · [Trường bị loại](../data/feature_groups.csv). Full là mốc C3. G1 bỏ tên và địa chỉ, G2 bỏ tuổi, giới, mã hôn nhân và nghề, G3 bỏ balance và monthly_ir, G4 bỏ credit_sco và risk_score, G5 bỏ ba cột thời gian, G6 bỏ nums_card, nums_service, active_member và tenure_ye. Mỗi lần loại cả hậu duệ đã biết. Chỉ lấy phần giao với schema. Điểm phía dưới thuộc validation, không cộng vào 360 tổ hợp B4.

Hiệu bằng ablation trừ Full cùng seed. Điểm địa lý thấp và churn cao là hai hướng mong muốn. SD mẫu dùng mẫu số 2, SD Δ tính sau ghép. FP và FN là thay đổi số dòng trung bình trên 16.000 quan sát mỗi seed. Chọn ngưỡng trên chính validation có thể làm chỉ số tại ngưỡng lạc quan. [Chỉ số từng lượt](../data/validation_metrics.csv) · [Mọi chỉ số trung bình và SD](../data/summary.csv).

## Địa lý · LR

{stats('geography','LR')}

## Địa lý · HGB

{stats('geography','HGB')}

## Churn · LR

{stats('churn','LR')}

## Churn · HGB

{stats('churn','HGB')}

## Tách hiệu ứng xếp hạng và quyết định

{tab(points[points.config=='G2'][['model','seed','privacy','delta_privacy','utility','delta_utility']],['Mô hình','Seed','AUC địa lý','Δ địa lý','AUC churn','Δ churn'])}

- **G2** giảm suy luận ở cả sáu điểm. Chỉ HGB 42 đồng thời tăng AUC churn. AP churn giảm trung bình 0,001832 với LR và 0,001629 với HGB. Brier tăng 0,000102 và 0,000152. Với LR, FP giảm 200 nhưng FN tăng 46,33. Với HGB, FP tăng 96,33 nhưng FN giảm 15,67. Vì ngưỡng thay đổi cùng mô hình, không quy riêng cho loại trường.
- **G3** giảm cả hai AUC ở cả sáu điểm. **G4** làm mất AUC churn nhiều nhất ở cả hai mô hình. Với HGB 42, địa lý tăng 0,001274 trong khi churn giảm 0,004583. Đây là ví dụ mất tiện ích mà không giảm suy luận.
- **G1** làm tăng AUC địa lý ở cả sáu điểm. **G5** tăng cả hai AUC trung bình. **G6** giảm cả hai ở LR và tăng nhẹ cả hai ở HGB. Bỏ trường không bảo đảm giảm rủi ro và các hiệu không cộng được khi loại nhiều nhóm cùng lúc.

## Pareto mô tả

[Bảng 14 điểm](../data/pareto.csv) · [Đồ thị](../figures/png/08_pareto.png) · [42 cặp kể cả Full](../data/paired_effects.csv). So từng mô hình trên trung bình ba seed. Một điểm bị trội nếu có điểm khác cho địa lý không cao hơn và churn không thấp hơn, tốt hơn ít nhất một chiều. LR có Full, G1, G2, G5 trên biên. HGB có Full, G2, G5, G6. G2 trội G3 và G4 theo hai AUC trung bình ở cả hai mô hình. Biên chưa xét bất định, liên kết token hay chi phí sai số và có thể thay đổi với khác biệt nhỏ. Không chọn điểm tối ưu duy nhất.

## Đối chiếu C1–C2

C1 ghi AUC churn Full sát Raw. C2 ghi việc thêm token cho HGB không đổi xác suất trong các đối chiếu lịch sử, còn thay đổi Full gần Noise-only. Việc băm rồi loại khóa không thêm cột học. Token nhất quán giữ nhóm giá trị, danh mục hiếm bị gộp, nhiễu σ = 0,01 có thể giữ nhiều thứ hạng, và các trường còn lại có thể chứa tín hiệu thay thế. Đây là giải thích phù hợp với quan sát, chưa kiểm tra từng cơ chế. Xóa trực tiếp ở C2 so với Raw và bỏ G1 ở C3 so với Full khác mốc và khác tập đánh giá. Không lấy hiệu chéo.
""")
report(2,f"""
## Hai schema chẩn đoán độc lập

HGB duy nhất, không ghép với churn. Từng hàng áp dụng cùng quy tắc Δ và SD như nhánh chính. [Hiệu từng seed](../data/residual_risk.csv) · [Điểm tuyệt đối](../figures/png/04_residual.png).

## Tuổi ≥ 50

B2 loại tuổi, giới, tên và các trường ngoài 14 cột được duyệt. G1 chỉ bỏ địa chỉ. G2 chỉ bỏ married và occupation. G3 bỏ balance, monthly_ir và balance_income_ratio. G4 chỉ bỏ credit_sco. G5 và G6 bỏ ba và bốn trường tương ứng.

{stats('age','HGB')}

G3 có mức giảm AUC lớn nhất, sau đó G2. AUC vẫn là 0,610791 khi bỏ nhóm tài chính. Recall tăng từ 0,650831 lên 0,813572 trong khi precision giảm từ 0,580539 xuống 0,491635. FP tăng trung bình 2.603,33. Thay đổi quyết định ở ngưỡng validation không có nghĩa thứ hạng tốt hơn.

## Số dư ≥ trung vị Raw train

B3.3 loại balance, tỷ số phụ thuộc balance, tên, tuổi, giới và mọi trường ngoài 12 cột đã khóa. Trung vị lấy riêng theo seed và khớp khóa. G3 chỉ bỏ monthly_ir, chính là đối chứng Full 11 trường đã có. Các nhóm còn lại giao schema giống tuổi.

{stats('balance','HGB')}

G3 giảm AUC trung bình 0,027799, còn 0,872329. Đây là chiều bỏ trừ có, ngược quy ước có trừ bỏ trong báo cáo monthly_ir lịch sử. G2 giảm khoảng 0,000700, các nhóm khác có thay đổi nhỏ và có thể tăng. Không thể quy phần AUC còn lại cho riêng một trường chưa tách, suy ra monthly_ir có bản chất nghiệp vụ nào, hay kết luận đã khôi phục giá trị số dư. Tuổi và số dư không dùng cùng danh mục phát hành với churn. Không vẽ Pareto chung.
""")
report(3,f"""
## Phạm vi liên kết

Trong mỗi seed, kiểm tra bằng nhau của nhóm khóa trước và sau token hóa 128 bit theo cột. Không xuất token, khóa, tên, địa chỉ, bảng tra hay xác suất. Học nhãn phổ biến theo khóa train, hòa chọn 0. Đánh giá đúng trên validation trong phần có khóa. [Toàn bộ mẫu số](../data/token_linkability_summary.csv) tách tỷ lệ theo khóa phân biệt và theo dòng. [Biểu đồ](../figures/png/07_linkability.png).

{tab(data('token_linkability_summary')[['seed','field','encoding','train_encoded_keys','covered','correct','conditional_accuracy']],['Seed','Trường','Biểu diễn','Khóa train','Khớp/16.000','Đúng','Đúng khi khớp'])}

## Tên và giới

B1 và B1.1 đã phát hiện proxy tất định trong tập tham chiếu. Đếm lại ở C3 cho kết quả giống nhau với tên và token. Trong ba train có 5.100, 5.100 và 5.097 token tên. Tỷ lệ dòng train thuộc khóa xuất hiện nhiều lần khoảng 99,98%, trên validation khoảng 95,23–95,57%. Seed 44 có 3/4.856 khóa validation chưa gặp, chiếm 10/16.000 dòng. Không dự đoán bằng bảng tra cho những khóa mới.

LR và HGB đặt min_frequency = 20 và max_categories = 128. Có 5.043, 5.048 và 5.063 tên dưới 20 lần. Sau gộp còn 58, 53 và 35 nhóm. Độ đúng khi tra lại bằng nhóm mã hóa gần 0,51. LR chuyển khóa lạ vào nhóm hiếm khi có, HGB gán NaN nên chỉ tra trên phần đã biết. Phạm vi khớp sau gộp không còn là khớp tên. Đây là phép tra mode sau encoder, không phải kết quả phân loại của LR/HGB. Việc bên học gộp danh mục không ngăn bên có bản phát hành dùng token chi tiết.

## Địa chỉ và địa lý

16 khóa địa chỉ mỗi train đều lặp, phủ trọn validation, không có khóa dưới 20. Độ đúng tra địa lý theo nhóm địa chỉ khoảng 0,495–0,504. Độ phủ lớn không kéo theo độ đúng cao. Không suy ra thuộc tính an toàn trước nguồn phụ khác.

## Ranh giới kết luận

Liên kết chỉ cho biết hai giá trị bằng nhau trong cùng ánh xạ. Suy luận thuộc tính dùng tham chiếu gán nhãn để dự đoán. Xác định trực tiếp danh tính và khôi phục chính xác giá trị gốc là hai mục tiêu khác, không thực hiện. Không có yêu cầu nối bản ghi trong phân loại hồi cứu đang xét. G1 không cho thấy lợi thế AUC churn trung bình của việc giữ hai token. Không suy ra mọi nghiệp vụ đều có thể bỏ liên kết.
""")
