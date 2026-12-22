# Từ chẩn đoán thành phần đến Candidate A

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*  
C6.1.0 · Tổng hợp nội bộ

## Tại sao giảm cột

C1 đặt địa lý và churn trên cùng schema. C2 tách năm biểu diễn và bốn alias. Với HGB, Δ AUC địa lý Full − Raw xấp xỉ −0,000122, bằng mức noise-only theo độ chính xác này. Hash-only không thay đổi đầu vào vì khóa đã bị loại. Không suy ra SHA-256 vô ích trong mọi ngữ cảnh. [Đối chứng thành phần](../data/c1_2_component_summary.csv).

C3 thử bỏ nhóm trên validation. G1 gồm tên và địa chỉ, G2 gồm tuổi, giới, mã hôn nhân, nghề. Với tham chiếu gắn nhãn, token tên cho đúng giới trên các khóa khớp, kể cả khi learner sau nhóm hiếm chỉ còn tín hiệu yếu. G1 xử lý khả năng liên kết. G2 cho thấy giảm tín hiệu địa lý. C3 còn ghi nhận AUC HGB tuổi giảm từ 0,695301 xuống 0,610791 khi bỏ G3 theo schema tuổi. Đây là khảo sát nhiều nhóm. [Tần suất token](../data/c3_token_linkability_summary.csv) và [kết quả C3](../data/c3_summary.csv).

## C4 · Chỉ validation

| model | config | privacy_mean | utility_mean | delta_privacy_mean | delta_utility_mean |
|---|---|---|---|---|---|
| LR | Full | 0.580484 | 0.855119 | 0.000000 | 0.000000 |
| LR | G1 | 0.581487 | 0.855308 | 0.001002 | 0.000189 |
| LR | G2 | 0.531659 | 0.854796 | -0.048825 | -0.000323 |
| LR | V2 | 0.531913 | 0.855018 | -0.048571 | -0.000101 |
| HGB | Full | 0.581173 | 0.853491 | 0.000000 | 0.000000 |
| HGB | G1 | 0.583236 | 0.854068 | 0.002063 | 0.000577 |
| HGB | G2 | 0.530082 | 0.853031 | -0.051091 | -0.000460 |
| HGB | V2 | 0.531022 | 0.853250 | -0.050151 | -0.000241 |

G1 và G2 là nhánh **bỏ** nhóm tương ứng. A bỏ đồng thời cả hai. Hiệu tương tác A − G1 − G2 + Full cho địa lý là −0,000748 LR và −0,001123 HGB. Chọn A và đo C4 dùng chung validation. Không diễn giải thành bằng chứng xác nhận độc lập. C3 thiếu xác suất từng dòng cho đối chứng, nên chưa thể đếm chuyển lớp chính xác ở C4.

## Chính sách theo trường

| field | Full | V2 | parents |
|---|---|---|---|
| full_name | token | absent | — |
| credit_sco | noise | noise | — |
| gender | retained | absent | — |
| age | retained | absent | — |
| occupation | retained | absent | — |
| balance | noise | noise | — |
| monthly_ir | noise | noise | — |
| address | token | absent | — |
| tenure_ye | retained | retained | — |
| married | retained | absent | — |
| nums_card | retained | retained | — |
| nums_service | retained | retained | — |
| active_member | retained | retained | — |
| last_active_date | epoch days | epoch days | — |
| last_transaction_month | retained | retained | — |
| created_date | epoch days | epoch days | — |
| customer_segment | retained | retained | — |
| engagement_score | retained | retained | — |
| loyalty_level | retained | retained | — |
| digital_behavior | retained | retained | — |
| risk_score | noise | noise | — |
| risk_segment | retained | retained | — |
| cluster_group | retained | retained | — |
| balance_income_ratio | derived | derived | balance / monthly_ir |
| customer_value_score | derived | derived | engagement_score / credit_sco / tenure_ye |
| risk_credit_ratio | derived | derived | risk_score / credit_sco |

V1 Full có 26 trường sau xử lý. Tên và địa chỉ mang token 128 bit nhất quán. ID băm SHA-256 kèm tiền tố cột, loại cả digest. A không tạo token, chỉ nhận 17 nguồn và ba dẫn xuất. Với balance, monthly_ir, credit_sco và risk_score, nhân x với 1 + ε, ε Gaussian σ=0,01 theo seed và vị trí trường trên 80.000 vị trí. Hai ngày đổi sang ngày từ mốc 1970. Tạo balance/(monthly_ir+1), 0,4 engagement_score + 0,4 credit_sco + 0,2 tenure_ye và risk_score/(credit_sco+1) sau biến đổi.

Nhánh số dư 18 trường chặn nguồn trước tạo biến, bỏ balance_income_ratio và giữ monthly_ir. [Lineage](../data/c53_lineage.csv) phân biệt công thức đã biết và nguồn chưa rõ. Nhánh này chỉ để đo rủi ro.
