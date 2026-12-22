from c51_audit import *
files=[k+'.md' for k in 'C5_1_CONFIRMATION_READINESS_AUDIT C5_1_DATA_INDEPENDENCE_AUDIT C5_1_ROBUSTNESS_PROTOCOL_PROPOSAL C5_1_PRIVACY_UTILITY_STATISTICAL_PLAN C5_1_OPERATIONAL_COST_ANALYSIS_PLAN C5_1_RESIDUAL_PRIVACY_EXTENSION_PLAN C5_1_TEMPORAL_LEAKAGE_AUDIT C5_1_RESOURCE_ESTIMATE C5_2_EXECUTION_PROPOSAL'.split()]
titles=['Điều kiện xác nhận Candidate A','Tính độc lập của dữ liệu','Giao thức đánh giá độ bền nội bộ','Kế hoạch thống kê Privacy–Utility','Độ nhạy với chi phí sai số','Rủi ro còn lại trên sáu thuộc tính','Rò rỉ thông tin theo thời gian','Dự toán tài nguyên','Đề xuất thực hiện C5.2']
def table(df,fields,heads,n=3):
 a=df[fields.split()];head=heads.split('|');assert len(a.columns)==len(head)
 def line(row):return '| '+' | '.join('NA' if pd.isna(x) else f'{x:.{n}f}'.replace('.',',') if isinstance(x,float) else str(x) for x in row)+' |'
 return '\n'.join([line(head),line(['---']*len(head))]+[line(r) for r in a.itertuples(index=False,name=None)])
def report(i,body):
 nav=' · '.join(f'[{v}]({files[j]})' for j,v in enumerate(titles) if i!=j)
 (L/files[i]).write_text('# '+titles[i]+'\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+body.strip()+'\n\n---\n\n'+nav+'\n',encoding='utf8')
decisions=[
 ('Xác nhận độc lập bằng dữ liệu hiện có','NO-GO','Chưa có nguồn mới, khóa khách hàng liên nguồn và bằng chứng chưa quan sát.'),
 ('Mô tả hồi cứu từ C1–C4','GO','Dùng kết quả đã lưu và ghi rõ phạm vi hậu nghiệm.'),
 ('C5.2 · Phân tầng lặp có validation bên trong','CONDITIONAL GO','Khóa giao thức mới, kiểm tra tầng lớp và được phê duyệt trước fit.'),
 ('Nested CV đầy đủ','CONDITIONAL GO','Chỉ cân nhắc nếu cần chọn giữa nhiều chính sách hoặc ước lượng ngưỡng bằng dự đoán chéo.'),
 ('Chia nhóm khách hàng hiện nay','NO-GO','id duy nhất theo dòng chưa xác minh quan hệ khách hàng.'),
 ('Độ nhạy chi phí C4','GO','So sánh mô tả, không đặt biên hay chọn mô hình.'),
 ('Phơi lộ balance sau nhiễu','CONDITIONAL GO','Đánh giá biến dạng riêng sau phê duyệt.'),
 ('Controlled inference bổ sung trên V2','CONDITIONAL GO','Khóa schema theo đích, nguồn và quy tắc rò nhãn trước khi thử.'),
 ('Bốn Frozen Transformer trong lượt đầu','NO-GO','Chi phí tăng mạnh, không cần để trả lời câu hỏi độ bền LR/HGB.'),
 ('Dự báo tương lai hoặc triển khai thực tế','NO-GO','Thiếu ngày cắt, nguồn, chi phí và xác nhận độc lập.')]
save(D/'decisions.csv',[dict(option=o,recommendation=r,condition=c) for o,r,c in decisions])
report(0,f"""
## Quyết định

**Chưa đủ điều kiện xác nhận độc lập.** Trong phạm vi dự án chỉ xác minh được một benchmark tổng hợp 80.000 dòng. Phương án khả thi nhất là kiểm tra độ bền nội bộ của V1 Full và Candidate A bằng LR/HGB. Đây là đề xuất chờ duyệt, chưa tạo fold hoặc chạy đánh giá mới.

{table(data('decisions'),'option recommendation condition','Phương án|Kết luận|Căn cứ hoặc điều kiện')}

GO chỉ ra việc có thể sử dụng với phạm vi đã nêu. CONDITIONAL GO yêu cầu điều kiện còn thiếu và phê duyệt thực nghiệm riêng. NO-GO áp dụng với chứng cứ hoặc phạm vi hiện tại.

## Cơ sở khoa học

C1–C2 ghi nhận thay đổi AUC nhỏ nhưng đánh đổi lỗi theo điểm cắt. C3 ưu tiên loại đồng thời tên, địa chỉ, tuổi, giới, mã hôn nhân và nghề. C4 có 12 fit mới và 36 hàng C3 dùng lại. Thay đổi ROC-AUC validation trung bình V2 trừ Full ở địa lý là −0,048571 với LR và −0,050151 với HGB. Churn lần lượt −0,000101 và −0,000241. Đây là lý do nghiên cứu độ bền, không dùng để đặt biên chấp nhận. Không có xác suất Full C3 theo dòng để khôi phục số quyết định đổi giữa hai phiên bản.

B4 trước đó ghi nhận HGB Full suy luận nhóm số dư với AUC khoảng 0,896071 trên schema riêng đã ẩn số dư. Kết quả đó không đo bảo vệ số dư của A. V2 hiện còn phát hành balance sau nhiễu và tỷ số phụ thuộc. Cần báo riêng phơi lộ và suy luận có kiểm soát.

## Phạm vi kiểm toán

[Danh mục tài liệu](../audit/document_index.csv) ghi nguồn DOCX và tài liệu đã đọc. Đối chiếu trực tiếp protocol.py, evaluation.py, main.py, c3_run.py, pipeline_v2_candidate_a.py và mã C4 với [dấu vân tay](../audit/source_integrity.csv). Đã kiểm tra manifest B4, C1–C2, C3, C4 lần lượt 109, 64, 53 và 102 thành phần. Khóa C3 là `{sha(Q/'locked_protocol.json')}`. Khóa C4 là `{sha(O/'protocol/locked_protocol.json')}`.

Candidate A có 17 nguồn và 3 đặc trưng dẫn xuất. Đã đối chiếu danh sách trong mã với khóa và bảng phát hành. Dùng lại bằng chứng C4 về 3.840.000 ô khớp và không gọi token hóa. C5.1 không tái chạy release hay mô hình. Rà soát số liệu dựa trên chỉ số, số đếm và chỉ mục đã lưu. Chỉ đọc cột id để kiểm tra khóa nguồn, không dùng để ghép danh tính. Không đánh giá lại test, không tạo xác suất hoặc embedding. [Audit](../audit/audit.json) nêu giới hạn kiểm tra.

## Điều kiện mở xác nhận độc lập

Cần tập mới chưa dùng cho lựa chọn, nguồn và thời điểm thu nhận rõ, khóa khách hàng ổn định có thể đối chiếu việc giao mẫu trong môi trường được phép, tiêu chí loại và phân tích định trước, cỡ mẫu và chi phí có căn cứ. Nếu dùng dữ liệu tổng hợp mới cùng bộ sinh, kết luận chỉ trong phạm vi cơ chế sinh đã xác minh. Đánh giá ngân hàng thật cần mẫu đại diện độc lập, thẩm định nhãn, quyền sử dụng và kiểm tra dịch chuyển. Không tự chuyển phương án nội bộ thành xác nhận.
""")
report(1,f"""
## Nguồn thực tế

Nguồn đã xác minh là data/vietnam_bank_churn_2025.csv, 80.000 × 26, SHA-256 `{sha(raw)}`. protocol.py ghim commit a2d095894718cc05ca904c00a4947a8eeb282774. Đây là dấu vết phiên bản tệp, chưa xác nhận công thức sinh, đơn vị khách hàng, tham số bộ sinh, mốc thời gian hay quá trình lấy mẫu.

Đã rà soát cây workspace và mục lục sáu ZIP dự án, loại môi trường ảo, kho phiên bản, cache và liên kết ngoài. [Nguồn ứng viên](../audit/source_candidates.csv) và [loại tệp](../audit/project_file_types.json) ghi phạm vi. Chỉ một bảng đầu vào nhận diện được theo schema benchmark. Các bản dựng, optionB/cloud_validation, tập con pilot, tệp xác suất, mảng biểu diễn và hồ sơ bàn giao không cung cấp quần thể mới có chứng từ độc lập. Không giải tuần tự mô hình, không mở dữ liệu ngoài dự án để tìm mẫu mới. Kết luận là **không tìm thấy tập đủ bằng chứng độc lập**, không phải chứng minh mọi tệp nhị phân đều không thể chứa dữ liệu khác.

## Lịch sử sử dụng

- Tái dựng và các thí nghiệm địa lý, B2–B3.4.1 đã sử dụng train, validation và test theo vai trò tương ứng. B4 tổng hợp test lịch sử. Option B đã nhìn phân phối toàn bộ khi đề xuất mốc tuổi. B1 tra cứu tên trên train và validation.
- C1–C2 đọc xác suất lịch sử. C3 dùng train và validation để ưu tiên A. C4 dùng lại validation, chỉ fit mới A. Không có test mới ở C3–C4. Điều này không xóa tiếp xúc với test của các giai đoạn trước.
- split_indices.csv chuẩn có SHA-256 `{sha(Z/'split_indices.csv')}`. Trong [34 tệp phân hoạch](../data/split_artifacts.csv), 24 tệp trùng đúng thứ tự của seed tương ứng và 10 tệp là tập con. first_build và verified_run có hash byte khác nhưng cùng bộ ba seed, vai trò, chỉ số và thứ tự sau parse. Tệp phân hoạch chỉ chứng minh phân công dòng, không chứng minh mỗi pilot đều đã chấm mọi phần.

## Mức độ giao nhau

Mỗi seed có 48.000 train, 16.000 validation và 16.000 test, không giao trong seed. Mỗi bảng dưới đây ghi số dòng chung. Hàng thuộc seed thứ nhất, cột thuộc seed thứ hai. [Ma trận đầy đủ](../data/partition_overlap.csv) có cả tỷ lệ theo hàng và Jaccard.

| Seed | Hàng | Train | Validation | Test |
|---|---|---|---|---|
"""+'\n'.join('| '+str(i)+'–'+str(j)+' | '+k+' | '+' | '.join(str(int(data('partition_overlap').set_index(['seed1','seed2','part1','part2']).at[(i,j,k,l),'shared'])) for l in ['train','validation','test'])+' |' for i,j in [(42,43),(42,44),(43,44)] for k in ['train','validation','test'])+f"""

{table(data('exposure'),'part unique_rows times_0 times_1 times_2 times_3','Vai trò|Dòng phân biệt|0 lần|1 lần|2 lần|3 lần')}

Test hợp có 38.990 dòng, gồm 615 dòng thuộc test cả ba seed. Phần bù có 41.010 dòng. Trong đó 17.427 từng ở train cả ba lần và 23.583 từng xuất hiện ở validation ít nhất một lần. Không dòng nào chưa từng được phân vào một vai trò. Xem [27 tổ hợp](../data/three_seed_patterns.csv) và [tần suất tiếp xúc](../data/exposure_patterns.csv).

## Giới hạn theo khách hàng

id đủ 80.000 giá trị phân biệt, không thiếu. Khóa này chỉ xác nhận dòng. Không biết một khách hàng có thể có nhiều id, cách sinh khách hàng giả hoặc liên kết qua đợt phát hành. Tên trùng, địa chỉ nhóm và token không phải khóa khách hàng đã xác minh. Group split theo id hiện tại suy biến thành chia dòng. Không tự suy danh tính từ các trường khác.

**A · Independent confirmation** cần mẫu chưa dùng và có nguồn, kiểm soát giao khách hàng và khóa phương pháp trước khi mở nhãn. **B · Internal robustness evaluation** thay đổi phân hoạch trong quần thể đã xem để đo độ nhạy. **C · Exploratory retrospective analysis** mô tả bằng chứng đã quan sát, gồm phân tích chi phí C4. Hiện chỉ B có điều kiện và C khả thi.
""")
report(2,"""
## Phương án chính đề nghị cho C5.2

**Ba lần lặp, mỗi lần năm fold ngoài phân tầng, bên trong có validation riêng.** Cố định Candidate A, không tìm mô hình tối ưu. Loại khỏi mọi vai trò mới hợp 38.990 dòng test lịch sử. Đề xuất dùng 41.010 dòng còn lại để tránh tái sử dụng test. Đây là lựa chọn thiết kế bảo thủ. Mẫu nhỏ hơn và được chọn theo lịch sử phân tầng nên không so trực tiếp mức AUC với C4 hay coi là độc lập.

| Thiết kế | Giá trị | Hạn chế và quyết định |
|---|---|---|
| Repeated stratified 5-fold × 3, validation riêng | Đo độ nhạy của chia tập và quy trình đặt ngưỡng cố định | Ưu tiên, 120 fit |
| Nested CV đầy đủ, ba fold trong | Tạo dự đoán chéo trong phần phát triển nếu có lựa chọn phức tạp | 480 fit nếu refit, chưa cần khi đã cố định ứng viên và quy tắc ngưỡng |
| Group-aware | Khóa khách hàng đi cùng một phía ở mọi tầng | Chưa có khóa phù hợp, chỉ mở sau xác minh |
| Đổi seed và gọi là xác nhận | Không xử lý tiếp xúc lịch sử | Loại |

## Thực hiện đề xuất cho từng lần lặp

1. Khóa trước SHA nguồn, mã, môi trường, danh mục cột, vai trò các split cũ và kế hoạch mới. Chỉ dùng row_index gốc để tạo danh sách dòng đủ điều kiện. Kiểm số lượng từng tầng trên tập phát triển sau phê duyệt. Không mở nhãn từ phần test cũ.
2. Phân tầng đồng thời theo 2 × chỉ báo TP.HCM + exit. Đề xuất seed chia ngoài 5101, 5102, 5103, xáo trộn có tái lập. Mỗi dòng làm đánh giá ngoài một lần mỗi lặp. Mỗi nếp có 8.202 ngoài và 32.808 phát triển. Chia 25% phần phát triển làm validation nội bộ, còn 24.606 để fit và 8.202 đặt ngưỡng. Ghi rõ seed trong theo 5200 + 10 × chỉ số lặp + chỉ số fold, đánh số từ 1. Chưa tạo phân hoạch.
3. Dùng cùng row_index và thứ tự cho hai pipeline, hai tác vụ và hai mô hình. Đề xuất giữ seed bảo vệ và random_state mô hình tương ứng 42, 43, 44 theo lần lặp, cố định trong mỗi lần. Như vậy độ phân tán giữa lần lặp gồm cả tác động chia tập và RNG. Không tuyên bố cô lập hai nguồn này. Chia tập không điều khiển vị trí nhiễu.
4. Dựng Full theo c3_run.full với ánh xạ 128 bit học theo thứ tự CSV trên phần fit. Áp dụng đóng băng cho hai phần còn lại, không học tần suất hay mode từ chúng. Tên mới theo quy tắc C3 dùng tiếp luồng mã, tách trạng thái theo phần áp dụng để không cho ngoài tác động vào trong. Kiểm tra tính nhất quán khóa lặp, tránh va chạm. Nếu địa chỉ chưa gặp, dừng nếp theo quy tắc C3, không tự mở rộng từ điển. Mã C3 cũ nhận hai phần, cần kiểm thử bộ điều phối ba phần trước chạy, không truyền phần ngoài vào fit.
5. Dựng A bằng pipeline_v2_candidate_a.release từ vị trí CSV gốc, không tạo token, 17 nguồn và 3 dẫn xuất. Khóa [schema](../data/candidate_schema.csv) 26/20, loại nhãn và ID. Giữ seed-and-field và dòng đệm 80.000 để nhiễu nhân Gaussian σ = 0,01 giữ đúng vị trí balance, monthly_ir, credit_sco, risk_score. Tính ba dẫn xuất sau nhiễu. So chính xác A với hình chiếu Full theo dòng và kiểu, kiểm bất biến với trường cấm. Không đưa chỉ số dòng vào learner.
6. Fit riêng LR và HGB cho từng nhãn trong từng phiên bản bằng evaluation.make_model. Trung vị, chuẩn hóa số, mode, nhóm hiếm min_frequency 20, max_categories 128, one-hot LR và ordinal HGB chỉ fit trên 24.606 dòng. LR C=1, LBFGS, trần 1.000. HGB 150 vòng, 15 lá, learning rate 0,08, L2=1, không early stopping. Giữ mặc định C3 và vị trí cột theo schema, không thêm trọng số.
7. Chọn ngưỡng trên 8.202 validation nội bộ. Khóa mô hình và ngưỡng trước khi tính xác suất phần ngoài. Không refit train + validation ở phương án chính. Không chọn phương án dựa trên ngoài. Khóa cả lịch chạy trước khi đọc kết quả, chỉ mở tổng hợp khi mọi cặp hợp lệ.

## Khi nào đổi thiết kế?

Một validation bên trong đã tách chọn ngưỡng khỏi đánh giá ngoài. Nếu cần chọn giữa nhiều chính sách, phải đăng ký lại phương án nested. Chỉ tạo điểm OOF từ ba fold trong, chọn chính sách và ngưỡng trong đó rồi fit lại trên toàn phát triển, giữ nguyên ngưỡng trước đánh giá ngoài. Kiểm tra sự thay đổi thang điểm do refit. Nếu có khóa khách hàng thật, phân nhóm cả hai tầng, chấp nhận kích thước xấp xỉ, kiểm giao nhóm bằng 0 và phân bố lớp. Khi không đủ nhóm, dừng để sửa thiết kế trước khi xem kết quả.
""")

