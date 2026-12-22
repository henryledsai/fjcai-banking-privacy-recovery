from c52_metrics import *
def tab(a,cols='',n=6):
 if cols:a=a[cols.split()]
 def fmt(v):return f'{v:.{n}f}' if isinstance(v,float) else str(v)
 return '| '+' | '.join(a.columns)+' |\n|'+'---|'*len(a.columns)+'\n'+'\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in a.itertuples(index=False,name=None))
def report(k,title,s):
 f=rep/((('C5_2_'+k) if not k.startswith('C5_3') else k)+'.md')
 f.write_text('# '+title+'\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+s.strip()+'\n',encoding='utf8')
ci=table('bootstrap_intervals').iloc[:4]
avg=table('mean_metrics')
st=table('stability')
cost=table('cost_summary')
cv=table('convergence')
report('INTERNAL_ROBUSTNESS_REPORT','C5.2 · Độ bền nội bộ của Candidate A',f"""
**Kết luận chính.** Khi cùng bỏ tên, địa chỉ, tuổi, giới, mã hôn nhân và nghề, cả hai mô hình đều suy luận địa lý kém hơn ở toàn bộ 15 fold của mỗi mô hình. Churn hồi cứu có chênh lệch AUC trung bình dưới 0,0005 về trị tuyệt đối. Dù vậy, dùng ngưỡng riêng làm tăng báo động giả và giảm bỏ sót. Cần biết giá tương đối của hai loại lỗi mới đánh giá được lợi ích nghiệp vụ.

{tab(ci,'task model V1 V2 delta delta_lo delta_hi')}

Δ = V2 − V1. Hai cột cuối là CI 95% có điều kiện. AUC địa lý thấp hơn là thuận lợi cho mục tiêu hạn chế suy luận. Cả hai AUC địa lý của A vẫn vượt 0,5. Cả hai khoảng Δ churn đều chứa 0. Chưa chứng minh tương đương hoặc không thua kém.

![Khoảng tin cậy](../figures/08.png)

## Thiết kế và thực hiện

Từ 80.000 dòng tổng hợp loại hợp 38.990 dòng từng thuộc test ba seed. Trong 41.010 dòng còn lại, bốn tầng (khác,0), (khác,1), (TP.HCM,0), (TP.HCM,1) lần lượt có 16.551, 3.849, 17.096 và 3.514 dòng. Tỷ lệ churn 17,95%. Mỗi lần lặp có năm fold ngoài bằng nhau. Mỗi fold có 24.606 train, 8.202 validation trong và 8.202 ngoài. Dùng chung chỉ mục, khóa ngưỡng trong trước khi tính điểm ngoài. Không lấy nhãn test lịch sử cho nghiên cứu mới.

V1 giữ token 128 bit, A chỉ phát hành 17 nguồn và ba dẫn xuất. Hai nhánh có cùng giá trị trên 20 cột chung. So sánh này đo tác động chung của sáu trường trong quy trình fit lại. Không xác định đóng góp riêng từng trường.

120 pipeline CPU riêng biệt, 60 cặp, 984.240 xác suất float64 mỗi phần. Tổng thời gian bên trong lời gọi fit {cv.fit_seconds.sum():.2f} giây. Từ bắt đầu fit đầu đến ghi xong fold cuối khoảng 106 giây, chưa gồm kiểm toán và bootstrap. RAM đỉnh tiến trình ghi nhận {cv.peak_process_MiB.max()} MiB. Từng cấu hình có thời gian CPU, thời gian thực và bộ nhớ tiến trình tích lũy trong [bảng tài nguyên](../data/computational_cost.csv).

## Giới hạn quyết định

Đây là Internal Robustness Evaluation. Tất cả dòng đã có vai trò phát triển lịch sử và ứng viên được chọn sau C3–C4. Chưa có Independent Confirmation. Giữ A ở mức ứng viên nghiên cứu. Đọc [đánh đổi](C5_2_PRIVACY_UTILITY_REPORT.md), [thay đổi lớp](C5_2_THRESHOLD_AND_DECISION_REPORT.md), [chi phí](C5_2_OPERATIONAL_COST_REPORT.md), [kiểm toán](C5_2_STATISTICAL_AUDIT.md) và [giới hạn](C5_2_LIMITATIONS.md). [C5.3](C5_3_RESIDUAL_PRIVACY_EXECUTION_PROPOSAL.md) mới là đề xuất.
""")
report('PRIVACY_UTILITY_REPORT','C5.2 · Suy luận địa lý và hữu dụng hồi cứu',f"""
## Tính ổn định của Δ ROC-AUC

{tab(st[st.metric=='delta'].drop(columns='metric'))}

SD mẫu mô tả dao động giữa 15 fold hoặc ba lần lặp. Số âm và dương đếm hướng của Δ. Mỗi lần lấy trung bình năm AUC từng phía rồi tính hiệu. Không tính AUC trên chuỗi điểm nối từ các mô hình khác nhau.

{tab(table('repetition_summary'),n=8)}

Trung bình ba lần đều nằm ở góc Pareto thuận lợi theo ước lượng điểm của từng mô hình. Trong từng fold, A đồng thời giảm AUC địa lý và tăng AUC churn ở 8/15 fold LR và 10/15 fold HGB. 7 và 5 fold còn lại đánh đổi bằng giảm AUC churn. Không có fold V1 trội cả hai. Lần thứ ba Δ churn HGB chỉ khoảng 8,31 × 10⁻⁸. Không lấy dấu dương rất nhỏ làm bằng chứng cải thiện.

![Các cặp cùng fold](../figures/05.png)

## Chất lượng xác suất

{tab(avg[avg.policy=='A'],'task model pipeline roc_auc ap pr_auc brier constant_brier log_loss bias ece')}

AP dùng các bước recall, PR-AUC dùng hình thang. Đối chứng hằng dự báo tỷ lệ dương của train. Churn có Brier và ECE trung bình giảm nhẹ ở cả hai mô hình. Địa lý HGB của A có Brier 0,250505, cao hơn đối chứng hằng 0,249993, ECE cũng tăng. Một điểm xếp hạng còn tín hiệu vẫn có thể cho xác suất kém hiệu chuẩn. ECE lấy trung bình chỉ số từng fold, hình 13 gộp lượt dự đoán theo khoảng chỉ để minh họa. Xem [tần suất từng khoảng](../data/calibration.csv) và [toàn bộ fold](../data/fold_summary.csv).

![Hiệu chuẩn](../figures/13.png)
""")
report('THRESHOLD_AND_DECISION_REPORT','C5.2 · Từ xác suất đến quyết định',f"""
A áp ngưỡng riêng tối ưu BA trên validation trong. B giữ ngưỡng V1 ở cả hai phía. threshold_only chuyển từ ngưỡng V1 sang ngưỡng V2 trên chính điểm V2. B đo phần do đổi điểm. B cộng threshold_only cho đúng ΔFP và ΔFN của A. Số lần đổi lớp không cộng được vì một dòng có thể đổi rồi quay lại.

{tab(avg,'task model policy pipeline threshold predicted_positive_rate precision recall f1 balanced_accuracy',4)}

Các ngưỡng là trung bình mô tả. Mỗi lượt dự đoán dùng đúng ngưỡng đã khóa của fold. Bảng dưới cộng năm fold rồi lấy trung bình ba lần trên 41.010 dòng. up là 0→1 và down là 1→0.

{tab(table('transitions_mean'),'model task policy changed up down correct_to_wrong wrong_to_correct delta_fp delta_fn',2)}

Với churn LR, giữ ngưỡng V1 làm giảm trung bình 15,33 FP và 13,67 FN. Đổi sang ngưỡng riêng của A làm tăng thêm 186,67 FP và giảm thêm 36,33 FN. Kết quả cuối là tăng 171,33 FP và giảm 50 FN. Với HGB, ngay ở ngưỡng cố định FP đã tăng 88,33 và FN giảm 25,33. Vì vậy tác động đổi điểm khác nhau theo mô hình. Ở địa lý, ngưỡng riêng làm số FN giảm mạnh nhưng FP tăng, dù khả năng xếp hạng suy yếu.

![Thay đổi quyết định churn](../figures/11.png)

[Đếm nguyên từng fold](../data/decision_transitions.csv) dùng y0 hoặc y1 cho nhãn thật và hai chữ số sau cho quyết định trước và sau. [Tách hiệu](../data/threshold_analysis.csv) chứa cả hai phần và ngưỡng thực dùng. [Tỷ lệ](../data/transitions_per_1000.csv) tính mỗi 1.000 dòng.
""")
report('OPERATIONAL_COST_REPORT','C5.2 · Độ nhạy chi phí churn',f"""
Chi phí giả định FP + r × FN, r là chi phí một FN theo đơn vị FP. V1, V2, delta là tổng trung bình mỗi lần lặp 41.010 dòng. Các cột 1000 và CI lo–hi của hiệu dùng đơn vị trên 1.000 dòng. reduced là số fold giảm chi phí trong 15 fold và fraction là tỷ lệ tương ứng.

{tab(cost.drop(columns='break_even'),n=3)}

## Điểm hòa vốn

Giải ΔFP + r ΔFN = 0 trên số đếm trung bình. Với A, V2 ít tốn hơn khi r lớn hơn 3,4267 cho LR hoặc 3,7194 cho HGB. Với B, HGB hòa ở 3,4868. LR giảm cả hai loại lỗi theo trung bình nên không có nghiệm dương. Cả năm CI chi phí LR ở B vẫn chứa 0. [Bảng từng fold](../data/operational_cost.csv) ghi none khi không có nghiệm dương và all khi mọi tỷ lệ đều hòa.

Ở r=1, LR chuyển từ tăng 2,96 trên 1.000 ở A sang giảm 0,71 ở B. HGB tăng ở cả hai chính sách. Ở r=5, cả bốn hiệu đều âm nhưng cả bốn CI chứa 0. Ở r=20, HGB với A giảm trung bình 18,39 mỗi 1.000 dù chỉ giảm ở 7/15 fold. Độ lớn và tần suất lợi ích trả lời hai câu hỏi khác nhau.

![Độ nhạy chi phí](../figures/12.png)

Các tỷ lệ dùng để phân tích kịch bản, không tối ưu lại ngưỡng. Chưa có chi phí ngân hàng xác nhận, tiền tệ, hiệu quả can thiệp hay giới hạn công suất liên hệ.
""")
