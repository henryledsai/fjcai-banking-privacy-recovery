"""Aggregate frozen runs. No model imports or fitting."""
from pathlib import Path
import json, numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
S=Path('runs/phobert_official_summary')
B=S.parent/'final_reconstruction'
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def save(f,t):
    if f.exists():assert f.read_text(encoding='utf8')==t,f
    else:
        with f.open('x',encoding='utf8') as g:g.write(t)
def csv(df,name):save(S/(name+'.csv'),df.to_csv(index=False,lineterminator='\n'))
def fmt(v):
    if isinstance(v,(float,np.floating)):return f'{v:.6f}' if abs(v)>=.001 else f'{v:.4g}'
    return str(v)
def table(df):
    rows=[list(df.columns),['---']*len(df.columns),*df.itertuples(index=False,name=None)]
    return '\n'.join('| '+' | '.join(map(fmt,row))+' |' for row in rows)
def sub(df,cols):return table(df[cols.split()])
def collect(s):
    r=S.parent/f'phobert_official_seed{s}'
    d=S.parent/f'phobert_diagnostics_seed{s}'
    cfg=js(r/'run.json')
    assert cfg['seed']==s and cfg['audit']=='passed' and cfg['audited_updates']==12000
    assert cfg['protocol']==ref['protocol'] and cfg['dataset_sha256']==ref['dataset_sha256']
    for k in 'revision precision epochs optimizer scheduler batch_size gradient_accumulation learning_rate weight_decay clip max_length feature_order sigma noise_scheme'.split():assert cfg[k]==ref[k]
    t=read(r/'split_indices.csv')
    pd.testing.assert_frame_equal(t,read(B/'split_indices.csv').query('seed==@s').reset_index(drop=True))
    testsets[s]=set(t.query("partition=='test'").row_index)
    m=read(r/'model_comparison.csv')
    assert len(m)==6 and m.seed.eq(s).all()
    metrics.append(m)
    intervals.append(read(r/'paired_auc_intervals.csv'))
    hist=read(d/'epochs.csv')
    epochs.append(hist.assign(seed=s))
    dist=read(d/'distribution.csv').query("model=='PhoBERT' and label=='all'")
    a=dist.merge(read(d/'scores.csv'),on=['part','model','condition'],validate='1:1')
    probs.append(a.assign(seed=s))
    g=read(d/'logits.csv')
    z=read(d/'representations.csv').query("layer=='12'").copy()
    z=z.merge(g.groupby(['condition','epoch']).margin.std().rename('logit_sd').reset_index())
    for k in ['relative_rms','logit_sd']:
        z[k+'_ratio']=z[k]/z.groupby('condition')[k].transform('first')
    val=read(r/'validation_probabilities.csv.gz')
    for c in ['raw','full']:
        v=val[val.condition==c].iloc[:512]
        for ep in range(3):
            q=g.query("condition==@c and epoch==@ep")
            assert len(q)==512 and np.array_equal(v.row_index,q.row_index) and np.array_equal(v.label,q.label)
        assert np.array_equal(v.probability.to_numpy('float32'),q.probability.to_numpy('float32'))
    probes.append(z.assign(seed=s))
    if s==42:return
    sanity=js(r/'sanity.json')['conditions']
    assert all(v['passed'] and v['init']==cfg['initial_head'] for v in sanity.values())
    diag=read(r/'serialization_diagnostics.csv')
    assert diag.clipped_rows.eq(0).all()
    ci=intervals[-1].iloc[0]
    result=m[m.model=='PhoBERT']
    frozen=read(r/'validation_summary.csv')
    frozen['threshold']=frozen.threshold.map(repr)
    text=f"""# PhoBERT chính thức · Seed {s}

Mở rộng suy luận TP.HCM theo mục VI, dùng [giao thức seed 42](../../PHOBERT_EXPERIMENT_PROTOCOL.md) với seed {s} cho phân hoạch, khởi tạo, shuffle, bảo vệ và bootstrap. [Cấu hình và hash](../phobert_official_seed{s}/run.json). BF16 khi train, FP32 khi đánh giá, AdamW 2e−5, weight decay 0,01, tích lũy 8 × 2, clip 1, không scheduler. Raw và Full khởi tạo độc lập cùng pretrained và cùng hash đầu phân loại. Serialization V2 không cắt trường. Cùng thứ tự 48.000/16.000/16.000 của bản tái dựng, loại định danh và hai nhãn. Sanity độc lập trên 16 dòng train đạt ở bước {sanity['raw']['trace'][-1]['step']} Raw và {sanity['full']['trace'][-1]['step']} Full.

## Huấn luyện

{sub(hist,'condition epoch updates train_loss validation_loss validation_auc grad_mean grad_max clip_rate training_seconds allocated_mib reserved_mib')}

Đã kiểm toán 12.000 bước, 4 checkpoint. Tổng train {hist.training_seconds.sum()/60:.2f} phút. Bộ nhớ tính bằng MiB, clip_rate là tỷ lệ chuẩn L2 trước clip vượt 1.

## Ngưỡng validation và test

Chọn BA trên validation bằng evaluation.choose_threshold ở checkpoint epoch 2 và khóa cả hai ngưỡng trước test. Xem [khóa](../phobert_official_seed{s}/locked_thresholds.json).

{table(frozen)}

{sub(result,'condition roc_auc accuracy precision recall f1 balanced_accuracy ap pr_auc tn fp fn tp')}

ΔAUC Full − Raw {ci.delta_auc:+.7f}, CI 95% [{ci.lower_95:+.7f}, {ci.upper_95:+.7f}], 200 bootstrap ghép cặp phân tầng theo nhãn.

## Chẩn đoán

{sub(a,'part condition mean sd minimum maximum distinct duplicate_excess cross_ties gap brier logloss auc')}

Phân phối theo nhãn nằm trong [distribution.csv](../phobert_diagnostics_seed{s}/distribution.csv). duplicate_excess = 1 − số xác suất phân biệt / N, cross_ties là tỷ lệ cặp khác lớp hòa, gap là trung bình lớp 1 trừ lớp 0. Đọc xác suất đúng FP32 trước khi tính.

{sub(z,'condition epoch relative_rms relative_rms_ratio logit_sd logit_sd_ratio')}

Mốc 0 là khởi tạo. Trên 512 dòng đầu validation, relative_rms đo độ phân tán vector đầu chuỗi lớp 12 đã trừ tâm chia chuẩn trung bình. logit_sd là SD mẫu của z₁ − z₀. Các cột ratio chia cho mốc 0 cùng điều kiện. Cả 1.024 xác suất epoch 2 khớp FP32. Biến thiên nhỏ không tự quyết định thứ tự dự đoán. Không suy ra nguyên nhân tối ưu hóa hay bảo đảm riêng tư từ một seed.

![Loss](../phobert_diagnostics_seed{s}/figures/01_train.png)
![Phân phối](../phobert_diagnostics_seed{s}/figures/07_by_label.png)
![Encoder](../phobert_diagnostics_seed{s}/figures/12_layers.png)
"""
    save(S/f'PHOBERT_OFFICIAL_SEED{s}_REPORT.md',text)
ref=js(S.parent/'phobert_official_seed42/run.json')
metrics=[];intervals=[read(B/'paired_auc_intervals.csv')];epochs=[];probs=[];probes=[];testsets={}
for s in (42,43,44):collect(s)
cols='roc_auc accuracy precision recall f1 balanced_accuracy ap pr_auc'.split()
m=pd.concat(metrics,ignore_index=True)[['model','seed','condition',*cols,'threshold','tn','fp','fn','tp']]
assert len(m)==18 and not m.duplicated(['model','seed','condition']).any()
ci=pd.concat(intervals,ignore_index=True).sort_values(['model','seed'])
wide=m.pivot(index=['model','seed'],columns='condition',values='roc_auc').reset_index().merge(ci,validate='1:1')
assert len(wide)==9 and np.allclose(wide.full-wide.raw,wide.delta_auc,rtol=0,atol=1e-12)
agg=m.groupby(['model','condition'])[cols].agg(['mean','std'])
agg.columns=['_'.join(k) for k in agg.columns]
agg=agg.reset_index()
diff=wide.groupby('model').delta_auc.agg(['mean','std']).reset_index()
a=pd.concat(probs,ignore_index=True)
z=pd.concat(probes,ignore_index=True)
last=z.query('epoch==2').merge(a.query("part=='test'"),on=['seed','condition'])
for name,df in [('metrics',m),('summary',agg),('paired',wide),('delta_summary',diff),('probabilities',a),('encoder',z),('epochs',pd.concat(epochs))]:csv(df,name)
paper=read(Path('paper_reference/summary.csv')).query("task=='geography' and condition in ['raw','full'] and metric=='roc_auc_mean'")[['model','condition','published']].merge(agg[['model','condition','roc_auc_mean']])
csv(paper,'published_vs_reconstruction')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'font.size':10})
def finish(name):
    f=S/(name+'.png')
    if not f.exists():plt.savefig(f,dpi=300)
    plt.close()
    with Image.open(f) as im:
        assert abs(im.info['dpi'][0]-300)<.2
        im.verify()
colors=['#006981','#c44c1e']
fig,axes=plt.subplots(1,3,figsize=(12,4),layout='constrained',sharey=True)
for ax,mod in zip(axes,['LR','HGB','PhoBERT']):
    for c,col in zip(['raw','full'],colors):
        g=m.query('model==@mod and condition==@c')
        ax.plot(g.seed,g.roc_auc,'o-',color=col,label=c.title())
    ax.set(title=mod,xticks=[42,43,44],xlabel='Seed')
    ax.axhline(.5,ls=':',color='gray')
    ax.legend()
axes[0].set_ylabel('ROC-AUC test')
finish('auc')
fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
for i,row in enumerate(wide.itertuples()):
    col='#71419b' if row.model=='PhoBERT' else colors[0]
    ax.plot([row.lower_95,row.upper_95],[i,i],color=col)
    ax.scatter(row.delta_auc,i,c=col)
ax.set(yticks=range(9),yticklabels=[f'{q.model} · {q.seed}' for q in wide.itertuples()],xlabel='ΔAUC Full − Raw và CI 95% ghép cặp')
ax.axvline(0,ls=':',color='gray')
finish('intervals')
fig,axes=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
for ax,key,title in zip(axes,['relative_rms_ratio','logit_sd_ratio','sd'],['Phân tán CLS / khởi tạo','SD hiệu logits / khởi tạo','SD xác suất test']):
    for c,col in zip(['raw','full'],colors):
        g=last[last.condition==c]
        ax.plot(g.seed,g[key],'o-',color=col,label=c.title())
    ax.set(yscale='log',title=title,xticks=[42,43,44],xlabel='Seed')
    ax.legend()
finish('collapse')
n=((last.relative_rms_ratio<1)&(last.logit_sd_ratio<1)).sum()
inter=[len(testsets[i]&testsets[j]) for i,j in [(42,43),(42,44),(43,44)]]
text=f"""# PhoBERT · Kết quả địa lý trên ba seed

## Thiết kế và nguồn

[Seed 42](../../PHOBERT_OFFICIAL_SEED42_REPORT.md) dùng lại nguyên trạng. [Seed 43](PHOBERT_OFFICIAL_SEED43_REPORT.md) và [seed 44](PHOBERT_OFFICIAL_SEED44_REPORT.md) theo cùng [giao thức](../../PHOBERT_EXPERIMENT_PROTOCOL.md), chỉ thay seed và các thành phần phụ thuộc seed. Mỗi điều kiện 6.000 cập nhật. Hai seed mới 24.000 cập nhật đã kiểm toán, tổng ba seed 36.000. Dữ liệu tổng hợp, cùng hàng giữa các mô hình trong từng seed. Tập test của cặp 42–43, 42–44 và 43–44 trùng lần lượt {inter[0]}, {inter[1]}, {inter[2]} dòng. Không gộp xác suất thành quan sát độc lập. SD mẫu giữa ba seed chỉ mô tả dao động, không phải sai số chuẩn.

Bảng IV bài gốc và [bản tái dựng](../final_reconstruction/metrics.csv) có AUC trung bình như sau. PhoBERT là mở rộng mục VI, không có số PhoBERT công bố trong bảng này.

{table(paper)}

## Điểm test

{sub(m,'model seed condition roc_auc accuracy precision recall f1 balanced_accuracy ap pr_auc')}

![So sánh AUC](auc.png)

### Trung bình và SD mẫu

{table(agg)}

[CSV đầy đủ](metrics.csv) gồm ngưỡng và ma trận nhầm lẫn. BA là balanced accuracy, AP là average precision và PR-AUC dùng hình thang.

## Hiệu ghép cặp

{table(wide)}

{table(diff)}

![Hiệu và khoảng tin cậy](intervals.png)

Mỗi khoảng dùng 200 lần bootstrap trong từng lớp với cùng chỉ số cho Raw và Full. Khoảng đo bất định theo dòng test của hai mô hình cố định. Không suy ra CI gộp từ ba seed.

## Dấu hiệu đầu ra gần hằng

{sub(last,'seed condition relative_rms_ratio logit_sd_ratio sd distinct duplicate_excess cross_ties auc')}

![Ba phép đo biến thiên](collapse.png)

Giảm đồng thời độ phân tán CLS lớp 12 và SD hiệu logits so với khởi tạo ở {n}/6 lượt. Đây là số lượt giảm theo chiều quan sát, không đặt ngưỡng phân loại collapse. Đo 512 dòng đầu validation mỗi seed, khớp xác suất epoch 2. SD xác suất test từ {last.sd.min():.3g} đến {last.sd.max():.3g}, số điểm phân biệt từ {last.distinct.min()} đến {last.distinct.max()} trên 16.000 dòng. Xem [xác suất](probabilities.csv), [biểu diễn](encoder.csv) và [huấn luyện](epochs.csv). AUC dựa trên thứ tự và cho nửa điểm với cặp hòa, không tỷ lệ thuận với độ phân tán.
"""
ph=wide[wide.model=='PhoBERT']
rates=m.pivot(index=['seed','condition'],columns='model',values='roc_auc')
text+="""\n## Diễn giải và giới hạn\n\n"""
for c in ['raw','full']:
    g=last[last.condition==c]
    text+=f"**{c.title()}** có AUC trung bình {g.auc.mean():.6f}, {sum(g.auc>.5)}/3 seed trên 0,5. Tỷ số phân tán CLS cuối so với ban đầu {g.relative_rms_ratio.min():.3g}–{g.relative_rms_ratio.max():.3g}, SD xác suất {g.sd.min():.3g}–{g.sd.max():.3g}.\n\n"
text+=f"""PhoBERT thấp hơn LR ở {sum(rates.PhoBERT<rates.LR)}/6 cặp và thấp hơn HGB ở {sum(rates.PhoBERT<rates.HGB)}/6 cặp. ΔAUC PhoBERT trung bình {ph.delta_auc.mean():+.6f}, {sum(ph.delta_auc<0)}/3 hiệu âm và {sum(ph.upper_95<0)}/3 khoảng nằm hoàn toàn dưới 0. Những phép so sánh này không kiểm định AUC riêng với 0,5.

Mức giảm biến thiên đã hiện diện trước softmax nếu hiệu logits giảm cùng biểu diễn đầu chuỗi. Điều này chưa xác định nguyên nhân ở tối ưu hóa, cách biểu diễn số và mã hay giới hạn của dữ liệu. Suy luận yếu của một mô hình chưa chứng minh an toàn thông tin. Chỉ đánh giá một thuộc tính trên dữ liệu tổng hợp. Pilot trước đã quan sát một phần test seed 42.

Ưu tiên thăm dò lớp giữa với backbone đóng băng, đối chứng nhãn hoán vị và thay từng yếu tố trên train/validation theo kế hoạch riêng trước khi cân nhắc ViDeBERTa. Đổi kiến trúc ngay sẽ gây khó khăn khi phân biệt ảnh hưởng của mô hình và biểu diễn. Không dùng test đã xem để lựa chọn phương án.
"""
target=S/'PHOBERT_THREE_SEED_FINAL_REPORT.md'
intro=(S/'interpretation.md').read_text(encoding='utf8')
final=text.replace('## Thiết kế và nguồn',intro+'\n\n## Thiết kế và nguồn',1)
if target.exists() and target.read_text(encoding='utf8')==text:
    target.write_text(final,encoding='utf8')
else:
    save(target,final)
print('Verified 18 rows, 9 paired intervals and 3 seeds')
