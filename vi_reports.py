"""Read completed artifacts only. Publish new files exclusively after all checks."""
import json,hashlib,itertools
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from sklearn.metrics import *
from protocol import load_data,DATASET
from evaluation import measure

R=Path('runs')
S=R/'videberta_frozen_probe_summary'
F=R/'videberta_research_final'
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,b):
    if f.exists():assert f.read_bytes()==b,f
    else:
        with f.open('xb') as h:h.write(b)
def csv(d,name,x):save(d/(name+'.csv'),x.to_csv(index=False).encode('utf8'))
def md(d,name,s):save(d/(name+'.md'),s.encode('utf8'))
def table(cols,rows):
    def line(a):return '| '+' | '.join(map(str,a))+' |'
    return '\n'.join([line(cols.split()),line(['---']*len(cols.split()))]+[line(a) for a in rows])
def agg(x,keys):
    t=x.drop(columns='seed').groupby(keys,sort=False)
    assert t.size().eq(3).all()
    a=t.agg(['mean','std'])
    a.columns=['_'.join(c) for c in a.columns]
    return a.reset_index()
def fmt(r,k):return f"{r[k+'_mean']:.5f} ± {r[k+'_std']:.5f}"
def cat(x):return pd.concat(x,ignore_index=True)
_,targets,fingerprint=load_data(DATASET)
y=targets.geography.to_numpy()
splits=read(R/'final_reconstruction/split_indices.csv')
tests={};metrics=[];pairs=[];allmodels=[];baselines=[];stats=[];costs=[];checks=[];trace=[]
seeds=[42,43,44]
for seed in seeds:
    d=R/f'videberta_frozen_probe_seed{seed}'
    run=js(d/'run.json')
    assert run['status']=='complete' and run['audit']=='passed' and run['seed']==seed
    assert run['protocol']==sha(Path('VIDEBERTA_FROZEN_PROBE_PROTOCOL.md'))
    assert js(d/'pretrained.json')['dataset_sha256']==fingerprint
    split=read(d/'split_indices.csv')
    pd.testing.assert_frame_equal(split,splits.query('seed==@seed').reset_index(drop=True))
    assert split.row_index.nunique()==80000
    tr,va,te=[split.loc[split.partition==p,'row_index'].to_numpy() for p in ['train','validation','test']]
    assert list(map(len,[tr,va,te]))==[48000,16000,16000]
    tests[seed]=set(te)
    yy=y[te]
    for name,p in [('train_prior',np.full(len(te),y[tr].mean())),('always_positive',np.ones(len(te)))]:
        baselines.append(dict(seed=seed,baseline=name,probability=p[0],**measure(yy,p,.5),positive_rate=(p>=.5).mean(),accuracy=((p>=.5)==yy).mean(),brier=brier_score_loss(yy,p),logloss=log_loss(yy,p),sd=p.std(),distinct=np.unique(p).size))
    m=read(d/'metrics.csv').assign(seed=seed)
    m['positive_rate']=(m.tp+m.fp)/len(te)
    locks=js(d/'locked.json')
    m['iterations']=m.key.map({k:r['iterations'] for k,r in locks.items()})
    assert len(m)==8 and m.iterations.lt(1000).all()
    metrics.append(m)
    z=read(d/'comparison.csv')
    assert len(z)==14 and z.seed.eq(seed).all()
    z['positive_rate']=(z.tp+z.fp)/len(te)
    allmodels.append(z)
    pairs.append(read(d/'paired_all.csv').assign(seed=seed))
    stats.append(read(d/'embedding_stats.csv').assign(seed=seed))
    co=read(d/'cost.csv').assign(seed=seed)
    co['tokenization_s']=np.nan
    if seed!=42:
        co.loc[co.condition=='full','tokenization_s']=js(d/'inputs.json')['full_tokenization_s']
    costs.append(co)
    al=read(d/'alignment.csv')
    assert al.n.sum()==1280 and al.max_abs.max()<1e-5
    man=js(d/'manifest.json')
    assert man['backbone_sha256_before']==man['backbone_sha256_after']==js(R/'videberta_prepare_42/model.json')['backbone']
    for key,row in man['chunks'].items():
        assert all(sha(d/f)==h for f,h in row['files'].items())
        if key.startswith('raw'):assert row['files']==js(R/'videberta_frozen_probe_seed42/manifest.json')['chunks'][key]['files']
    checks.append(dict(seed=seed,audit=run['audit'],backbone=man['backbone_sha256_before'],alignment_n=al.n.sum(),max_error=al.max_abs.max(),chunks=len(man['chunks']),finished=run['finished'],audited=run['audited']))
    for f in sorted(d.iterdir()):
        if f.suffix in ('.json','.csv','.joblib','.npz'):trace.append(dict(path=f.as_posix(),sha256=sha(f)))
assert len({js(R/f'videberta_frozen_probe_seed{s}/manifest.json')['chunks']['full_0']['files']['full_first_0.npy'] for s in seeds})==3
metrics=cat(metrics)
v=metrics.query("part=='test'").copy()
assert len(v)==12
z=cat(allmodels)
main=z[z.model!='PhoBERT']
ft=z[z.model=='PhoBERT']
pairs=cat(pairs)
ci=pairs[pairs.model.str.startswith('Vi-')]
assert len(ci)==6
stats=cat(stats)
costs=cat(costs)
base=pd.DataFrame(baselines)
over=pd.DataFrame([dict(a=a,b=b,shared=len(tests[a]&tests[b])) for a,b in itertools.combinations(seeds,2)])
summary=agg(main,['model','condition'])
extra=agg(ft,['model','condition'])
for name,x in dict(metrics=metrics,paired=ci,embedding_stats=stats,cost=costs,baselines=base,audit=pd.DataFrame(checks),test_summary=agg(v.drop(columns='part'),['key']),embedding_summary=agg(stats,['key']),delta_summary=agg(ci[['model','seed','delta_auc']],['model']),baseline_summary=agg(base,['baseline'])).items():csv(S,name,x)
for name,x in dict(comparison=main,summary=summary,phobert_finetune=ft,finetune_summary=extra,test_overlap=over,paired_main=pairs[pairs.model!='PhoBERT'],phobert_finetune_ci=pairs[pairs.model=='PhoBERT'],source_hashes=pd.DataFrame(trace)).items():csv(F,name,x)
import io
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10,'axes.titleweight':'bold','axes.titlecolor':'#15344d','axes.axisbelow':True})
colors=['#006e74','#b44b27']
def figfile(fig,d,name):
    b=io.BytesIO()
    fig.savefig(b,dpi=300,format='png')
    plt.close(fig)
    b.seek(0)
    with Image.open(b) as im:
        assert abs(im.info['dpi'][0]-300)<.1
        im.verify()
    save(d/(name+'.png'),b.getvalue())
fig,ax=plt.subplots(figsize=(9,4.5),layout='constrained')
for j,c in enumerate(['raw','full']):
    g=summary[summary.condition==c]
    ax.errorbar(g.roc_auc_mean,np.arange(len(g))+(.12 if j else -.12),xerr=g.roc_auc_std,fmt='o',capsize=4,color=colors[j],label=c.title())
ax.set(yticks=np.arange(len(g)),yticklabels=g.model,xlabel='ROC-AUC test',title='Khả năng suy luận địa lý  •  Trung bình ± SD mẫu trên ba seed')
ax.invert_yaxis()
ax.axvline(.5,ls=':',color='gray')
ax.grid(axis='x',alpha=.2)
ax.legend(frameon=False)
figfile(fig,F,'comparison')
fig,ax=plt.subplots(figsize=(9,4),layout='constrained')
for i,r in enumerate(ci.itertuples()):
    color=colors[int(r.model=='Vi-Mean')]
    ax.plot([r.lower_95,r.upper_95],[i,i],color=color,lw=2)
    ax.scatter(r.delta_auc,i,color=color,s=45)
ax.axvline(0,color='gray',ls='--')
ax.set(yticks=range(6),yticklabels=[f'{r.seed}   {r.model}' for r in ci.itertuples()],xlabel='Δ ROC-AUC  (Full − Raw)',title='ViDeBERTa  •  Khoảng bootstrap ghép cặp 95% theo seed')
ax.invert_yaxis()
figfile(fig,S,'paired')
fig,axes=plt.subplots(1,3,figsize=(12,5),sharey=True,layout='constrained')
for a,k,title in zip(axes,['positive_rate','f1','balanced_accuracy'],['Tỷ lệ dự đoán dương','F1','Balanced accuracy']):
    a.barh(np.arange(12),v[k],color=[colors[int(x.startswith('full'))] for x in v.key],height=.6)
    a.set(xlim=(0,1.02),yticks=range(12),yticklabels=[f'{r.seed}   {r.key}' for r in v.itertuples()],title=title)
    a.axvline({'positive_rate':1,'f1':base.f1.mean(),'balanced_accuracy':.5}[k],ls=':',color='#333333')
axes[0].invert_yaxis()
fig.suptitle('ViDeBERTa  •  Đường chấm biểu thị trung bình của quy tắc luôn dương',weight='bold')
figfile(fig,S,'threshold')
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for ax,k,title in zip(axes,['forward_pool_s','peak_mib'],['Forward và pooling (giây)','Đỉnh cấp phát (MiB)']):
    g=costs[costs.forward_pool_s>0].sort_values(['seed','condition'],ascending=[True,False])
    bars=ax.bar([f'{r.seed} {r.condition}' for r in g.itertuples()],g[k],color=[colors[int(c=='full')] for c in g.condition])
    ax.bar_label(bars,fmt='%.1f',padding=3)
    ax.set(title=title,ylim=(0,g[k].max()*1.2))
figfile(fig,F,'cost')
def results(t):
    return table('Mô_hình Dữ_liệu ROC-AUC BA F1 AP',([r.model,r.condition]+[fmt(r,k) for k in ('roc_auc','balanced_accuracy','f1','ap')] for _,r in t.iterrows()))
protocol=f"""Bộ dữ liệu ngân hàng tổng hợp có {len(y):,} dòng và {y.sum():,} mẫu TP.HCM (lớp 1). SHA-256 là `{fingerprint}`. [Các phân hoạch](../final_reconstruction/split_indices.csv) phân tầng chung địa lý × churn có 48.000 train, 16.000 validation và 16.000 test mỗi seed. Loại origin_province, exit và các khóa định danh. Raw giữ tên và địa chỉ, Full mã hóa nhất quán hai trường này bằng mã 128 bit theo trường và seed, thêm nhiễu nhân Gaussian σ = 0,01 theo seed và trường cho balance, monthly_ir, credit_sco và risk_score rồi tính lại đặc trưng. Bảng mã toàn benchmark bảo toàn quan hệ bằng nhau, không học từ nhãn.

Dùng {run['checkpoint']} tại `{run['revision']}`, pretrained cục bộ không head hay pooler, đóng băng toàn bộ, eval, inference_mode, FP32 CUDA batch 16. Giữ V2 với 26 giá trị theo thứ tự, PyVi cho văn bản, không tách từ số và hex, Unigram, CLS đầu chuỗi và SEP sau từng trường. Đệm phải theo batch, tối đa 256, không cắt. First là vị trí 0 và Mean là trung bình các subword nội dung loại CLS, mọi SEP và padding trong cùng lần forward. Không chuẩn hóa L2.

Mỗi mô hình fit StandardScaler và LR riêng trên train FP64, L2, C=1, lbfgs, intercept, tol=1e−4, tối đa 1.000 vòng, random_state theo seed, không trọng số lớp. Tối đa balanced accuracy (BA) validation, hòa theo np.isclose thì ưu tiên gần 0,5 rồi nhỏ hơn. Khóa bốn mô hình và ngưỡng trước test, dự đoán dương khi p ≥ ngưỡng. Không chọn cấu hình bằng test. Xem [giao thức seed 42](../../VIDEBERTA_FROZEN_PROBE_PROTOCOL.md).

Ba seed dùng chung nguồn dữ liệu. Các cặp 42–43, 42–44 và 43–44 trùng lần lượt {', '.join(map(str,over.shared))} dòng test, với {len(set.union(*tests.values()))} dòng phân biệt trong hợp. Trung bình không trọng số và SD mẫu (mẫu số 2) mô tả độ biến thiên qua ba lần chia. Không gộp test hoặc xem ba seed là ba bộ dữ liệu độc lập."""
detail=table('Seed Probe Ngưỡng AUC BA F1 %_dương SD_p Brier Log_loss',([r.seed,r.key,f'{r.threshold:.6f}',f'{r.roc_auc:.6f}',f'{r.balanced_accuracy:.5f}',f'{r.f1:.5f}',f'{100*r.positive_rate:.2f}',f'{r.sd:.5f}',f'{r.brier:.5f}',f'{r.logloss:.5f}'] for r in v.itertuples()))
intervals=table('Seed Pooling ΔAUC CI_2,5% CI_97,5%',([r.seed,r.model,f'{r.delta_auc:+.6f}',f'{r.lower_95:+.6f}',f'{r.upper_95:+.6f}'] for r in ci.itertuples()))
nc=int(((ci.lower_95<=0)&(ci.upper_95>=0)).sum())
impact=f"""Theo từng seed và pooling, bootstrap 200 lần có hoàn lại trong từng lớp, dùng chung chỉ số test cho Full và Raw, RNG theo seed. CI phân vị 95% có điều kiện trên mô hình đã fit. Có {nc}/{len(ci)} khoảng chứa 0. Khoảng này đo ΔAUC, không kiểm định AUC riêng với 0,5 hay chứng minh tương đương. Seed thay đồng thời phân hoạch, mã và nhiễu. Chưa thể tách riêng tác động từng cơ chế."""
high=v.loc[v.f1.idxmax()]
low=v.loc[v.positive_rate.idxmin()]
prior=base.query("baseline=='train_prior'").set_index('seed')
pos=base.query("baseline=='always_positive'").set_index('seed')
explain=f"""**Đầu ra và ngưỡng.** SD xác suất test từ {v.sd.min():.5f} đến {v.sd.max():.5f}, tối thiểu {v.distinct.min()} xác suất phân biệt trên 16.000 dòng. Mỗi ma trận có ít nhất {stats.distinct_vectors.min()} vector phân biệt. Không thấy đầu ra xác suất hằng. Tỷ lệ dự đoán dương thấp nhất là {low.positive_rate:.2%} ({low.key}, seed {low.seed}). Ở đầu kia, F1 cao nhất đạt {high.f1:.5f} ({high.key}, seed {high.seed}). Ngưỡng {high.threshold:.6f} cho {high.tp+high.fp}/16.000 dự đoán dương, chỉ nhận ra {high.tn}/{high.tn+high.fp} mẫu âm. BA là {high.balanced_accuracy:.5f}. Quy tắc luôn dương cùng seed đã đạt F1 {pos.loc[high.seed,'f1']:.5f} với BA 0,5. Khi hai lớp có điểm số chồng lấn, ngưỡng có thể đẩy quyết định về một lớp dù xác suất vẫn biến thiên.

**Hai mốc tham chiếu.** Dùng p bằng tỷ lệ dương train và p = 1 với ngưỡng cố định 0,5. Cả hai đều dự đoán dương trên toàn bộ test ở các seed này. Xác suất khác nhau nên Brier và log loss khác nhau (log loss của p = 1 dùng clipping của sklearn). Có {(v.brier>v.seed.map(prior.brier)).sum()}/12 probe có Brier cao hơn mốc tỷ lệ train và {(v.logloss>v.seed.map(prior.logloss)).sum()}/12 có log loss cao hơn. Hai hàm mất mát càng thấp càng tốt."""
costtable=table('Seed Dữ_liệu Forward_s Peak_MiB Reserved_MiB LR_First_s LR_Mean_s',([r.seed,r.condition]+[f'{x:.2f}' if x else '—' for x in [r.forward_pool_s,r.peak_mib,r.reserved_mib,r.first_lr_s,r.mean_lr_s]] for r in costs.itertuples()))
costnote=f"""Trên {run['gpu']}, forward gồm pooling cho cả hai biểu diễn, tổng {costs.forward_pool_s.sum()/60:.2f} phút cho các lần trích xuất gốc. Tổng fit scaler và LR là {(costs.first_lr_s+costs.mean_lr_s).sum():.2f} giây. Dấu gạch chỉ Raw dùng lại, không tính thêm forward. Đỉnh cấp phát và dự trữ theo PyTorch. Các số này loại thời gian chờ, kiểm toán, đọc tệp và mã hóa V2. Tokenization Full seed 43/44 được ghi riêng. Không suy ra tốc độ tương đối giữa các kiến trúc từ các phép đo khác thời điểm."""
audit=f"""Đọc lại seed 42 đã kiểm toán, không fit hay chấm lại. Với 43 và 44, [chuẩn bị](../../vi_inputs.py) đối chiếu toàn bộ giá trị Raw, ID và offset theo row_index với bộ ID V2 seed 42, xác minh revision, checksum của backbone, cấu hình và 40 tệp Raw mỗi seed. Raw chỉ biến đổi theo từng dòng, không cần nhãn, phân hoạch hoặc tham số fit toàn bộ mẫu. Sao chép khối đã xác minh. Full được tạo và forward riêng. Cảnh báo regex Mistral đã được [kiểm tra khi tích hợp](../../VIDEBERTA_TECHNICAL_VALIDATION.md), ID tiếp tục được so với tokenizer.json gốc.

[Kiểm tra alignment](../../vi_series_alignment.py) tính lại 16 dòng đầu mỗi khối, 1.280 vector mỗi seed, sai lệch tuyệt đối lớn nhất {max(r['max_error'] for r in checks):.3g}. Đây là lấy mẫu. [Kiểm toán](../../vi_series_audit.py) xác minh hash trước/sau, nhãn, phân hoạch, thống kê scaler train, hội tụ ({v.iterations.min()}–{v.iterations.max()} vòng), xác suất validation/test, ngưỡng, chỉ số và CI. Thống kê phân tán toàn bộ ma trận chỉ dùng mô tả. Không phát hiện rò rỉ nhãn hoặc fit scaler ngoài train qua các kiểm tra này."""
first=summary.loc[summary.model.str.startswith('Vi-')]
headline=f"""Trên ba phân hoạch, ROC-AUC test của 12 probe ViDeBERTa nằm trong khoảng {v.roc_auc.min():.5f}–{v.roc_auc.max():.5f}. Trung bình của bốn cấu hình nằm trong khoảng {first.roc_auc_mean.min():.5f}–{first.roc_auc_mean.max():.5f}. Khả năng xếp hạng gần mức ngẫu nhiên trong thiết kế này."""
md(S,'VIDEBERTA_FROZEN_PROBE_THREE_SEED_REPORT',f"""# ViDeBERTa đóng băng • Ba seed và 12 mô hình tuyến tính

{headline}

## Thiết kế và phạm vi hậu nghiệm

{protocol}

## Kết quả test

{detail}

{results(first)}

[Chỉ số validation và test](metrics.csv) có cả confusion matrix, precision, recall, accuracy, AP và PR-AUC hình thang. [Trung bình và SD mẫu](test_summary.csv) bao gồm cả ngưỡng. Xem thêm [hai baseline](baselines.csv) và [thống kê embedding](embedding_stats.csv).

![Quyết định tại ngưỡng validation](threshold.png)

{explain}

## Tác động Full trừ Raw

{intervals}

{impact}

![Khoảng bất định theo seed](paired.png)

## Tài nguyên và kiểm toán

{costtable}

{costnote}

{audit}

[Audit](audit.csv) · [Mean và SD của ΔAUC](delta_summary.csv) · [So sánh đầy đủ](../videberta_research_final/VIDEBERTA_COMPLETE_RESEARCH_REPORT.md)
""")
diag=read(R/'videberta_final_diagnostics_42/comparison_BGH.csv')
da=js(R/'videberta_final_diagnostics_42/audit.json')
assert da['verified'] and da['passed']==0
diagt=table('Nhánh Điều_kiện Đúng_tối_đa Đúng_cuối Loss_cuối',([r.config,r.condition,round(r.max_acc*16),round(r.final_acc*16),f'{r.final_loss:.6f}'] for r in diag.itertuples()))
pivot=main.pivot(index=['seed','condition'],columns='model',values='roc_auc')
npho=sum((pivot['Pho-'+k]>pivot['Vi-'+k]).sum() for k in ('First','Mean'))
ntab=(pivot[['LR','HGB']].min(axis=1)>pivot[['Pho-First','Pho-Mean','Vi-First','Vi-Mean']].max(axis=1)).sum()
md(F,'VIDEBERTA_COMPLETE_RESEARCH_REPORT',f"""# ViDeBERTa và khả năng suy luận địa lý từ dữ liệu ngân hàng tổng hợp

{headline} **Đóng nhánh fine-tuning.** Nghiên cứu mở rộng sau khi đã quan sát kết quả trước đây. Các con số dưới đây thuộc phần tái dựng và mở rộng của đồ án.

## 1. Vì sao chọn ViDeBERTa

Tên và địa chỉ có nội dung tiếng Việt, nhưng dữ liệu còn gồm số, ngày và mã ngẫu nhiên. ViDeBERTa cho phép kiểm tra liệu cách tách từ PyVi và biểu diễn của một encoder tiếng Việt khác PhoBERT có giúp LR phân biệt TP.HCM với các tỉnh khác. Câu hỏi thứ hai là tín hiệu còn lại sau khi bảo vệ từng trường. Churn chỉ tham gia phân tầng.

## 2. Tích hợp và phương pháp

[Kiểm chứng kỹ thuật](../../VIDEBERTA_TECHNICAL_VALIDATION.md) xác định bản Base bằng cấu hình và trọng số thực, đối chiếu hash, từ vựng 128.000, các marker, attention mask và kết quả mã hóa. PhoBERT dùng Underthesea và tokenizer riêng. Số subword mỗi trường có thể làm thay đổi trọng số tương đối trong Mean.

{protocol}

## 3. Quyết định về fine-tuning

Sau [kiểm tra ổn định](../../VIDEBERTA_TRAINING_STABILITY_REPORT.md), phép thử cuối chỉ dùng 16 dòng train cân bằng. B dùng LR 1e−5 cho cả hai khối, G tăng LR head lên 1e−4, H giữ LR head đó và hạ LR backbone xuống 5e−6. Mỗi lượt G/H chạy đủ 120 bước. B được đọc từ đợt trước.

{diagt}

[Kiểm toán diagnostics](../videberta_final_diagnostics_42/audit.json) xác nhận {da['new_updates']} cập nhật mới. Không lượt nào đạt 16/16 dù chỉ một mốc, trong khi tiêu chí yêu cầu duy trì ở cả năm mốc cuối cùng và loss giảm ít nhất 30%. Cả hai khối đều thay đổi. G Raw giảm độ lệch chuẩn xác suất cuối xuống {diag.query("config=='G' and condition=='raw'").final_sd.iloc[0]:.6f}. Tăng LR head chưa khắc phục tình trạng này. Dừng trước medium và fine-tuning chính thức. Không dùng kết quả trên 16 dòng để ước lượng khả năng tổng quát hóa. [Chẩn đoán chi tiết](../../VIDEBERTA_FINAL_DIAGNOSTICS_REPORT.md).

## 4. Đối chứng trên cùng ba phân hoạch

Trung bình ± SD mẫu. LR và HGB dùng bảng tái dựng. Pho và Vi lần lượt chỉ PhoBERT và ViDeBERTa đóng băng.

{results(summary)}

![So sánh ROC-AUC](comparison.png)

Cả hai mô hình bảng vượt mọi probe đóng băng về AUC ở {ntab}/6 tổ hợp seed và điều kiện. PhoBERT vượt ViDeBERTa trong {npho}/12 cặp cùng pooling. Đây là so sánh mô tả. [Từng lượt](comparison.csv) và [mọi chỉ số tổng hợp](summary.csv).

## 5. ViDeBERTa theo seed và ảnh hưởng của ngưỡng

{detail}

{explain}

![Tỷ lệ dương, F1 và BA](../videberta_frozen_probe_summary/threshold.png)

## 6. Tín hiệu còn lại sau bảo vệ

{intervals}

{impact} Mô hình xếp hạng yếu ở cả Raw và Full khó phát hiện thay đổi nhỏ. LR và HGB vẫn khai thác được một phần tín hiệu ở Full. Không dùng kết quả gần ngẫu nhiên của một encoder để kết luận dữ liệu an toàn.

## 7. Chi phí và độ tin cậy

{costtable}

{costnote}

![Tài nguyên cho mỗi lần trích xuất](cost.png)

{audit}

[Hồ sơ Frozen Probe](../videberta_frozen_probe_summary/VIDEBERTA_FROZEN_PROBE_THREE_SEED_REPORT.md) · [SHA-256 nguồn](source_hashes.csv) · [Giao nhau test](test_overlap.csv)

## 8. Đóng góp và giới hạn

Đồ án bổ sung phép thử có đối chứng cho hướng Transformer của FJCAI2027, phân biệt thất bại ghi nhớ train với tín hiệu yếu khi đóng băng, và cho thấy vì sao cần đọc F1 cùng tỷ lệ dương, BA và chất lượng xác suất. Việc lưu ID, embedding, ngưỡng và xác suất giúp kiểm tra lại từng bước. Không có đối chứng backbone ngẫu nhiên. Khác biệt kiến trúc, tokenizer và dữ liệu tiền huấn luyện đi cùng nhau. Dữ liệu tổng hợp, test đã xem, số lần chia ít và bootstrap hữu hạn giới hạn khả năng suy rộng. Chưa đo tái định danh hay riêng tư vi sai. [Giao thức hậu nghiệm](../../TRANSFORMER_COMPARISON_PROTOCOL.md) chỉ đề xuất hai kiến trúc tiếp theo.

## Phụ lục riêng • PhoBERT fine-tuning toàn mô hình

{results(extra)}

[Số liệu theo seed](phobert_finetune.csv) · [Báo cáo PhoBERT gốc](../phobert_research_final/PHOBERT_COMPLETE_RESEARCH_REPORT.md). Khác biệt về đầu phân loại và tối ưu hóa hạn chế suy luận nhân quả.
""")
print(summary[['model','condition','roc_auc_mean','roc_auc_std']].round(6).to_string(index=False))
print(headline, nc, high.key, high.seed,ntab,npho)

