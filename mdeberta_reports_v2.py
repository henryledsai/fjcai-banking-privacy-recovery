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
S=R/'mdeberta_frozen_probe_summary'
F=R/'mdeberta_research_final'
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
    d=R/f'mdeberta_frozen_probe_seed{seed}'
    run=js(d/'run.json')
    assert run['status']=='complete' and run['audit']=='passed' and run['seed']==seed
    assert run['protocol']==sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md'))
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
    locked=js(d/'locked.json')
    assert locked['serialization']==run['serialization']==js(R/'mdeberta_prepare_42/run.json')['serialization']==js(R/'mdeberta_prepare_42/locked_v2.json')['serialization']
    locks=locked['models']
    m['iterations']=m.key.map({k:r['iterations'] for k,r in locks.items()})
    assert len(m)==8 and m.iterations.lt(5000).all()
    metrics.append(m)
    z=read(d/'comparison.csv')
    assert len(z)==20 and z.seed.eq(seed).all()
    z['positive_rate']=(z.tp+z.fp)/len(te)
    allmodels.append(z)
    pairs.append(read(d/'paired_all.csv').assign(seed=seed))
    stats.append(read(d/'embedding_stats.csv').assign(seed=seed))
    co=read(d/'cost.csv').assign(seed=seed)
    co['tokenization_s']=np.nan
    for k in ['raw','full']:
        co.loc[co.condition==k,'verification_tokenization_s']=next(r['seconds'] for r in js(R/'mdeberta_prepare_42/run.json')['lengths'] if r['seed']==seed and r['condition']==k)
    co=co.drop(columns='tokenization_s')
    co['process_peak_ram_mib']=run['peak_ram_mib']
    costs.append(co)
    al=read(d/'alignment.csv')
    assert al.n.sum()==1280 and al.max_abs.max()<1e-5
    man=js(d/'manifest_v2.json')
    assert man['backbone_sha256_before']==man['backbone_sha256_after']==js(R/'mdeberta_prepare_42/model.json')['backbone']
    for key,row in man['chunks'].items():
        assert all(sha(d/f)==h for f,h in row['files'].items())
        if key.startswith('raw'):assert row['files']==js(R/'mdeberta_frozen_probe_seed42/manifest_v2.json')['chunks'][key]['files']
    checks.append(dict(seed=seed,audit=run['audit'],backbone=man['backbone_sha256_before'],alignment_n=al.n.sum(),max_error=al.max_abs.max(),chunks=len(man['chunks']),finished=run['finished'],audited=run['audited']))
    for f in sorted(d.iterdir()):
        if f.suffix in ('.json','.csv','.joblib','.npz'):trace.append(dict(path=f.as_posix(),sha256=sha(f)))
assert len({js(R/f'mdeberta_frozen_probe_seed{s}/manifest_v2.json')['chunks']['full_0']['files']['full_first_0.npy'] for s in seeds})==3
metrics=cat(metrics)
v=metrics.query("part=='test'").copy()
assert len(v)==12
z=cat(allmodels)
main=z
assert len(main)==60 and not main.duplicated(['model','seed','condition']).any()
pairs=cat(pairs)
ci=pairs[pairs.model.str.startswith('mDeBERTa-')]
assert len(ci)==6
stats=cat(stats)
costs=cat(costs)
base=pd.DataFrame(baselines)
over=pd.DataFrame([dict(a=a,b=b,shared=len(tests[a]&tests[b])) for a,b in itertools.combinations(seeds,2)])
summary=agg(main,['model','condition'])

for name,x in dict(metrics=metrics,paired=ci,embedding_stats=stats,cost=costs,baselines=base,audit=pd.DataFrame(checks),test_summary=agg(v.drop(columns='part'),['key']),embedding_summary=agg(stats,['key']),delta_summary=agg(ci[['model','seed','delta_auc']],['model']),baseline_summary=agg(base,['baseline'])).items():csv(S,name,x)
for name,x in dict(comparison=main,summary=summary,test_overlap=over,paired_main=pairs,delta_summary=agg(pairs[['model','seed','delta_auc']],['model']),source_hashes=pd.DataFrame(trace)).items():csv(F,name,x)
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
fig,ax=plt.subplots(figsize=(9,5.4),layout='constrained')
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
    color=colors[int(r.model=='mDeBERTa-Mean')]
    ax.plot([r.lower_95,r.upper_95],[i,i],color=color,lw=2)
    ax.scatter(r.delta_auc,i,color=color,s=45)
ax.axvline(0,color='gray',ls='--')
ax.set(yticks=range(6),yticklabels=[f'{r.seed}   {r.model}' for r in ci.itertuples()],xlabel='Δ ROC-AUC  (Full − Raw)',title='mDeBERTa-v3  •  Khoảng bootstrap ghép cặp 95% theo seed')
ax.invert_yaxis()
figfile(fig,S,'paired')
fig,axes=plt.subplots(1,3,figsize=(12,5),sharey=True,layout='constrained')
for a,k,title in zip(axes,['positive_rate','f1','balanced_accuracy'],['Tỷ lệ dự đoán dương','F1','Balanced accuracy']):
    a.barh(np.arange(12),v[k],color=[colors[int(x.startswith('full'))] for x in v.key],height=.6)
    a.set(xlim=(0,1.02),yticks=range(12),yticklabels=[f'{r.seed}   {r.key}' for r in v.itertuples()],title=title)
    a.axvline({'positive_rate':1,'f1':base.f1.mean(),'balanced_accuracy':.5}[k],ls=':',color='#333333')
axes[0].invert_yaxis()
fig.suptitle('mDeBERTa-v3  •  Đường chấm biểu thị trung bình của quy tắc luôn dương',weight='bold')
figfile(fig,S,'threshold')
fig,axes=plt.subplots(1,2,figsize=(12,3.6),layout='constrained')
for ax,k,title in zip(axes,['forward_pool_s','peak_mib'],['Forward và pooling (giây)','Đỉnh cấp phát (MiB)']):
    g=costs[costs.forward_pool_s>0].sort_values(['seed','condition'],ascending=[True,False])
    bars=ax.bar([f'{r.seed} {r.condition}' for r in g.itertuples()],g[k],color=[colors[int(c=='full')] for c in g.condition])
    ax.bar_label(bars,fmt='%.1f',padding=3)
    ax.set(title=title,ylim=(0,g[k].max()*1.2))
figfile(fig,F,'cost')

# Threshold sensitivity uses only validation labels, with fixed grid.
sensitivity=[]
fig,axes=plt.subplots(3,2,figsize=(11,9),layout='constrained',sharex=True)
for i,seed in enumerate(seeds):
    d=R/f'mdeberta_frozen_probe_seed{seed}'
    probs=read(d/'validation_probabilities.csv')
    for j,key in enumerate(v.key.unique()):
        g=probs[probs.key==key]
        p=g.probability.to_numpy()
        yy=g.label.to_numpy()
        for t in np.linspace(0,1,101):
            z=p>=t
            tp=z[yy==1].sum()
            sensitivity.append(dict(seed=seed,key=key,threshold=t,positive_rate=z.mean(),f1=2*tp/(yy.sum()+z.sum()),ba=(z[yy==1].mean()+1-z[yy==0].mean())/2))
        b=pd.DataFrame(sensitivity[-101:])
        for a,k in zip(axes[i],['ba','f1']):
            line=a.plot(b.threshold,b[k],label=key)[0]
            a.axvline(g.threshold.iloc[0],ls=':',lw=.9,color=line.get_color())
            a.set(title=f'{seed}  •  {k.upper()}',xlabel='Ngưỡng',ylabel='Validation')
axes[0,0].legend(fontsize=8,ncol=2)
fig.suptitle('Độ nhạy trên validation  •  Đường chấm là ngưỡng đã khóa',weight='bold')
figfile(fig,S,'sensitivity')
csv(S,'sensitivity',pd.DataFrame(sensitivity))
fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for i,(name,g) in enumerate(main.groupby('model',sort=False)):
    a=g.pivot(index='seed',columns='condition',values='roc_auc')
    for j,seed in enumerate(seeds):
        axes[0].plot(a.loc[seed,['raw','full']],[i+(j-1)*.19]*2,color='#aabbcc')
        for k,c in enumerate(['raw','full']):axes[0].scatter(a.loc[seed,c],i+(j-1)*.19,color=colors[k],s=22,label=c.title() if i==j==0 else None)
        axes[1].scatter(a.loc[seed,'full']-a.loc[seed,'raw'],i+(j-1)*.19,color=['#245684','#a5422b','#07806a'][j],label=seed if not i else None)
for ax,title in zip(axes,['ROC-AUC theo điều kiện','ΔAUC theo seed']):
    ax.set(yticks=range(10),yticklabels=main.model.unique(),title=title,ylim=(10.5,-.6))
    ax.legend(ncol=3,loc='lower right')
axes[1].axvline(0,ls=':',color='gray')
figfile(fig,F,'raw_full_delta')

def results(t):
    return table('Mô_hình Dữ_liệu ROC-AUC BA F1 AP',([r.model,r.condition]+[fmt(r,k) for k in ('roc_auc','balanced_accuracy','f1','ap')] for _,r in t.iterrows()))
protocol=f"""Bộ dữ liệu ngân hàng tổng hợp có {len(y):,} dòng và {y.sum():,} mẫu TP.HCM (lớp 1). SHA-256 là `{fingerprint}`. [Các phân hoạch](../final_reconstruction/split_indices.csv) phân tầng chung địa lý × churn có 48.000 train, 16.000 validation và 16.000 test mỗi seed. Loại origin_province, exit và các khóa định danh. Raw giữ tên và địa chỉ, Full mã hóa nhất quán hai trường này bằng mã 128 bit theo trường và seed, thêm nhiễu nhân Gaussian σ = 0,01 theo seed và trường cho balance, monthly_ir, credit_sco và risk_score rồi tính lại đặc trưng. Bảng mã toàn benchmark bảo toàn quan hệ bằng nhau, không học từ nhãn.

Dùng {run['checkpoint']} tại `{run['revision']}`, pretrained cục bộ không head hay pooler, đóng băng toàn bộ, eval, inference_mode, FP32 CUDA batch 16. Giữ V2 với 26 giá trị theo thứ tự, văn bản gốc không phân đoạn từ, SentencePiece gốc, CLS đầu chuỗi và SEP sau từng trường. Đệm phải theo batch, tối đa 256, không cắt. First là vị trí 0 và Mean là trung bình các subword nội dung loại CLS, mọi SEP và padding trong cùng lần forward. Không chuẩn hóa L2.

Mỗi mô hình fit StandardScaler và LR riêng trên train FP64, L2, C=1, lbfgs, intercept, tol=1e−4, tối đa 5.000 vòng, random_state theo seed, không trọng số lớp. Tối đa balanced accuracy (BA) validation, hòa theo np.isclose thì ưu tiên gần 0,5 rồi nhỏ hơn. Khóa bốn mô hình và ngưỡng trước test, dự đoán dương khi p ≥ ngưỡng. Không chọn cấu hình bằng test. Xem [giao thức ba seed](../../MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md).

**Ngoại lệ về hội tụ.** [Lượt ban đầu](../mdeberta_frozen_probe_seed42/attempt_1000/stderr.log) First Raw seed 42 dừng ở giới hạn 1.000 vòng trước khi có dự đoán validation hoặc test mDeBERTa. Theo phê duyệt bổ sung, [phiên bản V2](../mdeberta_prepare_42/locked_v2.json) giữ mọi lựa chọn học khác và áp dụng trần 5.000 cho cả 12 probe, không warm start. Các probe cũ giữ trần 1.000. Giữ config.json và manifest.json ban đầu ở seed 42. config_v2.json và manifest_v2.json là hồ sơ chính thức cả ba seed. Thời gian fit dưới đây chỉ tính các lần hội tụ.

Ba seed dùng chung nguồn dữ liệu. Các cặp 42–43, 42–44 và 43–44 trùng lần lượt {', '.join(map(str,over.shared))} dòng test, với {len(set.union(*tests.values()))} dòng phân biệt trong hợp. Trung bình không trọng số và SD mẫu (mẫu số 2) mô tả độ biến thiên qua ba lần chia. Không gộp test hoặc xem ba seed là ba bộ dữ liệu độc lập."""
detail=table('Seed Probe Ngưỡng AUC BA F1 %_dương SD_p Brier Log_loss',([r.seed,r.key,f'{r.threshold:.6f}',f'{r.roc_auc:.6f}',f'{r.balanced_accuracy:.5f}',f'{r.f1:.5f}',f'{100*r.positive_rate:.2f}',f'{r.sd:.5f}',f'{r.brier:.5f}',f'{r.logloss:.5f}'] for r in v.itertuples()))
intervals=table('Seed Pooling ΔAUC CI_2,5% CI_97,5%',([r.seed,r.model,f'{r.delta_auc:+.6f}',f'{r.lower_95:+.6f}',f'{r.upper_95:+.6f}'] for r in ci.itertuples()))
nc=int(((ci.lower_95<=0)&(ci.upper_95>=0)).sum())
impact=f"""Theo từng seed và pooling, bootstrap 200 lần có hoàn lại trong từng lớp, dùng chung chỉ số test cho Full và Raw, RNG theo seed. CI phân vị 95% có điều kiện trên mô hình đã fit. Có {nc}/{len(ci)} khoảng chứa 0. Khoảng này đo ΔAUC, không kiểm định AUC riêng với 0,5 hay chứng minh tương đương. Full có AUC thấp hơn Raw ở {int((ci.delta_auc<0).sum())}/6 cặp. Có {int((ci.upper_95<0).sum())} khoảng hoàn toàn dưới 0 và {int((ci.lower_95>0).sum())} khoảng hoàn toàn trên 0. Đây là các khoảng riêng lẻ, không hiệu chỉnh đa so sánh. Seed thay đồng thời phân hoạch, mã và nhiễu. Chưa thể tách riêng tác động từng cơ chế."""
high=v.loc[v.f1.idxmax()]
low=v.loc[v.positive_rate.idxmin()]
prior=base.query("baseline=='train_prior'").set_index('seed')
pos=base.query("baseline=='always_positive'").set_index('seed')
explain=f"""**Đầu ra và ngưỡng.** SD xác suất test từ {v.sd.min():.5f} đến {v.sd.max():.5f}, tối thiểu {v.distinct.min()} xác suất phân biệt trên 16.000 dòng. Mỗi ma trận có ít nhất {stats.distinct_vectors.min()} vector phân biệt. Không thấy đầu ra xác suất hằng. Tỷ lệ dự đoán dương thấp nhất là {low.positive_rate:.2%} ({low.key}, seed {low.seed}). F1 cao nhất đạt {high.f1:.5f} ({high.key}, seed {high.seed}). Ngưỡng {high.threshold:.6f} cho {high.tp+high.fp}/16.000 dự đoán dương, nhận ra {high.tn}/{high.tn+high.fp} mẫu âm. BA là {high.balanced_accuracy:.5f}. Quy tắc luôn dương cùng seed đã đạt F1 {pos.loc[high.seed,'f1']:.5f} với BA 0,5. Khi hai lớp có điểm số chồng lấn, ngưỡng có thể đẩy quyết định về một lớp dù xác suất vẫn biến thiên.

**Hai mốc tham chiếu.** Dùng p bằng tỷ lệ dương train và p = 1 với ngưỡng cố định 0,5. Cả hai đều dự đoán dương trên toàn bộ test ở các seed này. Xác suất khác nhau nên Brier và log loss khác nhau (log loss của p = 1 dùng clipping của sklearn). Có {(v.brier>v.seed.map(prior.brier)).sum()}/12 probe có Brier cao hơn mốc tỷ lệ train và {(v.logloss>v.seed.map(prior.logloss)).sum()}/12 có log loss cao hơn. Hai hàm mất mát càng thấp càng tốt. Trong nhóm Full, {int(((v.brier>v.seed.map(prior.brier)) & v.key.str.startswith('full')).sum())}/6 probe có Brier cao hơn dự báo theo tỷ lệ train. Không thể suy từ AUC trên 0,5 rằng xác suất đã được hiệu chuẩn tốt."""
costtable=table('Seed Dữ_liệu Forward_s Peak_MiB Reserved_MiB LR_First_s LR_Mean_s',([r.seed,r.condition]+[f'{x:.2f}' if x else '—' for x in [r.forward_pool_s,r.peak_mib,r.reserved_mib,r.first_lr_s,r.mean_lr_s]] for r in costs.itertuples()))
costnote=f"""Trên {run['gpu']}, forward gồm pooling cho cả hai biểu diễn, tổng {costs.forward_pool_s.sum()/60:.2f} phút cho các lần trích xuất gốc. Tổng fit scaler và LR là {(costs.first_lr_s+costs.mean_lr_s).sum():.2f} giây. Dấu gạch chỉ Raw dùng lại, không tính thêm forward. Đỉnh cấp phát và dự trữ theo PyTorch. Các số này loại thời gian chờ, kiểm toán, đọc tệp và mã hóa V2. Thời gian mã hóa kiểm tra cả ba seed được ghi riêng. Không suy ra tốc độ tương đối giữa các kiến trúc từ các phép đo khác thời điểm."""
audit=f"""[Bước chuẩn bị](../../mdeberta_data.py) đối chiếu toàn bộ giá trị, ID và offset Raw theo row_index, kiểm tra thứ tự trường, nhãn, fingerprint và phân hoạch. Raw chỉ biến đổi theo từng dòng, không học tham số từ toàn bộ mẫu. Seed 43 và 44 dùng lại các khối Raw seed 42 sau đối chiếu checksum, cấu hình, revision, pooling và backbone. Full được tạo và forward riêng.

[Alignment](../../mdeberta_alignment_v2.py) tính lại 16 dòng đầu mỗi khối, 1.280 vector mỗi seed, sai lệch tuyệt đối lớn nhất {max(r['max_error'] for r in checks):.3g}. Đây là lấy mẫu. [Kiểm toán](../../mdeberta_audit_v2.py) xác minh hash trước/sau, nhãn, phân hoạch, thống kê scaler train, hội tụ ({v.iterations.min()}–{v.iterations.max()} vòng), xác suất validation/test, ngưỡng, chỉ số và CI. Thống kê toàn bộ ma trận chỉ dùng mô tả. Không phát hiện rò rỉ nhãn hoặc fit scaler ngoài train qua các kiểm tra này."""

first=summary.loc[summary.model.str.startswith('mDeBERTa-')]
headline=f"""Trên ba phân hoạch, ROC-AUC test của 12 probe mDeBERTa-v3 nằm trong khoảng {v.roc_auc.min():.5f}–{v.roc_auc.max():.5f}. Trung bình của bốn cấu hình nằm trong khoảng {first.roc_auc_mean.min():.5f}–{first.roc_auc_mean.max():.5f}."""
md(S,'MDEBERTA_FROZEN_PROBE_THREE_SEED_REPORT',f"""# mDeBERTa-v3 đóng băng • Ba seed và 12 mô hình tuyến tính

{headline}

## Thiết kế và phạm vi hậu nghiệm

{protocol}

## Kết quả test

{detail}

{results(first)}

[Chỉ số validation và test](metrics.csv) có cả confusion matrix, precision, recall, accuracy, AP và PR-AUC hình thang. [Trung bình và SD mẫu](test_summary.csv) bao gồm cả ngưỡng. Xem thêm [hai baseline](baselines.csv) và [thống kê embedding](embedding_stats.csv).

![Quyết định tại ngưỡng validation](threshold.png)

{explain}

![Độ nhạy trên validation](sensitivity.png)

[101 ngưỡng trên validation](sensitivity.csv) chỉ mô tả độ nhạy, không chọn lại ngưỡng. [Độ phân tán](embedding_summary.csv) và [thời gian, bộ nhớ](cost.csv).

## Tác động Full trừ Raw

{intervals}

{impact}

![Khoảng bất định theo seed](paired.png)

## Tài nguyên và kiểm toán

{costtable}

{costnote}

{audit}

[Audit](audit.csv) · [Mean và SD của ΔAUC](delta_summary.csv) · [So sánh đầy đủ](../mdeberta_research_final/MDEBERTA_COMPLETE_RESEARCH_REPORT.md)
""")

pivot=main.pivot(index=['seed','condition'],columns='model',values='roc_auc')
match=table('Đối_chứng Cặp_mDeBERTa-v3_cao_hơn Tổng_cặp',([name,sum((pivot['mDeBERTa-'+k]>pivot[name+'-'+k]).sum() for k in ['First','Mean']),12] for name in ['Pho','Vi','XLMR']))
pool=table('Điều_kiện Mean_trừ_First SD_mẫu',([c,f'{g.mean():+.6f}',f'{g.std():.6f}'] for c,g in (pivot['mDeBERTa-Mean']-pivot['mDeBERTa-First']).groupby(level='condition')))
changes=table('Mô_hình ΔAUC SD_mẫu',([k,f'{g.mean():+.6f}',f'{g.std():.6f}'] for k,g in pairs.groupby('model').delta_auc))
diag=table('Seed ROC PR Xác_suất Ma_trận Phân_tán',([seed]+[f'[{k}](../mdeberta_frozen_probe_seed{seed}/figures/{k}.png)' for k in ['roc','pr','probabilities','confusion','dispersion']] for seed in seeds))
tech=js(R/'mdeberta_prepare_42/model.json')
lengths=read(R/'mdeberta_prepare_42/lengths.csv')
best=summary.loc[summary.groupby('condition').roc_auc_mean.idxmax()]
ram=costs.process_peak_ram_mib
md(F,'MDEBERTA_COMPLETE_RESEARCH_REPORT',f"""# mDeBERTa-v3 Base • Suy luận địa lý từ dữ liệu ngân hàng tổng hợp

{headline} Trong mười phương pháp, {' và '.join(f"{r.model} ({r.condition}, {r.roc_auc_mean:.5f})" for r in best.itertuples())} có AUC trung bình cao nhất theo điều kiện. Đây là phần mở rộng khám phá hậu nghiệm của đồ án. Thiết kế chung được đề xuất sau khi xem PhoBERT và ViDeBERTa, nhánh này tiếp nối XLM-R, giao thức mDeBERTa-v3 đã khóa trước lần fit đầu tiên.

## 1. Lý do chọn mDeBERTa-v3 và tích hợp

Dữ liệu kết hợp tên, địa chỉ tiếng Việt, ngày, số và mã giả danh. Encoder đa ngôn ngữ cho phép đánh giá cách biểu diễn nguyên văn khi bỏ bước tách từ riêng của PhoBERT và ViDeBERTa. [Kiểm chứng kỹ thuật](../../MDEBERTA_TECHNICAL_VALIDATION.md) ghi nguồn MIT theo model card, revision, kiểm tra trọng số, smoke và chi phí. mDeBERTa-v3 Base có 12 tầng, 12 đầu attention, 768 chiều ẩn, từ vựng {js(R/'mdeberta_prepare_42/run.json')['vocab']:,} mục SentencePiece và {tech['parameters']:,} tham số backbone. Độ dài tối đa quan sát là {lengths.maximum.max()} token, không cắt, không UNK hay va chạm trong từng trường.

{protocol}

## 2. Mười phương pháp trên cùng dòng

Trung bình ± SD mẫu của ROC-AUC, BA, F1 và AP. LR và HGB dùng trực tiếp dữ liệu bảng. Pho, Vi, XLMR và mDeBERTa lần lượt là PhoBERT, ViDeBERTa, XLM-R và mDeBERTa-v3 đóng băng.

{results(summary)}

![So sánh ROC-AUC](comparison.png)

[60 tổ hợp](comparison.csv) · [Thống kê mọi chỉ số](summary.csv) · [Trùng lặp test](test_overlap.csv)

## 3. Hai cách pooling

{detail}

{pool}

Hai mô hình bảng có AUC cao hơn cả hai pooling mDeBERTa-v3 trong {int((pivot[['LR','HGB']].min(axis=1)>pivot[['mDeBERTa-First','mDeBERTa-Mean']].max(axis=1)).sum())}/6 tổ hợp. mDeBERTa-v3 có SD mẫu AUC từ {first.roc_auc_std.min():.5f} đến {first.roc_auc_std.max():.5f}. Khả năng xếp hạng và chất lượng xác suất cần được đọc riêng.

First dùng vector đầu chuỗi đã tiếp nhận ngữ cảnh. Mean gán trọng số theo số subword, nên một trường mã hex có thể chiếm nhiều trọng số hơn trường ngắn. Chênh lệch trên là mô tả theo cặp, không chứng minh nguyên nhân hay dùng để chọn pooling.

{match}

## 4. Raw và Full

{changes}

![Raw và Full theo từng seed](raw_full_delta.png)

{intervals}

{impact}

![CI của mDeBERTa-v3](../mdeberta_frozen_probe_summary/paired.png)

[30 khoảng ghép cặp](paired_main.csv). AUC cao hơn 0,5 về mặt số học chỉ mô tả khả năng xếp hạng đã quan sát. Một probe yếu có thể bỏ sót tín hiệu mà mô hình khác khai thác được. Không suy ra bảo đảm riêng tư.

## 5. Chất lượng xác suất

{explain}

![Ngưỡng và quyết định](../mdeberta_frozen_probe_summary/threshold.png)

![Độ nhạy BA và F1 trên validation](../mdeberta_frozen_probe_summary/sensitivity.png)

{diag}

## 6. Tài nguyên và kiểm toán

{costtable}

{costnote} Đỉnh working set tiến trình trích xuất và fit từ {ram.min():.1f} đến {ram.max():.1f} MiB theo Windows, gồm cả vùng ánh xạ tệp. [Chi phí chi tiết](../mdeberta_frozen_probe_summary/cost.csv).

![Chi phí trích xuất](cost.png)

{audit}

[Báo cáo chi tiết](../mdeberta_frozen_probe_summary/MDEBERTA_FROZEN_PROBE_THREE_SEED_REPORT.md) · [Hash tệp nguồn](source_hashes.csv)

## 7. Phạm vi và hướng tiếp theo

Kết quả đo khả năng suy luận TP.HCM của các phương pháp đã thử trên một benchmark tổng hợp. Không đo khả năng tái định danh, bảo vệ riêng tư vi sai hay hiệu quả trên dữ liệu thật. Ngôn ngữ tiền huấn luyện, độ dài chuỗi, cách phân đoạn, số tham số và tokenizer thay đổi đồng thời. BA phụ thuộc ngưỡng, còn ROC-AUC không phản ánh hiệu chuẩn. SD ba seed mô tả biến thiên quan sát, không phải sai số chuẩn từ ba quần thể.

Đã hoàn tất bốn encoder. [Báo cáo đối chiếu](../transformer_comparison_final/TRANSFORMER_COMPARISON_FINAL_REPORT.md) tổng hợp 60 tổ hợp. Cần dữ liệu chưa quan sát để kiểm định xác nhận.
""")
print(summary[['model','condition','roc_auc_mean','roc_auc_std']].round(6).to_string(index=False))
print(headline,nc,match,pool)
