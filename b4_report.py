from b4_more import *
names='FINAL_RESEARCH_REPORT SCIENTIFIC_AUDIT_REPORT RESEARCH_QUESTIONS_AND_FINDINGS PAPER_VS_THESIS_COMPARISON THESIS_SCIENTIFIC_CONTRIBUTIONS LIMITATIONS_AND_THREATS_TO_VALIDITY PRIVACY_UTILITY_ANALYSIS_PLAN'.split()
titles=['Tổng hợp nghiên cứu','Kiểm toán khoa học','Sáu câu hỏi nghiên cứu','Đối chiếu bài báo và đồ án','Đóng góp khoa học tiềm năng','Giới hạn và nguy cơ sai lệch','Kế hoạch phân tích quyền riêng tư và hữu dụng']
files=['B4_'+n+'.md' for n in names]
def report(i,body):
 nav=' · '.join(f'[{t}]({files[j]})' for j,t in enumerate(titles) if j!=i)
 (L/files[i]).write_text(f'# B4 · {titles[i]}\n\n*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*\n\n'+body.strip()+'\n\n---\n\n'+nav+'\n',encoding='utf8')
def fmt(v):
 if pd.isna(v):return 'NA'
 if isinstance(v,float):return f'{v:.6f}'
 return dict(zip(methods[:2],short[:2])).get(str(v),str(v))
def table(a,headers=None):
 return '\n'.join([' | '.join(headers or a.columns),' | '.join(['---']*len(a))]+[' | '.join(map(fmt,row)) for row in a.itertuples(index=False,name=None)])
def cols(keys):return table(top[['target']+[v for k in keys.split() for v in (k,k+'_value')]])
ci=rd(S/'ci_summary.csv')
pc=rd(S/'per_class.csv')
report(0,f"""
## Kết luận dùng cho đồ án

Full vẫn để lại tín hiệu phân biệt nhóm số dư và nhóm tuổi ở mô hình bảng. Cùng lúc, cả 24 cặp Transformer của nghề nghiệp đều giảm Macro F1 trong khi trung bình của LR và HGB tăng nhẹ. Vì vậy, kết luận về tác dụng bảo vệ cần ghi rõ đích, cách biểu diễn và mô hình đối thủ. Không có căn cứ công bố một tỷ lệ bảo vệ chung.

## Thiết kế và phạm vi

Dữ liệu tổng hợp 80.000 × 26. Mỗi seed 42, 43, 44 chia 48.000 train, 16.000 validation, 16.000 test. Đối thủ có dữ liệu tham chiếu gán nhãn cùng phân phối, học riêng trên biểu diễn tương ứng, không có bảng đảo token. Phép đo xét khả năng dự đoán nhãn ẩn trên bản phát hành. Các ngưỡng nhị phân theo validation, đa lớp dùng quyết định theo xác suất lớn nhất. B4 chỉ đọc kết quả đã khóa.

Tám mô-đun lần lượt kiểm tra đầu vào và dấu vân tay, áp chính sách PII, token hóa nhất quán tên và địa chỉ, băm có tiền tố và loại khóa định danh, thêm nhiễu Gaussian nhân σ = 0,01 cho các trường số được chỉ định, tạo đặc trưng, đánh giá và báo cáo. Raw vẫn tuân thủ loại nhãn và trường cấm. [Danh sách đầu vào](../master/schemas.csv) mô tả trường trước mã hóa mô hình. Địa lý có 26 trường sau tạo đặc trưng, giới và tuổi 14, mã hôn nhân và nghề 13, nhóm số dư 12. Không dùng embedding địa lý thay cho các schema mới.

Sáu họ gồm Logistic Regression (LR), HistGradientBoosting (HGB) và bốn encoder đóng băng với probe tuyến tính trên token đầu hoặc trung bình token. Trong hình, Pho là PhoBERT, Vi là ViDeBERTa và mDeBERTa là mDeBERTa-v3. [Ma trận](../master/experiments_360.csv) gồm 6 × 10 × 2 × 3 = 360 điểm, [180 cặp](../master/paired_main_180.csv), [120 nhóm](../master/summary_120.csv) và [60 hiệu trung bình](../master/paired_summary_60.csv). Đối chứng 12 lượt tách riêng.

## Điểm cao nhất quan sát được

{cols('best_raw best_full')}

ROC-AUC cho địa lý, giới, tuổi và số dư. Macro F1 cho hai đích còn lại. Các cực trị là mô tả hậu nghiệm trên test. Điểm cao hơn phản ánh suy luận tốt hơn trong bài toán đó. Xem [thứ hạng](../master/model_rankings.csv) và [hình xếp hạng](../figures/png/rank.png).

## Mức giảm và độ ổn định

{cols('largest_reduction smallest_reduction')}

Δ = Full − Raw. Chỉ xét Δ trung bình âm khi tìm mức giảm nhỏ nhất. Có thể có phương pháp tăng hoặc giữ nguyên. HGB đứng đầu nhóm số dư nhưng Δ của HGB là +0,000079, còn ViDeBERTa First giảm 0,176237.

{cols('most_stable_full least_stable_full')}

Độ ổn định đo bằng SD mẫu trên ba seed, càng nhỏ càng ít biến động. ViDeBERTa Mean ổn định nhất về địa lý nhưng Full chỉ đạt 0,497193. SD thấp có thể đi cùng tín hiệu yếu.

## Đối chiếu từng phương pháp

Mỗi dòng dưới đây lấy trung bình ba seed. Cột CI âm đếm số khoảng có cận trên dưới 0. Mốc dưới mỗi bảng là AUC 0,5 hoặc Macro F1 của dự đoán ngẫu nhiên theo tỷ lệ train. Dữ liệu trước làm tròn và các trường hợp dưới mốc nằm trong [bảng chênh mốc](../master/baseline_gaps.csv).
"""+'\n\n'.join(f"""
### {t} · {metric(t)}

{table(rank.loc[rank.target==t,['method','raw_mean','full_mean','mean_delta','sd_delta','negative_ci','full_rank']],['Phương pháp','Raw','Full','Δ','SD Δ','CI âm','Hạng Full'])}

Mốc {su[su.target==t].reference.iloc[0]:.6f}. Dưới mốc ở Raw và Full lần lượt là {su[(su.target==t)&(su.condition=='Raw')].below_reference.sum()}/10 và {su[(su.target==t)&(su.condition=='Full')].below_reference.sum()}/10. [Điểm và SD](../figures/png/raw_full_{labels[i]}.png) · [CI từng seed](../figures/png/forest_{labels[i]}.png).
""" for i,t in enumerate(targets))+"""
## Khả năng sử dụng

Đủ bằng chứng cho chương phương pháp, thực nghiệm và giới hạn. [Chú thích 31 hình](../figures/captions.csv), [từ điển dữ liệu](../dashboard_data/data_dictionary.md) và [chỉ mục nguồn](../audit/evidence_index.csv) phục vụ rà soát độc lập. Chưa hoàn tất đồ án. Cần phê duyệt Phase C trước khi phân tích churn, sau đó kiểm toán kiến trúc, hoàn thiện phần mềm, kiểm thử, viết luận văn và chuẩn bị bảo vệ.
""")
report(2,f"""
## RQ1 · Full làm giảm suy luận ở đâu?

Ghép cùng đích, phương pháp và seed trên cùng dòng test. [Bảng gốc](../master/paired_main_180.csv) cho phép tách dấu hiệu ứng điểm và độ bất định. Mỗi hàng dưới đây có 30 cặp.

{table(pd.DataFrame([dict(target=t,delta_negative=(a.delta<0).sum(),delta_zero=(a.delta==0).sum(),delta_positive=(a.delta>0).sum(),CI_negative=(a.upper<0).sum(),CI_contains_zero=((a.lower<=0)&(a.upper>=0)).sum()) for t in targets for a in [q[q.target==t]]]))}

Bằng chứng nhất quán nhất nằm ở nghề và số dư của probe. Tuổi có 17 khoảng âm, địa lý chỉ 5. Giới và mã hôn nhân mỗi đích chỉ một khoảng âm. Riêng LR giới seed 44 giảm 0,000435 trong vùng AUC dưới 0,5. Không suy ra hiệu quả phổ quát hay tương đương từ số đếm này.

## RQ2 · Sau bảo vệ còn suy luận được gì?

Đọc điểm Full tuyệt đối theo [mốc từng đích](../master/baseline_gaps.csv), [chỉ số từng lớp](../statistics/per_class.csv) và [điểm từng seed](../master/experiments_360.csv). Độ chắc chắn ở đây là mức nhất quán mô tả, chưa có kiểm định vượt mốc.

- **Địa lý** phân biệt TP.HCM và phần còn lại. LR 0,579846 và HGB 0,586649 cho thấy tín hiệu yếu còn lại. Probe tốt nhất mDeBERTa-v3 First 0,548495, hai cấu hình ViDeBERTa dưới 0,5. Bảng IV bài báo ghi HGB Full 0,5863.
- **Giới** dự đoán nữ sau loại tên. Full từ 0,495746 đến 0,503178, tám trung bình dưới 0,5. ViDeBERTa Mean và PhoBERT First nhỉnh hơn 0,5 rất ít. Đây là kịch bản khác với tra cứu tên B1. Chưa thể khẳng định an toàn.
- **Tuổi ≥ 50** còn tín hiệu ở LR 0,692217 và HGB 0,697782. Probe mạnh nhất mDeBERTa-v3 Mean 0,660366. ViDeBERTa First chỉ 0,502577. Tương quan từ trường hợp lệ có thể hỗ trợ suy luận, thiếu mã sinh để xác định cơ chế.
- **Bốn mã hôn nhân** có mã 1 chiếm 10.734/16.000, tức 67,0875% trung bình. Trong 48 lượt Transformer cả hai điều kiện, tỷ trọng dự đoán mã 1 trung bình 99,824%, 28 lượt thiếu ít nhất một lớp dự đoán. Recall mã 0, 2, 3 xấp xỉ 0,146%, 0,034%, 0,018%. Full tốt nhất 0,203176 chỉ nhỉnh hơn majority 0,200755 và dưới ngẫu nhiên theo prior 0,248960. LR Full đạt OvR AUC macro 0,530655 nhưng Macro F1 0,200755. Xếp hạng xác suất và quyết định lớp cho thấy hai khía cạnh khác nhau. Không gán nghĩa nghiệp vụ cho mã.
- **Nghề** có 10 lớp. LR và HGB Full lần lượt 0,376764 và 0,381093 so với majority 0,018704 và ngẫu nhiên 0,099219. ViDeBERTa Mean 0,098597 dưới mốc ngẫu nhiên, First 0,099750 sát mốc. Bảng dưới cho thấy chênh lệch lớn giữa các lớp HGB, vì vậy Macro F1 không đại diện cho từng nghề.
- **Số dư** dùng ngưỡng trung vị train Raw theo seed. Full đạt 0,893318 với LR, 0,896071 với HGB. Sáu probe ngoài ViDeBERTa còn trong khoảng 0,864327–0,869927. Hai cấu hình ViDeBERTa đạt 0,546594–0,549883. Đây là khả năng xếp hạng hai nhóm, không đo khôi phục số dư chính xác hoặc tỷ lệ khách hàng bị lộ.

{table(pc[(pc.target==targets[4])&(pc.method==methods[1])&(pc.condition=='Full')][['code','label','f1','recall']])}

## RQ3 · Phương pháp nào dẫn đầu?

So sánh từng trung bình ba seed trong [bảng cực trị](../master/target_comparison.csv).

{cols('best_full largest_reduction')}

Cùng phương pháp dẫn đầu Raw và Full ở từng đích. HGB dẫn bốn đích. Hai hạng đầu của ViDeBERTa nằm ở nhiệm vụ tín hiệu yếu hoặc dưới mốc. Chưa chứng minh chênh hạng có ý nghĩa thống kê, không dùng hạng test làm lựa chọn độc lập.

## RQ4 · Hiệu ứng thay đổi thế nào theo mô hình?

Tách hai phương pháp bảng và tám probe ở từng đích. [Bảng đối chiếu cùng điều kiện](../statistics/method_contrasts.csv) ghi hiệu HGB trừ LR, PhoBERT trừ ViDeBERTa, XLM-R trừ mDeBERTa-v3, nhóm tiếng Việt trừ đa ngữ và Mean trừ First trên cả Raw lẫn Full. Mỗi nhóm ngôn ngữ lấy trung bình đều hai encoder tại cùng pooling. Hiệu dương nghĩa là bên đứng trước suy luận tốt hơn theo điểm quan sát. Trung bình mô tả trong từng nhóm cho trọng số bằng nhau cho từng phương pháp và seed. [Bảng phương pháp](../master/model_rankings.csv) giữ mọi cấu hình.

{table(q.groupby(['target','method_type']).delta.agg(['size','mean','min','max']).reset_index())}

Nghề có 24/24 Δ probe âm từ −0,092926 đến −0,010999, cả 24 CI âm. LR và HGB tăng trung bình 0,000464 và 0,000565. Số dư có 24/24 Δ probe âm nhưng chỉ 21 CI âm. Tuổi có 22/24 Δ probe âm, địa lý 19/24. Giới 12/24 và hôn nhân 13/24 cho thấy dấu thiếu nhất quán.

Trên Full, PhoBERT Mean cao hơn ViDeBERTa Mean ở tuổi (0,654809 so với 0,503990), thấp hơn ở giới (0,496171 so với 0,503178). XLM-R Mean thấp hơn mDeBERTa-v3 Mean ở nghề (0,259832 so với 0,274321), nhưng First lại cao hơn (0,249156 so với 0,241505). Mean cải thiện PhoBERT ở nghề nhưng giảm ở số dư. [So sánh pooling nhị phân](../figures/png/binary_pooling.png) và [đa lớp](../figures/png/multiclass_pooling.png) giữ từng đích. Hai encoder tiếng Việt và hai encoder đa ngữ khác nhau về tokenizer, tiền huấn luyện, khả năng biểu diễn số, cắt chuỗi và tối ưu probe. Không quy chênh lệch cho ngôn ngữ hoặc riêng pooling.

## RQ5 · Trường đại diện đóng vai trò gì?

Đối chiếu kiểm toán train/validation B1, B1.1, B3.1 trong [chỉ mục](../audit/evidence_index.csv) với [schema](../master/schemas.csv). Tên hoặc token tên có một nhãn giới duy nhất trong train. Khớp validation 16.000, 16.000, 15.990 trên 16.000 theo seed, đúng toàn bộ phần khớp. Token hóa nhất quán giữ quan hệ bằng nhau. Tra cứu token cần tham chiếu gán nhãn dùng cùng ánh xạ, không đòi đảo token. Không suy rộng cho token mới. B1 dừng trước pilot. Kiểm soát sau đó loại tên và token tên, giới và tuổi trước tạo đặc trưng. Trong train Raw seed 42, tỷ lệ tuổi ≥ 50 theo bốn mã hôn nhân trải từ khoảng 26,0% đến 70,9%. Tương quan này chưa chứng minh rò nhãn trực tiếp.

### Đối chứng monthly_ir

B3.1 lọc khóa có ít nhất 20 mẫu tham chiếu và độ thuần ≥ 95% trong kiểm tra nội bộ train. Với số dư, độ đúng 97,44–97,70% chỉ trên 3.365–3.440/16.000 dòng được phủ. B3.3 so sánh mô hình bảng cùng seed và điều kiện với 12 trường và 11 trường sau bỏ biến.

{table(rd(A/'ablation_summary.csv'))}

[12 hiệu có trừ bỏ](../ablation/monthly_ir_pairs_12.csv) đều dương, khoảng 0,023923–0,030510, cả 12 CI dương. AUC trung bình khi bỏ vẫn đạt 0,866831–0,867970. Trong [sáu cặp Full trừ Raw khi bỏ](../ablation/raw_full_ablation_6.csv), năm CI chứa 0, LR seed 43 có Δ −0,000114 và CI [−0,000204, −0,000022]. Trường này đóng góp dự đoán trong thiết kế đã xét. Chưa có từ điển nghiệp vụ và mã sinh đủ để diễn giải bản chất, chiều phụ thuộc hay nhân quả.

## RQ6 · Có thể tin và khái quát đến đâu?

Đối chiếu [giao thức](../statistics/bootstrap_protocols.csv), [giao test](../statistics/seed_overlap.csv) và [122 ô](../audit/paper_cells_122.csv). Ba lần chia có hơn 3.200 dòng chung từng đôi, hai mức bootstrap và chỉ 47 ô khớp khi tái dựng. Bằng chứng mạnh về tính nhất quán số học của tệp đã lưu, hạn chế về suy luận thống kê và giá trị ngoại suy. Không suy rộng tới ngân hàng thật, các đối thủ khác hay dữ liệu theo thời gian.
""")

comparisons=[]
for t,c in itertools.product(targets,conditions):
 scores=su[(su.target==t)&(su.condition==c)].set_index('method')['mean'].loc[methods].to_numpy()
 def add(title,left,right):
  a,b=scores[left].mean(),scores[right].mean()
  comparisons.append(dict(target=t,condition=c,metric=metric(t),comparison=title,left_mean=a,right_mean=b,difference=a-b,n_seeds=3))
 add('HGB - LR',[1],[0])
 for j,pool in enumerate(['First','Mean']):
  add('PhoBERT - ViDeBERTa / '+pool,[2+j],[4+j])
  add('XLM-R - mDeBERTa-v3 / '+pool,[6+j],[8+j])
  add('Vietnamese - multilingual / '+pool,[2+j,4+j],[6+j,8+j])
 for j,f in enumerate(families[2:]):add(f+' / Mean - First',[3+j*2],[2+j*2])
save(S/'method_contrasts.csv',comparisons)
