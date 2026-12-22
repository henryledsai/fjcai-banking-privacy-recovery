from b4_more import *
base=O.as_posix()
note=f"""## B4 · Tổng hợp đã hoàn tất, dừng chờ đánh giá

[Đọc báo cáo B4]({base}/reports/B4_FINAL_RESEARCH_REPORT.md) và [kiểm toán]({base}/reports/B4_SCIENTIFIC_AUDIT_REPORT.md). Giữ nguyên Modular Pipeline tám mô-đun. Đóng phạm vi ở sáu thuộc tính, sáu họ mô hình, mười phương pháp, Raw và Full, seed 42–44. Đã đối chiếu 360 tổ hợp, 180 cặp và 12 đối chứng monthly_ir riêng. Không cộng lại 10 probe phục hồi. ROC-AUC và Macro F1 được báo cáo riêng. Tái dựng khớp 47/122 giá trị in trong bài báo.

[Dữ liệu tổng hợp]({base}/dashboard_data/data_dictionary.md) dành cho giai đoạn sau. [Phase C]({base}/reports/B4_PRIVACY_UTILITY_ANALYSIS_PLAN.md) mới có kế hoạch ghép LR/HGB địa lý và churn hồi cứu. Chưa triển khai. Chờ phê duyệt trước khi tiếp tục."""
for name in ['README.md','THESIS_ROADMAP.md','PROJECT_SCOPE.md']:
 p=P(name);s=p.read_text(encoding='utf-8-sig')
 if '## B4 · Tổng hợp' in s:continue
 assert sha(p)==rd(I/'source_integrity.csv').set_index('path').loc[name,'sha256']
 s=s.replace('Cả sáu ngưỡng raw khớp ở năm chữ số thập phân và toàn bộ TN/FP/FN/TP raw khớp Bảng VII.',f'B4 đối chiếu [Bảng VII]({base}/audit/paper_cells_122.csv) và xác nhận 5/6 cấu hình Raw khớp cả ngưỡng và TN/FP/FN/TP. LR seed 42 có ngưỡng 0,52775 thay vì 0,52772 và bốn số đếm lệch mỗi ô một đơn vị.').replace('Mục tiêu là đo khả năng suy luận địa lý và mức duy trì hữu dụng khi phân loại churn hồi cứu trên dữ liệu tổng hợp.','Đồ án đo suy luận sáu thuộc tính trên dữ liệu tổng hợp và dự kiến phân tích hữu dụng qua churn hồi cứu.').replace('Trạng thái sau B3.4.1','Trạng thái sau B4').replace('[Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md) chờ phê duyệt.','[Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md) đã thực hiện.').replace('Chưa tổng hợp B4.','Đã đưa vào B4.').replace('20/12/2026 ·','21/12/2026 ·').replace('**Dừng sau B3.4.1.** Đã đủ ma trận chính thức. Không cộng lại lượt gốc và lượt V2 vào 144 probe hợp nhất. Chưa triển khai B4.','**Dừng sau B4.** Chờ đánh giá trước Phase C.').replace('\n\n## Các giai đoạn còn lại',f'\n| B4 · Tổng hợp | Hoàn tất bảy báo cáo, 31 hình và dữ liệu dashboard | [Hồ sơ kiểm toán]({base}/audit/audit.json) |\n\n## Các giai đoạn còn lại')
 head,body=s.split('\n',1)
 p.write_text(head+'\n\n'+note+'\n'+body,encoding='utf8')

