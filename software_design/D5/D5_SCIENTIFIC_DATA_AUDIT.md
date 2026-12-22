# Kiểm toán D5 · C6.1.0 — PASS_WITH_LIMITATIONS

## Nguồn và phương pháp

Trước khi chỉnh sửa, đối chiếu toàn bộ manifest D4. Kiểm SHA-256 của ZIP C6 với tệp kèm, 112 mục trong manifest và 6.631 mục lịch sử. Manifest C6 có SHA-256 b67aac110951efb5eca7ac11cfb762f4387860878c8f2f41f2b75669a5e0a0d3. Build xác minh 13 JSON và 13 schema. Đối chiếu độc lập bằng thư viện chuẩn đọc CSV đã kiểm hash, so khóa và trường của projection với nguồn, dung sai tuyệt đối 10⁻¹² cho số, tương đối 10⁻¹² khi kiểm trung bình sai số. Cận phải vô hạn ở dải cuối c53_distance biểu diễn bằng null trong JSON. Không coi null là 0.

## C1 đến C4

- c1_2_representation_mapping, c1_2_privacy_utility_6, c1_2_component_summary. Đã đối chiếu 9 điều kiện, 5 đầu vào, 6 dòng theo seed và 32 tương phản. Hash-only dùng Raw, No-token dùng Noise-only, No-hash dùng Full, No-noise dùng Token-only. Không tính alias như lượt fit mới. Token giữ bình đẳng khóa, Gaussian σ = 0,01. ID và digest không tới learner. Không tách được tác dụng SHA-256. Tương tác token × nhiễu của LR khoảng 0,0000001250 trên địa lý và 0,0000036257 trên churn, HGB bằng 0 ở độ chính xác báo cáo.
- c3_feature_groups, c3_summary, c4_privacy_utility_summary. 17 trường trong 6 nhóm, 42 dòng chẩn đoán, 8 dòng validation. Bỏ G2 làm Δ AUC địa lý LR −0,048825 và HGB −0,051091. Bỏ G4 làm Δ churn −0,005671 và −0,005954. C4 Candidate A có Δ địa lý −0,048571 và −0,050151, Δ churn −0,000101 và −0,000241. Không cộng gộp với C5.2.

## C5.2 · Internal Robustness Evaluation

Loại hợp 38.990 dòng test cũ, còn 41.010. Ba lần × năm fold, mỗi fold 24.606 train, 8.202 validation trong và 8.202 đánh giá ngoài. Đọc c52_fold_summary, ghép chính xác 60 cặp theo mô hình, tác vụ, lần và fold, kiểm lại V2 − V1 để có 30 điểm. Bốn CI từ c52_bootstrap_intervals.

| Đích | Mô hình | Δ | CI 95% |
|---|---|---:|---|
| Geographic | LR | −0,046247 | −0,051732 đến −0,040781 |
| Geographic | HGB | −0,049189 | −0,053962 đến −0,044509 |
| Churn | LR | +0,000235 | −0,000195 đến +0,000666 |
| Churn | HGB | +0,000492 | −0,000242 đến +0,001178 |

30/30 lượt giảm suy luận địa lý. Pareto theo điểm có 8/15 LR và 10/15 HGB cùng cải thiện hai chiều. Còn 12 lượt đánh đổi. CI churn chứa 0. Chưa có biên tương đương hoặc bằng chứng không thua kém.

Kiểm toàn bộ 20 dòng c52_cost_summary kể cả cận và ngưỡng hòa vốn. Tính lại từ 8 dòng churn c52_mean_metrics theo (FP + r × FN) × 1.000 / 8.202. A chọn ngưỡng riêng, B dùng chung ngưỡng V1. A hòa vốn ở 3,427 với LR và 3,719 với HGB. B có mốc 3,487 với HGB, LR không có nghiệm dương. HGB A tăng 3,072 khi r = 1 và giảm 18,394 khi r = 20 dù chỉ 7/15 fold giảm. Đây là đơn vị giả định.

## C5.3 · Cơ chế rủi ro

- c53_primary. Khớp 30 dòng gồm 6 đích × 5 phương pháp và CI. Địa lý dùng lại C5.2. AUC giới gần 0,5, tuổi còn tín hiệu. Macro F1 nghề vượt mốc rút theo biên, mã hôn nhân dưới mốc đó. Không tạo chỉ số tổng hợp.
- c53_direct_balance, c53_distance, c53_bootstrap_intervals. Khớp 15 fold, 90 dòng dải và 18 thống kê, kiểm lại trung bình và tỷ lệ. Giữ nhóm 99,7456%, lên 0,1170%, xuống 0,1374%. Có 313 lượt đổi trên 123.030 lượt lặp. Dải gần nhất đổi trung bình 24,23%. Các mốc khoảng cách là phân vị 1, 5, 10, 25 và 50 trên train. Không gộp lượt làm mẫu độc lập. Spearman chỉ lấy trung bình điểm. Bảo lưu cảnh báo 6 CI ECE và 1 CI Spearman.
- Khi chặn balance trước tạo biến và loại balance_income_ratio, còn 18 trường. ROC-AUC LR 0,930672 và HGB 0,934991 không đo accuracy hay khả năng khôi phục số dư liên tục.
- c53_proxy_summary. Khớp 48 dòng của 8 khóa × 6 đích, kiểm lại matched / 123.030 và correct / matched. Tra nhãn phổ biến trên train ở inner. monthly_ir không khớp trực tiếp. Theo thập phân vị thu nhập, độ đúng nhóm số dư khi khớp 78,3931%, customer_segment 76,4944%. Không có baseline riêng trên phần khớp. Không thấy proxy xác định trong 2.400 kiểm tra hữu hạn. Thiếu mã sinh gốc và unknown provenance ở sáu trường phân đoạn, hành vi.
- B1 đối chiếu MULTI_ATTRIBUTE_PROXY_AUDIT.md đã kiểm hash. C3 đối chiếu 9 dòng full_name trong c3_token_linkability_summary. Token tra đúng 100% phần khớp, riêng seed 44 thiếu 10 khóa trên 16.000 lượt. Gộp hiếm làm giảm độ đúng tra cứu xuống khoảng 51%. Candidate A không phát token tên, Not applicable.

Đây là kiểm tra nhất quán dữ liệu tổng hợp. Bootstrap dùng 2.000 lượt với trọng số chung theo dòng, cố định fit và ngưỡng. Các phân hoạch phụ thuộc. Chưa có xác nhận độc lập hoặc cơ sở suy ra nhân quả, an toàn hay hiệu quả tài chính.
