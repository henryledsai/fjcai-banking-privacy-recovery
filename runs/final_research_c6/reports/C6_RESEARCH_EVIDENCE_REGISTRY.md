# Sổ bằng chứng nghiên cứu

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

[Chỉ mục từng kết quả](../data/evidence_registry.csv) dùng khóa riêng cho mỗi dòng công bố. file và line trỏ đến CSV trong dự án, tính tiêu đề là dòng 1. origin và origin_line dẫn tiếp về nguồn B4. result_key liên kết alias, 12 điểm địa lý tái dựng trong B4, 36 dòng C4 từ C3 và 30 điểm C5.3 từ C5.2. Đây là chỉ mục chéo, không cộng số dòng thành số thực nghiệm.

| phase | successful_new_fits | configs | reuse | scope | protocol |
|---|---|---|---|---|---|
| Reconstruction | 60 | 108 | 48 alias | test | Reconstruction V2 |
| B1 | 0 | 0 | pilot cục bộ dừng, 24 tham chiếu không nhập | audit | B1 |
| B1.1 | 24 | 24 | pilot không lưu pipeline | validation | B1.1 |
| B2 | 24 | 24 | fit lại, không nhập điểm pilot | test | B2 |
| B3 | 96 | 96 | probe đóng băng, hai pooling | test | B3 |
| B3.1 | 0 | 0 | kiểm khả thi | audit | B3.1 |
| B3.2 | 48 | 48 | 36 chính và 12 ablation pilot | validation | B3.2 |
| B3.3 | 0 | 48 | dùng 48 pipeline B3.2, 12 ablation riêng | test | B3.3 |
| B3.4 | 134 | 134 | 10 lượt lỗi riêng ngoài 134 | test | B3.4 |
| B3.4.1 | 10 | 10 | thay 10 lỗi, 9 cặp liên quan | test | Recovery V2 |
| Geographic Frozen | 48 | 48 | 4 encoder × 2 pooling × 2 điều kiện × 3 seed | test | Frozen original / V2 |
| B4 | 0 | 360 | tổng hợp, 180 cặp, 12 ablation ngoài | test | B4 |
| C1–C2 | 0 | 108 | đọc lại reconstruction, 6 điểm ghép | test đã lưu | C1–C2 |
| C3 | 120 | 126 | 6 dùng lại B3.3 | validation | C3 |
| C4 | 12 | 48 | 36 từ C3 | validation | C4 |
| C5.1 | 0 | 0 | kiểm toán thiết kế | audit | C5.1 |
| C5.2 | 120 | 120 | 60 cặp, hai chính sách | outer | C5.2 |
| C5.3 | 150 | 180 | 30 địa lý từ C5.2, phơi lộ riêng không fit | outer | C5.3 |
| C6 | 0 | 0 | tổng hợp đóng băng | audit | C6.1.0 |

Một lần chạy chương trình có thể tạo nhiều fit. Mỗi fit học tham số trên một tập train cho một nhãn. Một probe là bộ phân loại trên biểu diễn cố định. Hai pooling chia sẻ forward không biến thành hai lượt huấn luyện encoder. Một cấu hình đánh giá có thể dùng lại mô hình, điểm hoặc xác suất. Số fit thành công theo pha không bao gồm lượt lỗi. Với giai đoạn cũ thiếu tệp mô hình, tính theo khóa và nhật ký, không xác nhận tính duy nhất ở cấp byte.

- Reconstruction có năm biểu diễn × hai nhãn × hai learner × ba seed, sinh 60 fit và 108 hàng. [Bốn alias](../data/c1_2_representation_mapping.csv) lặp lại 48 hàng. [122 ô](../data/paper_122.csv) là giá trị tham chiếu.
- B1 dừng vì tên suy ra giới. B1.1 dùng validation sau chặn tên. B2 phải fit lại do không lưu pipeline pilot. B3 có 96 probe. Dòng “Không gộp vào B4” trong kế hoạch B3 cũ phản ánh phạm vi lúc đó. B4 cuối và yêu cầu C6 công nhận ma trận hợp nhất, giữ nguyên nhãn hậu nghiệm của nhánh B3.
- B3.2 cung cấp mô hình cho B3.3. C3 dùng lại sáu điểm validation HGB số dư Full và G3 từ nhánh chính và ablation Full của B3.3. C3 fit mới ba đường cơ sở tuổi do chưa xác minh thứ tự token B2. Không cộng lại kết quả đã dùng.
- B4 có 72 điểm bảng, 288 điểm probe. 134 probe B3.4 thành công ban đầu, 10 lỗi giới hạn vòng được thay bởi 10 kết quả phục hồi theo giao thức riêng. Chín cặp chứa phục hồi. Bảng [180 cặp](../data/paired_main_180.csv) giữ cả nguồn CI và phiên bản hai vế. [12 ablation](../data/ablation_12.csv) tách riêng.
- PhoBERT fine-tuning seed 42, smoke test, pilot và chẩn đoán ViDeBERTa có mục đích kỹ thuật riêng, không thêm vào 360. Các lượt thất bại không bị quy thành điểm 0. Xem [danh mục tài liệu](../audit/documents.csv).
- C5.2 và C5.3 có lần lượt 120 và 150 hash pipeline riêng biệt theo nhật ký. Hai chính sách ngưỡng dùng chung xác suất. Phơi lộ trực tiếp không fit. C6 chỉ đọc và tổng hợp.
