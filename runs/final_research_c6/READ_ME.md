# Hồ sơ đánh giá cuối C6.1.0

1. Mở [báo cáo tiếng Việt 12 phần](reports/C6_FINAL_RESEARCH_REPORT.md), sau đó xem [bản khóa](RESEARCH_FREEZE.md). Hình đặt đường dẫn tương đối, giữ cấu trúc thư mục sau giải nén.
2. Đối chiếu [122 ô](data/paper_122.csv), [sổ bằng chứng](reports/C6_RESEARCH_EVIDENCE_REGISTRY.md), [ma trận lập luận](data/claims.csv) và [cảnh báo CI phụ](data/interval_flags.csv). Không cộng số hàng của sổ bằng chứng. Mở [khả năng so sánh](data/comparability.csv) trước khi diễn giải chênh lệch.
3. Xem [danh mục JSON](data/dashboard_catalog.csv). Mỗi chủ đề trong dashboard có tệp .schema.json cùng tên. Không sử dụng chỉ số của nhóm khác metric, tập mẫu hoặc scope để tạo điểm chung.
4. [Đề xuất D](reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md) chưa triển khai. Không có thao tác tự chạy. Không có bản ghi khách hàng, dự đoán từng dòng, trọng số mô hình, môi trường ảo hoặc thông tin đăng nhập trong gói.
5. Kiểm ZIP bằng Get-FileHash với thuật toán SHA256, đối chiếu tệp .sha256 bên cạnh. manifest.json chứa hash mọi tệp trong gói trừ chính manifest. audit/historical_hashes.json là chỉ mục nội bộ chỉ lưu tại máy.

## Danh mục báo cáo

- [Đánh giá khả năng suy luận thuộc tính trên dữ liệu ngân hàng tổng hợp](reports/C6_FINAL_RESEARCH_REPORT.md)
- [Giới hạn và câu hỏi còn mở](reports/C6_LIMITATIONS_AND_FUTURE_WORK.md)
- [Bản thảo, bản tái dựng và phần mở rộng](reports/C6_PAPER_VS_THESIS_COMPARISON.md)
- [Từ chẩn đoán thành phần đến Candidate A](reports/C6_PIPELINE_V2_SYNTHESIS.md)
- [Đánh đổi giữa suy luận địa lý và churn hồi cứu](reports/C6_PRIVACY_UTILITY_FINAL_REPORT.md)
- [Phạm vi tái lập và cách kiểm tra hồ sơ](reports/C6_REPRODUCIBILITY_REPORT.md)
- [Sổ bằng chứng nghiên cứu](reports/C6_RESEARCH_EVIDENCE_REGISTRY.md)
- [Rủi ro còn lại và điều kiện so sánh](reports/C6_RESIDUAL_PRIVACY_FINAL_REPORT.md)
- [Kiểm toán lập luận khoa học](reports/C6_SCIENTIFIC_CLAIMS_AUDIT.md)
- [Đóng góp và mức độ phù hợp với đồ án](reports/C6_THESIS_CONTRIBUTIONS.md)
- [V1 · Suy luận theo thuộc tính và biểu diễn](reports/C6_V1_BENCHMARK_SYNTHESIS.md)
- [Phase D · Đề xuất phần mềm chạy cục bộ](reports/PHASE_D_SOFTWARE_ARCHITECTURE_PROPOSAL.md)
