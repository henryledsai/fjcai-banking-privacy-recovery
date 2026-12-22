"""Aggregate scored runs; no fitting, no threshold selection."""
import pandas as pd,numpy as np,json,io,hashlib,itertools
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from sklearn.metrics import roc_curve,precision_recall_curve,roc_auc_score
from evaluation import paired_auc_interval
R=Path('runs')
F=R/'transformer_comparison_final'
D=R/'mdeberta_research_final'
S=R/'mdeberta_frozen_probe_summary'
X=R/'xlmr_research_final'
def read(f):return pd.read_csv(f,float_precision='round_trip')
def js(f):return json.loads(f.read_bytes())
def save(name,b):
    f=F/name
    if f.exists():assert f.read_bytes()==b,name
    else:
        with f.open('xb') as fp:fp.write(b)
def csv(name,x):
    assert not x.isna().any().any(),name
    save(name+'.csv',x.to_csv(index=False).encode())
def image(name):
    buf=io.BytesIO()
    plt.savefig(buf,dpi=300,format='png')
    plt.close()
    buf.seek(0)
    with Image.open(buf) as im:
        assert abs(im.info['dpi'][0]-300)<.1
        im.verify()
    save(name+'.png',buf.getvalue())
def table(cols,rows):
    def line(a):return '| '+' | '.join(map(str,a))+' |'
    return '\n'.join([line(cols.split()),line(['---']*len(cols.split()))]+[line(a) for a in rows])
families=dict(Pho='phobert',Vi='videberta',XLMR='xlmr',mDeBERTa='mdeberta')
names=['LR','HGB']+[f'{k}-{p}' for k in families for p in ['First','Mean']]
seeds=[42,43,44]
conds=['raw','full']
main=read(D/'comparison.csv')
pairs=read(D/'paired_main.csv')
audit=[]
for frame,prior,keys,levels in [(main,read(X/'comparison.csv'),['model','seed','condition'],[names,seeds,conds]),(pairs,read(X/'paired_main.csv'),['model','seed'],[names,seeds])]:
    assert set(frame[keys].itertuples(index=False,name=None))==set(itertools.product(*levels))
    assert not frame.duplicated(keys).any() and not frame.isna().any().any()
    assert np.isfinite(frame.select_dtypes('number')).all().all()
    a=frame[frame.model.isin(names[:8])].set_index(keys).sort_index()
    b=prior.set_index(keys).sort_index()
    pd.testing.assert_frame_equal(a,b,check_like=True,rtol=0,atol=1e-12)
    audit.append(dict(check='previous_'+str(len(b)),count=len(b),max_error=(a-b).abs().max().max(),status='passed'))
assert (main[['tn','fp','fn','tp']].sum(axis=1)==16000).all()
np.testing.assert_allclose(main.positive_rate,(main.tp+main.fp)/16000,rtol=0,atol=1e-12)
q=main.pivot(index=['model','seed'],columns='condition',values='roc_auc')
np.testing.assert_allclose((q.full-q.raw).sort_index(),pairs.set_index(['model','seed']).delta_auc.sort_index(),rtol=0,atol=1e-12)
summary=main.drop(columns='seed').groupby(['model','condition']).agg(['mean','std']).unstack()
summary.columns=['_'.join([c,k,f]) for k,f,c in summary.columns]
delta=pairs.groupby('model').delta_auc.agg(['mean','std']).add_prefix('delta_auc_')
summary=summary.join(delta).loc[names].reset_index()
base=read(R/'final_reconstruction/test_probabilities.csv.gz').query("task=='geography' and fit_condition in ['raw','full']")
split=read(R/'final_reconstruction/split_indices.csv')
pred={};labels={};cost=[];sens=[];score_error=[];ci_error=[]
for seed in seeds:
    te=split.query("seed==@seed and partition=='test'").row_index.to_numpy()
    sources={}
    for family,ident in families.items():
        d=R/f'{ident}_frozen_probe_seed{seed}'
        sources[family]=read(d/'test_probabilities.csv')
        cost.append(read(d/'cost.csv')[['condition','forward_pool_s','peak_mib','reserved_mib','first_lr_s','mean_lr_s']].assign(seed=seed,family=family))
        val=read(d/'validation_probabilities.csv')
        for k,g in val.groupby('key'):
            p=g.probability.to_numpy()
            y=g.label.to_numpy()
            for t in np.linspace(0,1,101):
                z=p>=t
                tp=z[y==1].sum()
                sens.append(dict(seed=seed,model=family+'-'+k.split('_')[1].title(),condition=k.split('_')[0],threshold=t,ba=(z[y==1].mean()+1-z[y==0].mean())/2,f1=2*tp/(y.sum()+z.sum())))
    for m in names:
        for c in conds:
            if m in names[:2]:g=base.query('model==@m and seed==@seed and fit_condition==@c')
            else:
                family,pool=m.split('-')
                frame=sources[family]
                g=frame[frame.key==c+'_'+pool.lower()]
            assert len(g)==len(te)==16000 and g.row_index.is_unique
            g=g.set_index('row_index').loc[te]
            y=g.label.to_numpy()
            assert np.array_equal(labels.setdefault(seed,y),y)
            p=pred[seed,m,c]=g.probability.to_numpy()
            score_error.append(abs(roc_auc_score(y,p)-main.query('model==@m and seed==@seed and condition==@c').roc_auc.item()))
        values=paired_auc_interval(y,pred[seed,m,'raw'],pred[seed,m,'full'],seed,200)
        rec=pairs.query('model==@m and seed==@seed').iloc[0]
        ci_error.append(max(abs(rec[k]-v) for k,v in values.items()))
assert max(score_error+ci_error)<1e-12
for k,e in [('matched_auc',score_error),('bootstrap',ci_error)]:
    audit.append(dict(check=k,count=len(e),max_error=max(e),status='passed'))
for r in read(S/'audit.csv').itertuples():
    assert r.audit=='passed'
    audit.append(dict(check=f'alignment_{r.seed}',count=r.alignment_n,max_error=r.max_error,status=r.audit))
cost=pd.concat(cost,ignore_index=True)
cost['reuse_raw']=cost.forward_pool_s.eq(0)
sens=pd.DataFrame(sens)
csv('comparison_60',main)
csv('summary_10_methods',summary)
csv('paired_intervals_30',pairs)
csv('computational_cost',cost)
csv('audit_summary',pd.DataFrame(audit))
csv('threshold_validation',sens)
print(audit,flush=True)
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlecolor':'#173551','axes.axisbelow':True})
colors=['#186880','#b34729','#6c50a1','#c07c09','#158864','#a62e64','#2659b9','#4f752a','#623a1a','#202335']
def panel(n,k,w,h,title):
    fig,a=plt.subplots(n,k,figsize=(w,h),layout='constrained',squeeze=False)
    fig.suptitle(title,fontsize=14,weight='bold',color='#183450')
    return a
for file,title in [('roc_auc_comparison','ROC-AUC test  •  Trung bình ± SD mẫu'),('raw_vs_full','Raw và Full  •  Các điểm cùng seed nối theo hàng'),('delta_auc','ΔAUC Full − Raw  •  Trung bình ± SD mẫu')]:
    a=panel(1,1,10,6,title)[0,0]
    for i,r in enumerate(summary.itertuples()):
        if file=='delta_auc':
            a.errorbar(r.delta_auc_mean,i,xerr=r.delta_auc_std,fmt='o',color=colors[0],capsize=4)
        elif file=='raw_vs_full':
            for j,seed in enumerate(seeds):
                v=q.loc[(r.model,seed)]
                a.plot([v.raw,v.full],[i+(j-1)*.22]*2,color='#a9b8c1')
                for n,c in enumerate(conds):a.scatter(v[c],i+(j-1)*.22,color=colors[n],label=c.title() if i==j==0 else None,s=23)
        else:
            for j,c in enumerate(conds):
                a.errorbar(getattr(r,c+'_roc_auc_mean'),i+(j-.5)*.28,xerr=getattr(r,c+'_roc_auc_std'),fmt='o',color=colors[j],label=c.title() if not i else None,capsize=3)
    a.set(yticks=range(10),yticklabels=names,ylim=(10,-.7),xlabel='ΔAUC' if file=='delta_auc' else 'ROC-AUC')
    a.axvline(0 if file=='delta_auc' else .5,color='gray',ls=':')
    a.grid(axis='x',alpha=.22)
    if file!='delta_auc':a.legend(ncol=2,loc='lower right')
    image(file)
axes=panel(1,3,14,6,'ΔAUC theo seed  •  Bootstrap ghép cặp 95% chưa hiệu chỉnh')
for a,seed in zip(axes.flat,seeds):
    for i,m in enumerate(names):
        r=pairs.query('seed==@seed and model==@m').iloc[0]
        color=colors[1] if r.upper_95<0 or r.lower_95>0 else colors[0]
        a.plot([r.lower_95,r.upper_95],[i,i],color=color,lw=2)
        a.scatter(r.delta_auc,i,color=color,s=32)
    a.set(yticks=range(10),yticklabels=names if seed==42 else [],title=str(seed),xlabel='Full − Raw',xlim=(pairs.lower_95.min()-.002,pairs.upper_95.max()+.002))
    a.invert_yaxis()
    a.axvline(0,color='gray',ls=':')
image('bootstrap_intervals')
for roc in [True,False]:
    title='ROC' if roc else 'Precision–Recall'
    axes=panel(2,3,15,9,title+' test  •  Mỗi ô dùng cùng 16.000 dòng cho 10 phương pháp')
    for j,seed in enumerate(seeds):
        y=labels[seed]
        for a,c in zip(axes[:,j],conds):
            for i,m in enumerate(names):
                p=pred[seed,m,c]
                if roc:u,v,_=roc_curve(y,p)
                else:v,u,_=precision_recall_curve(y,p)
                a.plot(u,v,lw=1,color=colors[i],label=m)
            if roc:a.plot([0,1],[0,1],':',color='gray')
            else:a.axhline(y.mean(),color='gray',ls=':')
            a.set(xlim=(0,1),ylim=(0,1.01),xlabel='FPR' if roc else 'Recall',ylabel='TPR' if roc else 'Precision',title=f'{seed}  •  {c.title()}')
            a.legend(fontsize=7,ncol=2,loc='lower right' if roc else 'lower left')
    image('roc_curves' if roc else 'precision_recall')
axes=panel(5,2,13,13,'Điểm test theo lớp  •  Raw (nét liền) và Full (nét đứt), ba seed vẽ riêng')
for a,m in zip(axes.flat,names):
    for seed in seeds:
        for j,c in enumerate(conds):
            for l in [0,1]:
                v=pred[seed,m,c][labels[seed]==l]
                a.hist(v,bins=np.linspace(0,1,51),weights=np.ones(len(v))/len(v),histtype='step',color=colors[l],ls=['-','--'][j],lw=1,alpha=.8,label=['Khác','TP.HCM'][l] if seed==42 and not j else None)
    a.set(title=m,xlabel='P(TP.HCM)',ylabel='Tỷ lệ theo lớp')
    a.legend(fontsize=7)
image('probabilities')
axes=panel(1,2,12,5,'Độ ổn định  •  Mỗi điểm là ROC-AUC của một seed')
for a,c in zip(axes.flat,conds):
    for i,seed in enumerate(seeds):
        g=main.query('seed==@seed and condition==@c').set_index('model').loc[names]
        a.scatter(g.roc_auc,np.arange(10)+.16*(i-1),label=seed,color=colors[i])
    a.set(yticks=range(10),yticklabels=names,ylim=(10,-.6),title=c.title(),xlabel='ROC-AUC')
    a.axvline(.5,color='gray',ls=':')
    a.legend(ncol=3,loc='lower right')
image('seed_stability')
poolrows=[]
axes=panel(1,2,12,4.6,'Ảnh hưởng của pooling  •  ΔAUC Mean − First cùng seed')
for a,c in zip(axes.flat,conds):
    g=main.query('condition==@c').pivot(index='seed',columns='model',values='roc_auc')
    for i,k in enumerate(families):
        z=g[k+'-Mean']-g[k+'-First']
        poolrows.append(dict(family=k,condition=c,mean=z.mean(),sd=z.std(),positive=int((z>0).sum())))
        for j,seed in enumerate(seeds):a.scatter(z.loc[seed],i+.13*(j-1),color=colors[j],label=seed if not i else None)
    a.set(yticks=range(4),yticklabels=list(families),title=c.title(),ylim=(3.8,-.5),xlabel='ΔAUC')
    a.axvline(0,color='gray',ls=':')
    a.legend(ncol=3,loc='lower right')
pool=pd.DataFrame(poolrows)
csv('pooling',pool)
image('pooling')
axes=panel(2,2,13,8,'Độ nhạy trên validation  •  Trung bình chỉ số theo ba seed, không chọn lại ngưỡng')
for i,k in enumerate(['ba','f1']):
    for j,c in enumerate(conds):
        a=axes[i,j]
        for n,m in enumerate(names[2:]):
            curve=sens.query('model==@m and condition==@c').groupby('threshold')[k].mean()
            a.plot(curve.index,curve,color=colors[n],label=m)
        a.set(title=c.title()+'  •  '+k.upper(),xlabel='Ngưỡng',ylabel=k.upper())
        a.legend(fontsize=7,ncol=2)
image('threshold_sensitivity')
totals=cost.groupby('family').agg(forward=('forward_pool_s','sum'),peak=('peak_mib','max'),first=('first_lr_s','sum'),mean=('mean_lr_s','sum')).loc[list(families)]
axes=panel(1,3,13,4,'Chi phí ghi nhận  •  Mỗi encoder trích xuất Raw một lần và Full ba lần')
for a,z,t in zip(axes.flat,[totals.forward/60,totals.peak,totals['first']+totals['mean']],['Forward và pooling (phút)','Đỉnh cấp phát (MiB)','Fit 12 probe (giây)']):
    bars=a.barh(z.index,z,color=colors[0],height=.6)
    a.bar_label(bars,fmt='%.1f',padding=4)
    a.set(title=t,xlim=(0,z.max()*1.25))
image('cost')
paper=read(Path('paper_reference/summary.csv')).query("task=='geography' and metric=='roc_auc_mean' and condition in ['raw','full'] and model in ['LR','HGB']")
assert len(paper)==4
pub=table('Mô_hình Điều_kiện Bảng_IV Tái_dựng',([r.model,r.condition,f'{r.published:.4f}',f"{summary.set_index('model').loc[r.model,r.condition+'_roc_auc_mean']:.5f}"] for r in paper.itertuples()))
def fmt(r,k):return f"{r[k+'_mean']:.5f} ± {r[k+'_std']:.5f}"
auc=table('Phương_pháp AUC_Raw AUC_Full ΔAUC CI_dưới_0',([r.model,fmt(r,'raw_roc_auc'),fmt(r,'full_roc_auc'),fmt(r,'delta_auc'),str(int((pairs.loc[pairs.model==r.model,'upper_95']<0).sum()))+'/3'] for _,r in summary.iterrows()))
rows60=table('Phương_pháp Seed AUC_Raw AUC_Full ΔAUC Cận_2,5% Cận_97,5% %dương_Raw %dương_Full',([m,s]+[f'{q.loc[(m,s),c]:.5f}' for c in conds]+[f'{pairs.set_index(["model","seed"]).loc[(m,s),k]:+.5f}' for k in ['delta_auc','lower_95','upper_95']]+[f"{100*main.set_index(['model','seed','condition']).loc[(m,s,c),'positive_rate']:.2f}" for c in conds] for m in names for s in seeds))
pools=table('Encoder Điều_kiện Mean−First SD Số_seed_Mean_cao_hơn',([r.family,r.condition,f'{r.mean:+.5f}',f'{r.sd:.5f}',r.positive] for r in pool.itertuples()))
costtable=table('Encoder Forward_phút Đỉnh_MiB Fit_First_s Fit_Mean_s',([k,f"{r.forward/60:.2f}",f"{r.peak:.1f}",f"{r['first']:.2f}",f"{r['mean']:.2f}"] for k,r in totals.iterrows()))
prior=read(S/'baselines.csv').query("baseline=='train_prior'").set_index('seed')
quality=table('Mô_hình Brier_Raw Brier_Full LogLoss_Raw LogLoss_Full Brier_tốt_hơn_hằng',([r.model]+[f"{r[c+'_'+k+'_mean']:.5f}" for k in ['brier','logloss'] for c in conds]+[str(int(((main.model==r.model)&(main.brier<main.seed.map(prior.brier))).sum()))+'/6'] for _,r in summary.iterrows()))
def top(c):
    r=summary.iloc[2:].sort_values(c+'_roc_auc_mean').iloc[-1]
    return f"{r.model} ({r[c+'_roc_auc_mean']:.5f})"
wide=main.pivot(index=['seed','condition'],columns='model',values='roc_auc')
winner=int((wide[names[:2]].min(axis=1)>wide[names[2:]].max(axis=1)).sum())
overlap=read(D/'test_overlap.csv')
stable=summary.melt(id_vars=['model'],value_vars=['raw_roc_auc_std','full_roc_auc_std'],value_name='sd').sort_values('sd')
def describe(r):return f"{r.model} {r.variable.split('_')[0]} ({r.sd:.5f})"
def detail(family):
    g=summary[summary.model.str.startswith(family+'-')]
    return f"{family} có AUC trung bình từ {g[['raw_roc_auc_mean','full_roc_auc_mean']].min().min():.5f} đến {g[['raw_roc_auc_mean','full_roc_auc_mean']].max().max():.5f}."
report=f"""# Suy luận thuộc tính địa lý trên dữ liệu ngân hàng tổng hợp

**So sánh cuối cùng của đồ án FJCAI 2027 • 60 tổ hợp, 30 cặp Raw và Full**

Hai mô hình bảng cùng vượt cả tám probe Transformer ở {winner}/6 tổ hợp seed và điều kiện. Trong các probe, điểm trung bình cao nhất ở Raw thuộc {top('raw')}, ở Full thuộc {top('full')}. Đây là mô tả sau khi chấm điểm, không dùng test để chọn cấu hình.

## 1. Mục tiêu, câu hỏi và mô hình đe dọa

Đồ án đánh giá khả năng suy ra một thuộc tính bị loại khỏi dữ liệu phát hành. Đối thủ giả định có dữ liệu phụ cùng phân phối và nhãn TP.HCM cho phần train và validation. Với bản ghi test chỉ có đặc trưng được phát hành, đối thủ ước lượng xác suất khách hàng thuộc TP.HCM. Họ không nhận nhãn địa lý, churn hoặc khóa định danh của mẫu test làm đặc trưng. Raw là đối chứng và Full là điều kiện có bảo vệ. Mức suy luận cao hơn biểu thị tín hiệu địa lý dễ khai thác hơn đối với lớp mô hình đang xét.

Ba câu hỏi dẫn dắt nghiên cứu. Các encoder đa ngôn ngữ và tiếng Việt có khai thác tín hiệu tốt hơn mô hình bảng không? First và Mean ảnh hưởng thế nào khi trường số và mã chiếm nhiều subword? Full thay đổi khả năng phân biệt và chất lượng xác suất đến đâu qua ba lần chia?

## 2. Dữ liệu và pipeline

Bộ tổng hợp 80.000 dòng × 26 cột có 40.148 mẫu TP.HCM. SHA-256 `{js(R/'mdeberta_prepare_42/run.json')['dataset_sha256']}`. [Phân hoạch tái dựng](../final_reconstruction/split_indices.csv) phân tầng đồng thời địa lý và churn, theo thứ tự 48.000/16.000/16.000 train, validation và test mỗi seed. Giữ nguyên [pipeline](../../protocol.py) từ xác thực dữ liệu, chính sách cột, token hóa, băm và loại khóa, nhiễu, tạo đặc trưng đến đánh giá và báo cáo.

Raw còn tên, địa chỉ. Full thay hai trường này bằng mã 128 bit nhất quán theo trường, băm khóa có tiền tố cột rồi loại khóa. Thêm nhiễu nhân Gaussian σ=0,01 theo seed và trường cho balance, monthly_ir, credit_sco và risk_score trước khi tính lại đặc trưng. Cả hai điều kiện loại origin_province, exit và khóa định danh. Ánh xạ trên toàn benchmark không dùng nhãn nhưng giữ quan hệ bằng nhau. Đối thủ vẫn có thể học các tương quan gián tiếp.

## 3. Sáu họ mô hình và cách biểu diễn

LR và HistGradientBoosting (HGB) dùng bảng và tiền xử lý của bản tái dựng. Bốn encoder nhận cùng 26 giá trị V2 theo thứ tự, không thêm tên cột. Dùng repr cho số thực, không tách từ số hay mã. CLS đầu chuỗi và SEP sau mỗi trường. Đệm phải, trần 256, không cắt. Các tokenizer khác nhau nên số subword mỗi trường có thể khác nhau.

| Họ | Xử lý văn bản | Hồ sơ |
|---|---|---|
| PhoBERT | Underthesea và PhobertTokenizer | [Giao thức](../../PHOBERT_FROZEN_PROBE_PROTOCOL.md) |
| ViDeBERTa | PyVi và DebertaV2TokenizerFast | [Giao thức](../../VIDEBERTA_FROZEN_PROBE_PROTOCOL.md) |
| XLM-R | Văn bản nguyên bản và XLMRobertaTokenizerFast | [Giao thức](../../XLMR_FROZEN_PROBE_PROTOCOL.md) |
| mDeBERTa-v3 | Văn bản nguyên bản và DebertaV2Tokenizer với SentencePiece Microsoft | [Giao thức](../../MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md) |

Ở cả bốn encoder, đóng băng backbone, eval và inference_mode, FP32 CUDA. First lấy vị trí đầu của last_hidden_state. Mean lấy trung bình mọi subword nội dung theo mask, loại CLS, SEP và padding. Không chuẩn hóa L2. Mỗi biểu diễn có StandardScaler và LR riêng chỉ fit train, FP64, L2, C=1, lbfgs, 1.000 vòng tối đa cho các probe PhoBERT, ViDeBERTa và XLM-R, 5.000 cho mDeBERTa-v3, tol=1e−4, random_state theo seed. Chọn ngưỡng tối đa BA validation, hòa theo np.isclose thì gần 0,5 rồi nhỏ hơn. Khóa trước test. Dương khi p ≥ ngưỡng. Cùng một forward cho hai pooling. Tái sử dụng Raw sau xác minh theo dòng và trích xuất Full từng seed.

**Thay đổi giới hạn hội tụ trước khi quan sát test mDeBERTa.** First Raw seed 42 dừng ở vòng 1.000 theo giao thức ban đầu. Trước khi tạo xác suất validation hoặc test cho encoder này, chủ nhiệm đồ án phê duyệt [giao thức bổ sung](../mdeberta_prepare_42/locked_v2.json) cho cả 12 probe. Tăng riêng max_iter lên 5.000, fit lại từ đầu bằng embedding đã kiểm tra, cùng solver, C và dung sai. Ba encoder trước giữ trần 1.000 và dùng lại kết quả đã lưu. Đây là khác biệt ngân sách tối ưu hóa cần ghi nhận khi so sánh. Thời gian fit chỉ tính các lượt chính thức hội tụ.

## 4. So sánh trung bình và độ ổn định

Mỗi ô AUC và ΔAUC trình bày trung bình ± SD mẫu (ddof=1) của ba seed. SD nhỏ nhất là {describe(stable.iloc[0])}, lớn nhất là {describe(stable.iloc[-1])}. SD thấp không đồng nghĩa khả năng xếp hạng tốt. [Bảng 10 phương pháp](summary_10_methods.csv) gồm các chỉ số còn lại.

{auc}

![AUC và độ lệch chuẩn](roc_auc_comparison.png)

{' '.join(detail(k) for k in families)} AUC xấp xỉ 0,5 thể hiện khả năng xếp hạng yếu trong thiết kế này. Đối chiếu theo seed giúp nhận ra khi khác biệt trung bình nhỏ hơn dao động giữa các lần chia.

![Độ ổn định](seed_stability.png)

## 5. First và Mean

{pools}

Với mDeBERTa, Mean cao hơn First trên Raw ở {int(pool.query("family=='mDeBERTa' and condition=='raw'").positive.item())}/3 seed. Ở Full, Mean cao hơn First ở {int(pool.query("family=='mDeBERTa' and condition=='full'").positive.item())}/3 seed. Như vậy, dùng một pooling duy nhất có thể che khuất thay đổi thứ tự giữa các điều kiện.

Mean phân bổ trọng số theo subword nên trường dài có thể đóng góp nhiều hơn. First phụ thuộc biểu diễn ở vị trí đầu sau attention. Độ khác nhau về tokenizer, vốn từ, tiền huấn luyện và số tham số khiến chênh lệch giữa các encoder không xác định riêng ảnh hưởng kiến trúc.

![So sánh pooling](pooling.png)

## 6. Tác động của Full

ΔAUC = AUC Full − AUC Raw. Có {int((pairs.delta_auc<0).sum())}/30 chênh lệch âm. Trong 30 khoảng, {int((pairs.upper_95<0).sum())} nằm dưới 0, {int((pairs.lower_95>0).sum())} trên 0 và {int(((pairs.lower_95<=0)&(pairs.upper_95>=0)).sum())} chứa 0. Bootstrap ghép cặp phân tầng theo lớp dùng RNG theo seed, 200 mẫu có hoàn lại, lấy phân vị 2,5% và 97,5% của hiệu trên cùng dòng. Các CI riêng lẻ có điều kiện trên mô hình đã fit, chưa hiệu chỉnh đa so sánh. Không lấy trung bình hai cận để tạo CI chung. Khoảng chứa 0 không chứng minh tương đương.

Ở mDeBERTa, ΔAUC dương cả ba seed với First nhưng âm cả ba seed với Mean. Trong sáu khoảng chỉ Mean seed 43 nằm hoàn toàn dưới 0. XLM-R có {int(((pairs.model.str.startswith('XLMR')) & (pairs.upper_95<0)).sum())}/6 khoảng dưới 0. Không có bằng chứng nhất quán cho thấy tác động bảo vệ giống nhau ở mọi đối thủ. Vì Full đồng thời thay tên, địa chỉ và bốn trường số, không quy thay đổi này cho riêng nhiễu hay token hóa. Hai mô hình bảng vẫn có khả năng xếp hạng cao nhất trên Full.

![Raw và Full](raw_vs_full.png)
![Biến thiên của hiệu](delta_auc.png)
![30 khoảng tin cậy](bootstrap_intervals.png)

## 7. Xác suất, đường cong và quyết định

{quality}

Brier là trung bình bình phương sai số xác suất. Log loss dùng log tự nhiên, phạt mạnh dự báo tự tin nhưng sai và phụ thuộc clipping ở biên. Cả hai càng thấp càng tốt, phụ thuộc tỷ lệ lớp và phản ánh cả phân biệt lẫn hiệu chuẩn. Không thể dùng riêng chúng để xác định nguyên nhân sai lệch hiệu chuẩn. Mốc xác suất hằng theo tỷ lệ train có Brier trung bình {prior.brier.mean():.6f} và log loss {prior.logloss.mean():.6f}. Quy tắc luôn dương cho BA 0,5 nhưng F1 trung bình {read(S/'baselines.csv').query("baseline=='always_positive'").f1.mean():.5f}. Vì vậy đọc F1 cùng tỷ lệ dương và ma trận nhầm lẫn. AP tính theo bậc thang, PR-AUC tích phân hình thang.

![ROC riêng từng seed](roc_curves.png)
![PR riêng từng seed](precision_recall.png)
![Xác suất từng lớp](probabilities.png)
![Độ nhạy trên validation của các probe](threshold_sensitivity.png)

## 8. Chi phí và kiểm toán

{costtable}

Chi phí tách theo [encoder và điều kiện](computational_cost.csv). Mỗi họ có một lần Raw và ba lần Full, hai pooling dùng chung forward. Dòng dùng lại ghi 0 cho lần trích xuất bổ sung. Cấp phát đỉnh theo PyTorch, fit gồm scaler và LR. Không cộng thời gian mã hóa do phạm vi đo khác nhau. Không có chi phí LR/HGB bảng cùng cách đo. Thời điểm, tải máy và độ dài chuỗi khác nhau nên các số chỉ phục vụ lập kế hoạch.

![Tài nguyên](cost.png)

[Kiểm toán](audit_summary.csv) đối chiếu 48 kết quả và 24 CI cũ, kiểm tra khóa, nhãn, thứ tự và tính lại 60 AUC cùng 30 CI từ xác suất lưu. [Báo cáo mDeBERTa-v3](../mdeberta_research_final/MDEBERTA_COMPLETE_RESEARCH_REPORT.md) mô tả alignment, checksum và kiểm tra fit. Ba cặp test 42–43, 42–44 và 43–44 có lần lượt {', '.join(map(str,overlap.shared))} dòng chung. Ba seed thay cả split, mã và nhiễu, không phải ba tập dữ liệu độc lập. Không gộp dự báo lặp làm quan sát độc lập.

## 9. Đóng góp và giới hạn

{pub}

Các số Bảng IV lấy từ [bản chép kết quả công bố](../../paper_reference/summary.csv). Cột tái dựng dùng split và quy tắc nhiễu đã phục hồi, còn chênh lệch cần giữ nguyên. Đồ án mở rộng đánh giá đối thủ sang bốn họ encoder và hai pooling với cùng đầu phân loại, lượng hóa thay đổi theo seed, kiểm tra độ nhạy của ngưỡng và đối chiếu chi phí. Các kết quả mở rộng không thuộc bảng công bố. [PhoBERT fine-tuning](../phobert_research_final/PHOBERT_COMPLETE_RESEARCH_REPORT.md), [chẩn đoán ViDeBERTa](../../VIDEBERTA_FINAL_DIAGNOSTICS_REPORT.md) và smoke chỉ là bằng chứng bổ sung, tách khỏi 60 tổ hợp.

[Giao thức chung](../../TRANSFORMER_COMPARISON_PROTOCOL.md) hình thành hậu nghiệm sau khi xem PhoBERT và ViDeBERTa. Dữ liệu tổng hợp, test được sử dụng lại, chỉ ba lần chia và 200 bootstrap mỗi cặp giới hạn độ chính xác và khả năng suy rộng. AUC thấp ở một probe không loại trừ đối thủ mạnh hơn. Kết quả không xác lập riêng tư vi sai, mức chống tái định danh hay an toàn triển khai trên ngân hàng thật. Cần nguồn dữ liệu đánh giá độc lập cho kết luận xác nhận.

## Phụ lục • 60 kết quả trên 30 cặp

{rows60}

[Toàn bộ chỉ số](comparison_60.csv) · [CI theo seed](paired_intervals_30.csv) · [Độ nhạy trên validation](threshold_validation.csv)
"""
save('TRANSFORMER_COMPARISON_FINAL_REPORT.md',report.encode())
print(auc)



