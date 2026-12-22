# BankPrivacy Lab · Quyết định kiến trúc D1

**A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation**  
D1 được duyệt cho kiểm toán và thiết kế. Đề xuất Modular Monolith trên Windows 11, một bản phát hành, một origin, một tiến trình API và tối đa một worker CPU con khi chạy demo. Không có tác nhân tự trị. D2 chờ duyệt.

~~~mermaid
flowchart TB
 U[Trình duyệt] -->|loopback cùng origin| S[Static export Next.js + FastAPI]
 S --> G[Phiên và kiểm tra DTO]
 G --> Q[ResearchQuery / Audit]
 G --> D[ProtectionService]
 Q --> R[Registry chỉ đọc]
 R --> C[Manifest và 13 cặp C6]
 D --> W[Worker CPU tuần tự]
 W --> A[Adapter V1 và A]
 A --> P[Hai module lõi đã duyệt]
 D --> M[SQLite metadata]
 W --> F[Fixture tổng hợp cục bộ]
~~~

## Phân vùng đề xuất

| Vùng tương lai | Trách nhiệm | Giới hạn |
|---|---|---|
| research core tại gốc | protocol và pipeline_v2_candidate_a bất biến | Không thêm HTTP, không sửa mã. Đóng gói bản kiểm hash riêng cho worker |
| app/domain, application | kiểu nguồn, quyền so sánh, ResearchQuery, ProtectionService, JobService | Không phụ thuộc framework, nhận cổng Registry, JobStore, Runner |
| app/adapters | FileRegistry, SQLiteStore, V1Full, CandidateA | Không cho request quyết định tệp hay import. Chỉ worker chạm Pandas |
| app/api | router /api/v1, DTO, lỗi, kiểm phiên | Không gọi script hoặc fit |
| web | Next static export, TS client sinh từ hợp đồng, ECharts | Chỉ dùng API tương đối, không đọc thư mục runs |
| resources/research và resources/demo | bản sao tổng hợp kiểm hash, fixture riêng | Chỉ đọc. Không phục vụ bằng static mount |
| var/demo | SQLite, vùng tạm mỗi job nếu cần | Không đặt dưới runs. Xóa theo phiên |
| quality/unit, contract, integration, e2e | fixture tự tạo, golden projection và kiểm offline | Không ghi vào tests hoặc kết quả cũ |

~~~mermaid
flowchart TD
 Web --> API --> Application --> Domain
 Application --> Ports
 FileRegistry --> Ports
 SQLiteStore --> Ports
 WorkerAdapter --> Ports
 WorkerAdapter --> pipeline_v2_candidate_a --> protocol
 WorkerAdapter --> protocol
 main -. nghiên cứu .-> evaluation
 main -. nghiên cứu .-> protocol
 c53_eval --> c53_fit --> c53_base --> c52_fit --> c52_base --> c4_common --> c3_run
 c4_common --> pipeline_v2_candidate_a
~~~

Mũi tên dependency chỉ bên sử dụng đến bên được dùng. Composition root gắn adapter vào cổng. Không import chuỗi c53 vào app. Tách tiến trình cho hạn thời gian và RAM, không cần dịch vụ mạng, broker hay database server vì một người trình diễn và một người ghi.

## Vòng đời

Launcher chọn cổng loopback còn trống, tạo phiên, kiểm tài nguyên và manifest. API chỉ công bố snapshot sau khi kiểm xong. Nạp lỗi thì health degraded và hiển thị mã, không tự tải. Truy vấn đọc snapshot bất biến. POST nhận job ngắn, SQLite ghi trạng thái trong giao dịch, chạy ngoài giao dịch. Chỉ một job chạy, một chờ. Timeout 30 giây, hủy ở biên lời gọi hoặc kết thúc process riêng, loại bỏ kết quả muộn bằng cập nhật có điều kiện. Dọn vùng tạm, không tái chạy khi khởi động lại. Mất SQLite vẫn đọc Explorer nếu snapshot hợp lệ.

## Bốn chế độ

1. Research Explorer đọc snapshot C6, không nhập CSV hay model.
2. Protection Demo chọn fixture xác minh và V1/A/both. Kết quả live chỉ sau hậu kiểm, bảng minh họa tách nguồn.
3. Model Evaluation chỉ lịch sử. Đếm tệp thấy 120 joblib tại privacy_robustness_c5_2 và 150 tại privacy_residual_c5_3. c52_fit ghi fitted.joblib và threshold.json, c53_fit ghi fit.joblib và locked.json cho năm đích mới. Địa lý tham chiếu C5.2. Đây là model theo fold, không có model chung được chứng nhận. c53_fit.values còn buộc shape 8202 × k. Không nạp model trong D1.
4. Scientific Audit cho phép đi từ điểm sang phase, protocol, lineage, cảnh báo và giới hạn.

Điều kiện xem xét suy luận sau phê duyệt riêng gồm nguồn tin cậy và hash độc lập, phiên bản Python/sklearn, transformer tiền xử lý đã fit, đúng thứ tự/tên/kiểu cột, policy và token domain, unknown category, nhãn/lớp, ngưỡng đúng fold và fixture kiểm chứng độc lập. Thiếu bất kỳ điều kiện nào giữ historical_only. Không ghép encoder với probe tùy ý, không endpoint fit hay predict trong bản cơ bản.
