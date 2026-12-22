from recovery341 import *
from datetime import datetime
from b34_publish import md,fmt
def report(name,body):
    p=Path(name+'.md')
    p.write_text(body,encoding='utf8')
def tab(df,cols,headers):
    return md(headers,df[cols.split()].itertuples(index=False,name=None))
def sd(x):return fmt(x.mean())+' ± '+fmt(x.std())
def table_by_method(t,m,q):
    rows=[];col=cfg['primary'][t]
    z=m[m.target==t]
    for (f,p),g in z.groupby(['family','pooling']):
        pair=q[(q.target==t)&(q.family==f)&(q.pooling==p)]
        assert len(pair)==3
        rows.append([f,p,sd(pair.raw),sd(pair.full),sd(pair.delta),int((pair.upper<0).sum())])
    for model,part in load(OLD/'metrics_36.csv').query('target==@t').groupby('model'):
        a=part.pivot(index='seed',columns='condition',values=col)
        rows.append([model,'B3.3',sd(a.raw),sd(a.full),sd(a.full-a.raw),'—'])
    return md('Họ|Pooling|Raw|Full|Full − Raw|CI âm',rows)
def recover():
    cv=load(D/'recovery_convergence.csv')
    tests=load(D/'recovered_metrics.csv')
    a=read(D/'recovery_audit.json');pair=load(D/'recovery_paired_main.csv');sec=load(D/'recovery_paired_secondary.csv')
    pc=load(D/'per_class_metrics.csv');memory=pd.read_json(D/'resources.jsonl',lines=True)
    events=[json.loads(r) for r in (D/'events.jsonl').read_text().splitlines()]
    start=next(r['utc'] for r in events if r['stage']=='fit')
    end=next(r['utc'] for r in events if r['stage']=='scored')
    total=(datetime.fromisoformat(end)-datetime.fromisoformat(start)).total_seconds()
    z=pc.query("target=='married'");u=pc.query("target=='occupation'")
    folder=D.as_posix()
    report('EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT',f"""# B3.4.1 · Phục hồi hội tụ của probe đóng băng

**{a['valid']}/10 lượt đạt.** Đã chấm {a['test_rows']:,} dòng test và lưu {a['validation_rows']:,} dòng validation. Bổ sung {a['pairs']} cặp chính và {a['secondary']} cặp AUC phụ. Không chấm lại test cho 134 probe cũ.

## Vì sao cần V2

Bảy lượt ViDeBERTa và ba lượt XLM-R dừng với trạng thái LBFGS 1 do hết 1.000 vòng. Đây là nguyên nhân dừng được ghi trong [hồ sơ gốc](runs/extended_attribute_b3_4/failed_probes.csv). Chưa xác định nguyên nhân sâu hơn về điều kiện số. Cả ba nguồn failed_probes.csv, convergence.csv và audit.json khớp chính xác, kèm 10 failure.json và không có tệp test cho các khóa này. Các lượt khác đã có kết quả nên ngoại lệ mang tính hậu nghiệm. Không dùng mức điểm test để chọn probe.

[Giao thức V2](EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md) cho phép thêm số vòng như tiền lệ mDeBERTa. [Khác biệt duy nhất]({folder}/protocol_difference.csv) là tăng trần 1.000 lên 5.000 cho 10 khóa. Khởi tạo chuẩn, không warm start. Giữ LBFGS, C=1, L2, tol=10⁻⁴, intercept, không trọng số lớp, scaler và LR FP64 trên train 48.000 dòng. Thứ tự nhãn, split, embedding và argmax giữ nguyên. Không dùng ngưỡng nhị phân.

## Kiểm tra trước khi chạy

Biên bản [lần kiểm tra đầu]({folder}/preflight_01/locked_protocol_v2.json) lưu lỗi đọc thuộc tính dtype của pandas thay vì cột dtype. Không fit với khóa này. Đã sửa bộ đọc và xác minh cả năm ma trận bằng SHA-256, 80.000 × 768 FP32, row_index, schema, nhãn, split, hash ID, cấu hình tokenizer và revision đã khóa. Không mở 91 ma trận khác. Không tải encoder hay tạo embedding. Khóa có hiệu lực lúc {read(LOCK)['utc']}, SHA-256 `{sha(LOCK)}`. Fit đầu tiên lúc {start}. [Khóa mô hình]({folder}/models_locked.json) lúc {read(D/'models_locked.json')['utc']} trước khi chấm test.

## Kết quả hội tụ

{tab(cv,'family pooling target seed condition n_iter fit_seconds peak_ram_mib coefficient_norm','Họ|Pooling|Đích|Seed|Điều kiện|Vòng|Giây fit|RAM đỉnh MiB|Chuẩn hệ số')}

CPU tuần tự, tối đa 4 luồng OpenBLAS, mỗi probe một tiến trình. Tổng thời gian trong hàm fit {cv.fit_seconds.sum():.1f} giây. Từ bắt đầu fit đến hết test {total:.1f} giây. RAM đỉnh của tiến trình fit {cv.peak_ram_mib.max():.2f} MiB. Mẫu RAM khả dụng thấp nhất {memory.ram_gib.min():.3f} GiB và đĩa trống thấp nhất {memory.disk_gib.min():.3f} GiB, lấy mẫu mỗi 10 giây. [Cấu hình]({folder}/locked_protocol_v2.json) · [Hệ số, intercept, cảnh báo, hash và chẩn đoán validation]({folder}/recovery_convergence.csv).

## Điểm test mới

{tab(tests,'family pooling target seed condition macro_f1 balanced_accuracy auc_ovr_macro missing_predictions','Họ|Pooling|Đích|Seed|Điều kiện|Macro F1|BA|OvR macro|Số lớp bỏ qua')}

**Mã hôn nhân.** Trung bình {100*z[z.code==1].predicted_share.mean():.4f}% dự đoán là mã 1. Recall các mã 0, 2, 3 trung bình lần lượt {', '.join(fmt(z[z.code==i].recall.mean()) for i in (0,2,3))}. Không gán ý nghĩa nghiệp vụ cho mã. Phân biệt xác suất với quyết định chọn lớp.

**Nghề nghiệp.** Macro F1 của các lượt mới từ {fmt(tests.query("target=='occupation'").macro_f1.min())} đến {fmt(tests.query("target=='occupation'").macro_f1.max())}. Tỷ lệ dự đoán cao nhất cho một lớp trong một lượt là {100*u.predicted_share.max():.2f}%. Giữ đủ 10 nghề trong thước đo.

Có {int(tests.collapse.sum())} lượt chỉ chọn một lớp và {int((tests.missing_predictions>0).sum())} lượt không chọn đủ lớp. [Kết quả chi tiết]({folder}/recovered_metrics.csv) · [Từng lớp]({folder}/per_class_metrics.csv) · [Ma trận]({folder}/confusion_matrices/).

## Chênh lệch ghép cặp

ViDeBERTa Mean married seed 42 thiếu cả Raw và Full. Tám cặp còn lại dùng lại xác suất test của vế đã đạt từ B3.4. Kiểm tra cùng chỉ số và nhãn. Các hiệu là Full − Raw.

{tab(pair,'family pooling target seed delta lower upper','Họ|Pooling|Đích|Seed|Δ Macro F1|Cận dưới|Cận trên')}

{tab(sec,'family pooling target seed delta lower upper','Họ|Pooling|Đích|Seed|Δ OvR macro|Cận dưới|Cận trên')}

Bootstrap ghép cặp phân tầng nhãn thật 2.000 lần với SeedSequence([seed,3]). Cùng mẫu hai vế, không fit lại. Hai cách tính xếp hạng và lấy mẫu độc lập khớp với sai lệch cực đại {a['bootstrap_max_error']}. CI percentile 95% riêng lẻ có điều kiện trên mô hình đã fit, chưa hiệu chỉnh đa so sánh. Các seed giao nhau. Không suy ra tương đương khi chứa 0.

[Kiểm toán]({folder}/recovery_audit.json) kiểm tra lại 134 bộ chỉ số cũ từ xác suất, nhãn, thứ tự, hash và nguồn của 216 kết quả trước, 12 ablation, toàn bộ CI cũ. Xem [bảng hợp nhất](EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT.md) để đối chiếu LR/HGB.
""")
def complete(findings):
    m=load(C/'metrics_144.csv');q=load(C/'paired_main_72.csv');sec=load(C/'paired_secondary_48.csv')
    pc=load(C/'per_class_metrics.csv')
    root=C.as_posix()
    chunks=[]
    for t in Y:
        g=m[m.target==t];z=q[q.target==t];r=pc[pc.target==t]
        old=load(N/'paired_main_72.csv').query('target==@t')
        ref=load(OLD/'baselines.csv').query('target==@t').groupby('baseline')[cfg['primary'][t]].mean()
        title={'married':'Mã hôn nhân · Macro F1','occupation':'Nghề nghiệp · Macro F1','balance':'Nhóm số dư · ROC-AUC'}[t]
        aux=sec[sec.target==t]
        more=f"OvR macro phụ có {int((aux.upper<0).sum())} khoảng âm và {int((aux.lower>0).sum())} khoảng dương trong 24 cặp." if t!='balance' else ''
        chunks.append(f"""## {title}

{table_by_method(t,m,q)}

Đối chứng theo train gồm đa số {fmt(ref.majority)}, prior {fmt(ref.train_prior)} và rút theo prior {fmt(ref.random_train_prior)}. Có {int(g.collapse.sum())} lượt chỉ chọn một lớp và {int((g.missing_predictions>0).sum())} lượt không chọn đủ lớp.

B3.4 ban đầu có {len(old)} cặp hợp lệ, trong đó {int((old.upper<0).sum())} CI âm. Sau hợp nhất có 24 cặp, với {int((z.upper<0).sum())} CI âm, {int((z.lower>0).sum())} CI dương và {int(((z.lower<=0)&(z.upper>=0)).sum())} CI chứa 0. {more}

{findings[t]}

![So sánh 3 seed]({root}/figures/{t}_vs_table.png)

![Khoảng 95%]({root}/figures/{t}_ci.png)
""")
    report('EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT',f"""# B3.4 hoàn chỉnh · Ba thuộc tính, bốn encoder, hai pooling

*A Modular Banking Privacy Pipeline with Controlled Attribute-Inference Evaluation*

**144/144 probe đạt kiểm toán.** 134 lượt gốc cộng 10 lượt [phục hồi V2](EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT.md). Toàn dự án có 216 + 144 = **360/360** tổ hợp chính, 180 cặp chính và 12 ablation riêng. Không tính pilot hay lần fit lỗi. [Báo cáo gốc](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md) vẫn ghi nhận đúng trạng thái trước phục hồi.

[Phiên bản từng lượt]({root}/protocol_versions.csv) ghi nguồn, trần gốc, trần thực tế, số vòng, hash mô hình, tham chiếu dự đoán và hồ sơ thất bại. Chỉ thay giới hạn vòng lặp đã duyệt. Không trích xuất lại embedding. Các bảng ghi trung bình ± SD mẫu ba seed 42, 43, 44 và hiệu từng cặp Full − Raw. Cột CI âm đếm số cặp Transformer có cận trên dưới 0. Không so trực tiếp thước đo giữa các đích.

![Số vòng phục hồi]({root}/figures/recovery_iterations.png)

"""+'\n'.join(chunks)+f"""
## Kiểm toán và giới hạn

Có 2.304.000 dòng validation và 2.304.000 dòng test từ các tệp gốc và V2. Khớp 144 khóa duy nhất, 72 cặp chính, 48 cặp OvR phụ. Giữ đúng các giá trị cũ trong 63 cặp chính và 39 cặp phụ, bổ sung chín cặp cho mỗi nhóm. Đối chiếu xác suất lưu và phân vị từ các chuỗi bootstrap. Ba cặp seed có 3.205, 3.202, 3.218 dòng test chung. Không coi ba seed độc lập hoặc gộp dòng.

CI 95% có điều kiện trên mô hình đã fit. Đây là phân tích thăm dò, chưa hiệu chỉnh đa so sánh. CI chứa 0 không xác nhận tương đương. Các CI của hiệu Raw–Full không phải kiểm định giữa các mô hình. Đọc kết quả cùng khác biệt tokenizer và ngoại lệ hội tụ, gồm mDeBERTa V2 từ trước, cùng cảnh báo regex ViDeBERTa đã ghi ở B3.4. Dữ liệu tổng hợp và việc đã xem kết quả các tổ hợp khác giới hạn suy rộng. Không chứng minh bảo đảm riêng tư hoặc nhân quả.

[Điểm]({root}/metrics_144.csv) · [Tổng hợp]({root}/summary.csv) · [Cặp chính]({root}/paired_main_72.csv) · [Cặp phụ]({root}/paired_secondary_48.csv) · [Từng lớp]({root}/per_class_metrics.csv) · [Hình]({root}/figures/) · [Kiểm toán]({root}/audit.json) · [Kế hoạch B4](EXTENDED_ATTRIBUTE_B4_FINAL_PLAN.md).
""")
