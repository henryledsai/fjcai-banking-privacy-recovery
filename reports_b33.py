from results_b33 import *
def fmt(x):
    if pd.isna(x):return '—'
    if isinstance(x,float):return f'{x:.6f}'.replace('.',',')
    return str(x)
def md(header,rows):
    data=[header.split('|')]+[['---']*len(header.split('|'))]+list(rows)
    return '\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in data)
def sd(x):return fmt(x.mean())+' ± '+fmt(x.std())
def tab(df,cols):
    return md(cols.replace(' ','|'),df[cols.split()].itertuples(index=False,name=None))
def pic(key):return f'![{key}]({O.as_posix()}/figures/{key}.png)'
def report(path,s):
    f=Path(path)
    if f.exists():assert f.read_text(encoding='utf8')==s
    else:f.write_text(s,encoding='utf8')
def make():
    cfg=verify()
    root=O.as_posix()
    pc=table('per_class_metrics.csv');v=table('validation_test.csv')
    main=table('metrics_36.csv');aux=table('ablation_12.csv')
    pairs=table('paired_main_18.csv');ab=table('paired_monthly_ir_12.csv');af=table('paired_ablation_raw_full_6.csv')
    base=table('baselines.csv')
    def vals(branch):
        return md('Đích|Mô hình|Điều kiện|Validation|Test ± SD|Test − validation',([t,m,c,g.validation.mean(),sd(g.test),g.delta.mean()] for (t,m,c),g in v[v.branch==branch].groupby(['target','model','condition'])))
    def comparison(df):
        return md('Đích|Mô hình|Raw ± SD|Full ± SD|Full − Raw ± SD',([t,m,sd(g[g.condition=='raw'].test),sd(g[g.condition=='full'].test),sd(df[(df.target==t)&(df.model==m)].delta)] for (t,m),g in v[v.branch==('primary' if df is pairs else 'ablation')].groupby(['target','model'])))
    def means(df,cols):
        return tab(df.groupby(['model','condition'])[cols.split()].mean().reset_index(),'model condition '+cols)
    def detail(t):
        sub=pc[pc.target==t]
        return md('Mã|Nhãn|Support TB|Dự đoán TB|Recall|F1|OvR AUC',([code,g.label.iloc[0],round(g.support.mean(),1),round(g.predicted.mean(),1),g.recall.mean(),g.f1.mean(),g.auc_ovr.mean()] for code,g in sub.groupby('code')))
    mc='accuracy balanced_accuracy weighted_f1 macro_precision macro_recall auc_ovr_macro log_loss'
    bi='accuracy balanced_accuracy precision recall f1 ap pr_auc brier log_loss predicted_positive_rate'
    report('EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md',f"""# B3.3 · Đánh giá test chính thức ba thuộc tính mở rộng

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**Hoàn tất 36/36 lượt chính và 12/12 lượt [đối chứng](MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md).** Quy mô chính đạt 180 + 36 = 216/360 tổ hợp (60%), 108 cặp Raw–Full. Tách riêng 12 lượt bỏ monthly_ir và 48 pilot validation. B3.4 và B4 chưa triển khai.

## Thiết kế và kết quả chính

[Giao thức](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md) và [khóa]({root}/locked_protocol.json) SHA-256 `{sha(LOCK)}` lúc 06:09:54 UTC ngày 20/12/2026, trước [mở đánh giá]({root}/started.json) lúc 06:09:56 UTC. Kiến trúc tám mô-đun. Cùng CSV tổng hợp 80.000 × 26 và phân hoạch 48.000/16.000/16.000 từng seed. Tái dùng đúng 48 pipeline B3.2, không fit lại. Bên nhận quan sát hai ứng viên khác theo [schema](runs/extended_attribute_b3_2/feature_sets.csv). Kết quả chỉ áp dụng cho giả định công bố này.

Trung bình ± SD mẫu qua seed 42–44. Macro F1 cho married và occupation, ROC-AUC cho balance. Không so thứ hạng giữa các tác vụ. Tính hiệu trước khi làm tròn.

{comparison(pairs)}

{pic('raw_full')}

### Đối chiếu pilot theo chỉ số chính

{vals('primary')}

Hai tác vụ đa lớp có chênh lệch trung bình tuyệt đối dưới 0,002. AUC nhóm số dư trên test thấp hơn validation khoảng 0,0038–0,0043. Đây là hai phần dữ liệu khác nhau, không dùng mức chênh để chỉnh mô hình. [Đối chiếu từng lượt]({root}/validation_test.csv).

### Đối chứng theo train

{md('Đích|Quy tắc|Chỉ số chính|Accuracy|BA',([t,r,g[cfg['primary'][t]].mean(),g.accuracy.mean(),g.balanced_accuracy.mean()] for (t,r),g in base.groupby(['target','baseline'])))}

Đa số và prior có cùng argmax đa lớp. Với số dư, train hòa 24.000 mỗi lớp, đa số chọn 0, prior chọn 1 khi xác suất bằng 0,5. Rút ngẫu nhiên là một lượt cố định theo prior. [144 so sánh từng mô hình]({root}/baseline_comparison.csv) gồm cả đối chứng bỏ trường.

{pic('baseline')}

## Mã hôn nhân · 4 lớp, 13 trường

{means(main.query('target=="married"'),mc)}

Mã 1 chiếm trung bình 10.734/16.000 dòng test (67,0875%). LR chọn mã 1 trên tất cả các dòng, bằng đa số về Macro F1 và BA. HGB gần như luôn chọn mã 1. Cả hai thấp hơn Macro F1 ngẫu nhiên theo prior. LR bỏ qua 0, 2, 3 ở cả sáu lượt. HGB không chọn 3 và chỉ chọn 2 một lần ở Raw seed 42, dự đoán sai. Trong pilot HGB chưa từng chọn 2. Recall mã 2 và 3 bằng 0, recall mã 0 của HGB khoảng 0,14–0,17%. [Các lớp không được dự đoán]({root}/unpredicted.csv).

{tab(pc[pc.target=='married'].groupby(['model','condition','code'])[['recall','auc_ovr']].mean().reset_index(),'model condition code recall auc_ovr')}

OvR đo thứ hạng xác suất từng mã so với phần còn lại. Mã 0 có AUC xấp xỉ 0,55 với LR ngay khi argmax không chọn mã này. Tín hiệu phân biệt yếu vẫn có thể tồn tại. Macro F1 thấp chưa chứng minh mã được bảo vệ. Không diễn giải ý nghĩa nghiệp vụ của các mã.

{pic('married_cm')}

## Nghề nghiệp · 10 lớp, 13 trường

{means(main.query('target=="occupation"'),mc)}

Macro F1 của cả hai mô hình vượt đối chứng ngẫu nhiên 0,099219. OvR macro khoảng 0,867–0,871 trong khi accuracy chỉ khoảng 39–40%. Một xác suất có thể xếp cao hơn ở dòng thuộc nghề tương ứng mà vẫn thua một trong chín nghề khác khi lấy argmax. Mọi lớp đều được dự đoán. Bảng dưới lấy trung bình mô tả trên 12 lượt, gồm hai mô hình, hai điều kiện, ba seed.

{detail('occupation')}

Tín hiệu chênh lệch lớn theo lớp, với F1 trung bình của Hưu trí khoảng 0,142 và Chủ Doanh nghiệp nhỏ khoảng 0,637. Không chia nhỏ các nhóm nghề ghép sẵn.

{pic('occupation_cm')}

{pic('f1')}

{pic('predicted_share')}

## Nhóm số dư · 2 lớp, 12 trường

{means(main.query('target=="balance"'),bi)}

Lớp 1 từ trung vị Raw train từng seed trở lên. Giữ nguyên ngưỡng validation riêng. AUC Full khoảng 0,893–0,896 vượt prior 0,5 và Brier khoảng 0,131–0,132 thấp hơn prior 0,25. Người nhận có thể xếp hạng nhóm số dư từ các trường còn lại. Accuracy tại ngưỡng khóa khoảng 81%. AUC không đo tỷ lệ khôi phục thông tin khách hàng. Số dư và tỷ số đã bị loại nên phép so sánh không đánh giá trực tiếp nhiễu Gaussian trên số dư. Không gán đơn vị tiền tệ hay suy ra số dư chính xác.

{pic('balance_roc')}

{pic('balance_pr')}

{pic('balance_distribution')}

## Bất định ghép cặp

{tab(pairs,'target model seed delta lower upper ovr_delta ovr_lower ovr_upper')}

Hiệu Full − Raw. Cột ovr là AUC OvR macro phụ. Có 17/18 khoảng chính chứa 0. HGB married seed 42 có khoảng âm nhỏ. Ba khoảng [0, 0] của LR married xuất phát từ cùng quyết định mã 1 trên mọi dòng. Hai khoảng OvR nghề âm ở HGB seed 42 và LR seed 44. Không dùng các trường hợp riêng lẻ này để xác nhận hiệu ứng chung.

Mỗi cặp dùng 2.000 mẫu bootstrap ghép theo dòng, phân tầng lớp thật, cùng chỉ số cho hai vế, giữ mô hình và ngưỡng. CI percentile 95% tuyến tính, riêng từng cặp, không hiệu chỉnh đa so sánh, không kiểm định. Không lấy trung bình cận. Các cặp seed 42–43, 42–44, 43–44 có 3.205, 3.202, 3.218 dòng test chung. Ba seed không độc lập. Khoảng có điều kiện trên mô hình đã fit và cơ cấu lớp. Khoảng chứa 0 không chứng minh tương đương. Hiệu nhỏ không chứng minh bảo vệ mạnh. Thiếu mã sinh dữ liệu và việc tái sử dụng benchmark hạn chế suy rộng.

{pic('delta')}

{pic('paired_ci')}

{pic('stability')}

## Kiểm toán và tái lập

[Kiểm tra nguồn]({root}/reuse.json) khớp 48 hash mô hình, xác suất validation sai lệch tối đa 0, 24 ngưỡng trùng. So phiên bản Python, NumPy, pandas, sklearn đã ghi tại B3.2. SciPy và joblib chỉ có bản ghi phiên bản hiện tại. Kiểm tra thay nguồn nhãn cho 24 thiết kế đầu vào và các trường chung của đối chứng. Không phát hiện đường tiết lộ trực tiếp trong mã đã kiểm tra.

[Kiểm toán độc lập]({root}/audit.json) xác minh 768.000 dòng, 3.456.000 xác suất lớp hữu hạn trong miền, sai số tổng hàng tối đa 6,67 × 10⁻¹⁶ hoặc nhỏ hơn. So lại ID, nhãn, thứ tự lớp, ngưỡng, ma trận, chỉ số bằng công thức độc lập và cả chuỗi bootstrap của 36 cặp chính theo ba nhóm cùng 12 hiệu OvR phụ. Sai số tối đa chuỗi bằng 0. Giữ hash 180 kết quả và 90 CI cũ. Chín kiểm thử tự động đạt, gồm đối chiếu hàm B3.2 trên dữ liệu giả lập có hòa.

Chấm test mất 50,38 giây. Bootstrap mất 41,76 giây và kiểm toán độc lập 22,81 giây. Từ mở đánh giá đến biên bản kiểm toán khoảng 130 giây, chưa gồm kiểm tra nguồn trước khi mở test, lập trình và báo cáo. Nhanh hơn dự toán do sắp thứ tự điểm một lần, dùng số lần xuất hiện mỗi dòng làm trọng số và chia sẻ mẫu theo đích, seed. Kiểm toán tính lại bằng tìm kiếm hai biên trên dãy điểm âm và cộng trọng số, tính nửa điểm khi hòa.

[36 lượt]({root}/metrics_36.csv) · [Tổng hợp]({root}/summary.csv) · [Từng lớp]({root}/per_class_metrics.csv) · [Ma trận]({root}/confusion_matrices/) · [Xác suất]({root}/test_probabilities/) · [18 cặp]({root}/paired_main_18.csv) · [Chuỗi bootstrap]({root}/bootstrap/) · [Hồ sơ]({root}/manifest.json) · [Kế hoạch B3.4](EXTENDED_ATTRIBUTE_B3_4_TRANSFORMER_PLAN.md).

Từ thư mục chứa official_b33.py, dùng PowerShell để xem tiến độ hoặc tiếp tục khi gián đoạn. Nếu hoàn tất, runner chỉ xác minh. Không chạy lại kiểm thử khóa khi runner đang hoạt động.

```powershell
Get-Content runs/extended_attribute_b3_3_official/progress.json
Get-Content runs/extended_attribute_b3_3_official/events.log -Tail 5
.\\.venv\\Scripts\\python.exe -B resume_b33.py
```
""")
    report('MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md',f"""# B3.3 · Đối chứng chính thức monthly_ir

12 pipeline bỏ trường được chấm riêng và ghép với 12 lượt nhóm số dư trong [báo cáo chính](EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md). Giữ cùng mô hình, seed, điều kiện, thứ tự 16.000 dòng test và nhãn theo trung vị Raw train. Cả hai bỏ balance và balance_income_ratio. Bỏ thêm monthly_ir làm số trường giảm từ 12 còn 11. Các trường chung và vị trí nhiễu trùng nhau. Mỗi pipeline giữ ngưỡng validation của mình.

## Giá trị dự đoán khi giữ trường

Hiệu có − bỏ. Điểm AUC và hiệu ghi trung bình ± SD mẫu qua ba seed.

{md('Mô hình|Điều kiện|Có|Bỏ|ΔAUC',([m,c,sd(main.query('target=="balance" and model==@m and condition==@c').roc_auc),sd(aux.query('model==@m and condition==@c').roc_auc),sd(g.delta)] for (m,c),g in ab.groupby(['model','condition'])))}

{tab(ab,'model condition seed delta lower upper delta_brier delta_log_loss delta_balanced_accuracy delta_f1')}

{md('Mô hình|Điều kiện|ΔBrier|ΔLog loss|ΔBA|ΔF1',([m,c,*[sd(g['delta_'+x]) for x in ['brier','log_loss','balanced_accuracy','f1']]] for (m,c),g in ab.groupby(['model','condition'])))}

Cả 12 hiệu AUC dương, khoảng 0,023923–0,030510. Cả 12 CI riêng nằm trên 0. Giữ trường đi cùng Brier và log loss trung bình thấp hơn, BA và F1 cao hơn. Đây là giá trị dự đoán tăng thêm trong thiết kế này. Hai nhánh có mô hình đã fit riêng và BA, F1 còn phụ thuộc ngưỡng riêng. Không suy diễn quan hệ nhân quả hay công thức sinh dữ liệu.

## Rủi ro còn lại và đối chiếu pilot

{vals('ablation')}

{means(aux,bi)}

Khi bỏ trường, AUC vẫn khoảng 0,867–0,868 so với prior 0,5. Điểm test thấp hơn pilot khoảng 0,0053–0,0055. Không thể quy toàn bộ tín hiệu còn lại cho nghề hoặc một trường cụ thể. Tỷ lệ đúng tra cứu 97,44–97,70% ở B3.1 chỉ trên khoảng 21% mẫu đối chứng nội bộ train có khóa đủ thuần. Không dùng nó làm tỷ lệ dự đoán test.

## Full − Raw khi bỏ trường

{comparison(af)}

{tab(af,'model seed delta lower upper delta_brier delta_log_loss delta_balanced_accuracy delta_f1')}

Năm trong sáu CI chứa 0. Khoảng LR seed 43 nằm dưới 0, với hiệu nhỏ khoảng −0,000114. Mức thay đổi trung bình do chuyển Raw sang Full nhỏ hơn nhiều so với hiệu có − bỏ. Không chứng minh tương đương hoặc an toàn. Không đánh giá tác động trực tiếp của nhiễu trên số dư đã loại.

{pic('monthly_ir')}

Theo [giao thức](EXTENDED_ATTRIBUTE_B3_3_PROTOCOL.md), dùng 2.000 lượt ghép cặp phân tầng theo nhãn thật, percentile 95% có điều kiện trên mô hình đã fit, không hiệu chỉnh đa so sánh. Các seed có dòng test chung. Diễn giải mô tả. [12 lượt riêng]({root}/ablation_12.csv) · [12 cặp có − bỏ]({root}/paired_monthly_ir_12.csv) · [6 cặp Full − Raw]({root}/paired_ablation_raw_full_6.csv) · [Tổng hợp hiệu]({root}/paired_summary.csv).
""")
if __name__=='__main__':
    with guard():make()
