# Tám trách nhiệm của Modular Pipeline

Các bước là trách nhiệm logic. Nhiều bước nằm trong cùng một hàm, giao diện không được giả lập tám tiến trình hoặc thời gian riêng. Các mức dưới đây nói về mã nghiên cứu. Chưa có dịch vụ web.

| Bước và vai trò | Vào → ra và hiện thực | V1 Full / Candidate A | Lỗi và mức dùng lại |
|---|---|---|---|
| 1. Xác thực, fingerprint | protocol.load_data(Path) → DataFrame, DataFrame nhãn, hex nội bộ. main.load_partitions kiểm chỉ mục lưu | Cả hai cần nguồn hợp lệ. A.release tự kiểm index, không tự đọc CSV | Thiếu cột, ID null/trùng, exit sai, thiếu lớp. Có sẵn cho benchmark, cần adapter kiểm hash, đủ 26 cột, thứ tự, kiểu và ngày |
| 2. Chính sách PII | protocol.CONDITIONS, DIRECT, IDENTITY, LABELS, release_features và A.INPUTS. DataFrame → tập cột | V1 bỏ origin_province và exit, thao tác theo tên cột. A chọn đúng 17 nguồn trước biến đổi, bỏ G1 tên/địa chỉ và G2 age/gender/married/occupation | V1 có thể để lọt cột lạ, A thiếu nguồn gây KeyError. Áp danh sách đóng ở biên |
| 3. Token | protocol.tokenize(Series, Generator) → Series chuỗi hex 32 ký tự, giữ thiếu | V1 mỗi trường riêng, unique theo thứ tự, tránh trùng trong bảng, seed [s,1,vị trí DIRECT]. A bỏ qua vì không có DIRECT | Không có vault hay ánh xạ xuyên phiên. Dùng cho fixture có kiểm tra equality, không trả chuỗi |
| 4. Định danh | release_features dùng SHA-256 trên UTF-8 của column:value rồi drop IDENTITY → DataFrame không khóa | V1 Full băm nếu hiện diện rồi loại, kể cả Raw cũng loại khóa. A loại từ allowlist, vòng băm rỗng. Nhánh V1 đã chiếu trước như c3_run.full cũng có thể không còn ID | Kiểm cả tên thay thế và index, từ chối nếu còn khóa. Không có hàm hash service riêng |
| 5. Nhiễu | release_features, số → float. x × (1 + ε), ε Gaussian σ=0,01, seed-and-field [s,j] | Cùng thứ tự balance, monthly_ir, credit_sco, risk_score. A reindex 0…79999 trước khi gọi | Thiếu cột, NaN, sai vị trí làm sai so sánh. Dùng lại khi stream và vị trí khớp |
| 6. Đặc trưng | release_features và A.release → bảng số/phân loại, ngày last_active_date và created_date sang số ngày từ 1970 theo dd/mm/yyyy | V1 26, A 20, c53_base.schema('balance') chọn 18 để đánh giá chặn nguồn. Không đổi policy chung | Ngày lỗi thành NaN, ±∞ thay NaN. Adapter kiểm trước và sau, từ chối giá trị không hữu hạn trong fixture |
| 7. Đánh giá | evaluation.make_model, choose_threshold, measure, paired_auc_interval, c52_fit.execute, c53_fit.fit53 và c53_eval.evaluate. X, y, split → pipeline, xác suất, ngưỡng, metric | Trong nghiên cứu fit riêng theo tác vụ, preprocessing trên train, chọn ngưỡng ở validation/inner cho nhị phân. A không có trong B4 | Thiếu lớp, sai schema, thứ tự lớp hoặc model không tin cậy. Đã có offline, lab bỏ qua, chỉ xem số lưu |
| 8. Báo cáo | report.compare/plot, c6_dashboard.build_dash và c6_check.check. Bảng → báo cáo, hình, JSON | Đọc tổng hợp V1/A. Lab chỉ lập bảng thay đổi của phiên | Lệch hash, schema, nguồn hoặc mẫu số thì khóa view. Dùng đầu ra, không chạy script |

## Quy tắc chính xác

Ba biến sau nhiễu là balance_income_ratio = balance/(monthly_ir+1), customer_value_score = 0,4 engagement_score + 0,4 credit_sco + 0,2 tenure_ye và risk_credit_ratio = risk_score/(credit_sco+1). A dùng bốn nguồn nhiễu, hai ngày và tenure_ye, nums_card, nums_service, active_member, last_transaction_month, customer_segment, engagement_score, loyalty_level, digital_behavior, risk_segment, cluster_group. Sáu trường UNKNOWN chưa rõ nguồn sinh. Không coi việc loại G2 là loại hết proxy.

A.release đòi cột và index duy nhất, index nguyên trong miền benchmark. Hai nhãn 0 tạm để tương thích hàm V1 bị bỏ ngay. Sau khi kiểm tuple ALLOW, chọn lại đúng vị trí, khôi phục dtype trường không nhiễu/không đổi ngày, xóa attrs và reset index. c52_base.release kiểm bằng nhau chính xác trên cột chung và chặn tokenizer khi chạy A. c3_run.token xây ánh xạ từ train rồi xử lý tên mới, khác ánh xạ một lần trên toàn frame. Không áp token demo để nhận dạng category của model đã fit.

~~~mermaid
flowchart LR
 I[CSV tổng hợp 26] --> V[Xác thực và policy]
 V --> F[V1 Full bỏ nhãn]
 F --> T[Token G1] --> H[Băm rồi bỏ ID nếu có]
 V --> A[A chỉ 17 nguồn] --> P[Không token hay băm]
 H --> N[Nhiễu và dẫn xuất] 
 P --> N
 N --> X[V1 26 hoặc A 20]
 P --> B[C5.3 bỏ balance trước tạo biến còn 18]
 B --> E[Đánh giá lịch sử]
 X --> E
 E --> R[Báo cáo C6]
 X --> L[Demo chỉ so sánh đã che]
~~~

**Nhánh 18 là phép dựng riêng.** c53_base.views xây bảng b từ 16 nguồn sau khi bỏ balance ngay từ đầu, chỉ thêm customer_value_score và risk_credit_ratio. Dùng ba luồng nhiễu còn lại đúng vị trí, rồi assert_frame_equal với a[small]. c53_fit.fit53 chọn views theo kích thước schema(t). Việc kiểm bằng nhau không có nghĩa là cấp balance cho bộ tạo đặc trưng của nhánh kiểm soát.

## Điều kiện cho D3

Chọn fixture cố định từ các vị trí đầu liên tiếp của benchmark tổng hợp đã xác minh, tối đa 10, lưu nội bộ và không tạo split. Giữ vị trí thật cho A và thứ tự prefix cho V1. Nếu thiếu fixture có nguồn kiểm chứng, khóa live, vẫn xem C6. Với mẫu độc lập chỉ được dùng adapter mới có version và nhãn minh họa. Không tự gán index giả rồi tuyên bố replay. V1 và A cùng seed, kiểm bằng nhau 20 cột sau căn hàng, không so token với model. Báo trạng thái từ điều kiện cột và hậu kiểm khi hàm hoàn tất, nếu exception chưa biết bước thì đánh dấu cả phép biến đổi lỗi. Không lấy thời gian từng bước bằng nội suy.
