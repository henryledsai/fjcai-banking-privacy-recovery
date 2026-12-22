from b34_probe import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlepad':10,'axes.prop_cycle':plt.cycler(color=['#16587c','#cb5228','#198565','#924d91'])})
names={'balance':'Nhóm số dư','married':'Mã hôn nhân','occupation':'Nghề nghiệp'}
def export(fig,n):
    dest=N/'figures'/(n+'.png')
    fig.savefig(dest,dpi=300,bbox_inches='tight')
    plt.close(fig)
    with Image.open(dest) as im:assert round(im.info['dpi'][0])==300;im.verify()
def plot(t,m,pairs,pc):
    metric=cfg['primary'][t];title=names[t]+' · '+metric
    z=m[m.target==t];q=pairs[pairs.target==t];per=pc[pc.target==t]
    means=z.groupby(['family','pooling','condition'])[metric].mean().unstack()
    for kind in ['raw_full','delta','ci','pooling','stability','baseline']:
        fig,ax=plt.subplots(figsize=(10,8 if kind=='ci' else 5),layout='constrained')
        if kind in ['raw_full','baseline','pooling']:
            if kind=='pooling':means2=z.groupby(['family','condition','pooling'])[metric].mean().unstack()
            else:means2=means.reindex(columns=['raw','full'])
            means2.plot.barh(ax=ax)
            if kind=='baseline':
                for j,(rule,part) in enumerate(load(N/'baseline_comparison.csv').query('target==@t').groupby('baseline')):
                    ax.axvline(part.reference.mean(),ls=[':','--','-.'][j],label=rule,color=['#1a856c','#942657','#484848'][j])
                ax.legend(loc='upper left',bbox_to_anchor=(1,1))
            ax.set_xlim(0,1);ax.set_xlabel('Trung bình các seed');ax.set_ylabel('')
        elif kind=='ci':
            for i,r in enumerate(q.itertuples()):
                col='#16587c' if r.pooling=='first' else '#cb5228'
                ax.plot([r.lower,r.upper],[i,i],color=col);ax.scatter(r.delta,i,s=17,color=col)
            ax.axvline(0,ls=':',color='grey');ax.set_yticks(range(len(q)),q.family+' '+q.pooling+' '+q.seed.astype(str))
            ax.set_xlabel('Full − Raw · CI 95% từng cặp')
        elif kind=='delta':
            q.groupby(['family','pooling']).delta.mean().unstack().plot.barh(ax=ax)
            ax.axvline(0,ls=':',color='grey');ax.set_xlabel('Full − Raw trung bình');ax.set_ylabel('')
        else:
            for (family,pool),part in q.groupby(['family','pooling']):
                ax.plot(part.seed,part.delta,'o-' if pool=='first' else 's--',label=family+' '+pool)
            ax.axhline(0,color='grey',lw=.7);ax.set_xticks(seeds);ax.set_ylabel('Full − Raw');ax.legend(loc='upper left',bbox_to_anchor=(1,1))
        ax.set_title(title+' · chỉ lượt hợp lệ');export(fig,t+'_'+kind)
    if t!='balance':
        for col in ['recall','f1']:
            fig,axs=plt.subplots(1,2,figsize=(14,5),layout='constrained')
            for c,ax in zip(['raw','full'],axs):
                sub=per[per.condition==c].groupby(['family','pooling','code'])[col].mean().unstack()
                im=ax.imshow(sub,aspect='auto',vmin=0,vmax=1,cmap='Blues')
                ax.set_yticks(range(len(sub)),[' '.join(i) for i in sub.index]);ax.set_xticks(range(len(sub.columns)))
                for i,j in np.ndindex(sub.shape):
                    val=sub.iloc[i,j];ax.text(j,i,f'{val:.2f}',fontsize=7,ha='center',va='center',color='white' if val>.55 else 'black')
                ax.set_title(names[t]+' · '+col+' · '+c);ax.set_xlabel('Mã lớp')
            export(fig,t+'_'+col)
        for c in ['raw','full']:
            fig,axs=plt.subplots(2,4,figsize=(16,8),layout='constrained')
            for ax,(f,p) in zip(axs.flat,itertools.product(A,P)):
                files=[N/'confusion_matrices'/(ident(f,p,t,s,c)+'.csv') for s in seeds]
                matrices=[load(path).values[:,:-1] for path in files if path.exists()]
                if not matrices:ax.axis('off');continue
                cm=sum(matrices);r=cm/cm.sum(1,keepdims=True)
                ax.imshow(r,cmap='Blues',vmin=0,vmax=1);ax.set_title(f+' '+p)
                ax.set(xticks=range(len(r)),yticks=range(len(r)),xlabel='Dự đoán',ylabel='Thật')
                for i,j in np.ndindex(r.shape):ax.text(j,i,f'{100*r[i,j]:.0f}',fontsize=7,ha='center',va='center',color='white' if r[i,j]>.55 else 'black')
            fig.suptitle(names[t]+' · '+c+' · % hàng, cộng số đếm trên các seed giao nhau')
            export(fig,t+'_cm_'+c)
    else:
        for kind in ['roc','pr','distribution']:
            fig,axs=plt.subplots(2,4,figsize=(16,8),layout='constrained')
            for ax,(f,p) in zip(axs.flat,itertools.product(A,P)):
                for c in ['raw','full']:
                    k=(f,p,t,42,c)
                    if not proba(k,'test').exists():continue
                    y,a=get(k,'test');v=a[:,1]
                    if kind=='distribution':
                        ax.hist(v,bins=30,range=(0,1),label=c,histtype='step');ax.set(xlabel='P(1)',ylabel='Số dòng')
                    elif kind=='roc':
                        x,r,_=pilot.sm.roc_curve(y,v);ax.plot(x,r,label=c);ax.set(xlabel='FPR',ylabel='TPR')
                    else:
                        r,x,_=pilot.sm.precision_recall_curve(y,v);ax.plot(x,r,label=c);ax.set(xlabel='Recall',ylabel='Precision')
                ax.set_title(f+' '+p);ax.legend()
            fig.suptitle('Nhóm số dư · seed 42 · '+kind);export(fig,'balance_'+kind)
def fmt(x):
    if isinstance(x,float):return f'{x:.6f}'.replace('.',',')
    return str(x)
def md(header,rows):
    return '\n'.join('| '+' | '.join(map(fmt,row))+' |' for row in [header.split('|'),['---']*len(header.split('|')),*list(rows)])
def doc(f,s):Path(f).write_text(s,encoding='utf8')
def tech():
    rows=[]
    for f,t in itertools.product(A,Y):
        path=smoke_path(f,t)
        if not path.exists():continue
        r=read(path);x=r['checks']
        rows.append([f,t,x[0]['classes'],max(z['padding']['pooled'] for z in x),max(z['padding']['relative'] for z in x),max(z['repeat'] for z in x),max([str(z.get('fp64','—')) for z in x]),r['allocated']])
    doc('EXTENDED_ATTRIBUTE_B3_4_TECHNICAL_VALIDATION.md',f"""# B3.4 · Kiểm chứng kỹ thuật

{len(rows)}/12 trường hợp đạt smoke CUDA trên train seed 42 cho cả Raw và Full. 256 dòng từng schema, mỗi pooling dùng 192 dòng thử fit và 64 dòng kiểm tra xác suất, không tính điểm chính thức. Lớp và thứ tự khớp, hai đầu ra 256 × 768 hữu hạn. Kiểm tra biến đổi nguồn nhãn, mask, lặp batch và hash tham số. [Giao thức](EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md).

{md('Họ|Đích|K|Sai lệch pooled tối đa|L2 tương đối tối đa|Lặp|FP64|VRAM MiB',rows)}

Bảng ghi sai lệch lớn nhất qua Raw và Full. mDeBERTa giữ phép kiểm tra FP64 CPU, mask bất biến và L2 tương đối theo V2. Không dùng tiêu chí sai lệch tuyệt đối của toàn hidden FP32 khi thay hình dạng batch cho mDeBERTa. PhoBERT giữ Underthesea. ViDeBERTa phát cảnh báo regex như B3. Không đổi regex, kiểm tra ID với tokenizer.json. XLM-R dùng metadata gốc đã xác minh. So khớp ID không bảo đảm phù hợp ngôn ngữ.

Windows 11, RTX 3050 Laptop 4 GiB, Python 3.12.0, torch 2.8.0+cu126, transformers 4.57.3, sklearn 1.8.0. Bốn môi trường qua pip check. Không cài lại thư viện. RAM khả dụng ban đầu khoảng 4,5 GiB nên dùng khối và tách tiến trình. [18 phép đối chiếu nguồn](runs/extended_attribute_b3_4/feature_checks.csv) xác minh hai lát train + validation, train + test khớp B3.3 và thay đích không đổi ma trận. Không dùng test trong smoke. Raw chung seed trong cùng schema và họ, Full riêng. [Nhật ký smoke](runs/extended_attribute_b3_4/smoke.log).
""")
def publish():
    a=read(N/'audit.json');check(a['hashes'])
    tech()
    m=load(N/'metrics_144.csv');pairs=load(N/'paired_main_72.csv');pc=load(N/'per_class_metrics.csv')
    cost=load(N/'computational_cost.csv');gpu=load(N/'gpu_monitoring.csv');conv=load(N/'convergence.csv')
    older=load(OLD/'metrics_36.csv');diag=load(N/'serialization_diagnostics.csv')
    total=216+a['valid'];folder=N.as_posix()
    from b34_details import extras
    failed=extras(a,m,pairs)
    missing=md('Họ|Pooling|Đích|Seed|Điều kiện|Trạng thái',([r[k] for k in K]+[r['reason']] for r in failed))
    sections=[]
    for t in Y:
        if not (m.target==t).any():continue
        plot(t,m,pairs,pc)
        col=cfg['primary'][t];z=m[m.target==t];sub=pairs[pairs.target==t];r=pc[pc.target==t]
        def avg(v):return fmt(v.mean())+' ± '+fmt(v.std()) if len(v)==3 else (fmt(v.mean())+' (n='+str(len(v))+')' if len(v) else '—')
        data=[]
        for (f,p),part in z.groupby(['family','pooling']):
            q=sub[(sub.family==f)&(sub.pooling==p)]
            data.append([f,p,avg(part[part.condition=='raw'][col]),avg(part[part.condition=='full'][col]),avg(q.delta),int(((q.lower<=0)&(q.upper>=0)).sum())])
        for model,g in older[older.target==t].groupby('model'):
            w=g.pivot(index='seed',columns='condition',values=col)
            data.append([model,'B3.3',avg(w.raw),avg(w.full),avg(w.full-w.raw),'B3.3'])
        full=z[z.condition=='full'].groupby(['family','pooling'])[col].mean()
        baseline=load(OLD/'baselines.csv').query('target==@t').groupby('baseline')[col].mean()
        text=f"""## {names[t]} · {col}

{md('Họ|Pooling|Raw ± SD|Full ± SD|Δ ± SD|CI chứa 0',data)}

Trên Full, trung bình các cấu hình nằm từ {fmt(full.min())} đến {fmt(full.max())}. Đối chứng đa số {fmt(baseline.majority)}, prior {fmt(baseline.train_prior)}, rút theo prior {fmt(baseline.random_train_prior)}. Có {int(z.collapse.sum())}/{len(z)} lượt chỉ dự đoán một lớp và {int((z.missing_predictions>0).sum())} lượt bỏ qua ít nhất một lớp. Trong {len(sub)} cặp, {(sub.delta<0).sum()} hiệu âm và {(sub.delta>0).sum()} hiệu dương. Đối chiếu LR và HGB trên cùng dòng, khác cách biểu diễn. Khoảng của hiệu không kiểm định chênh lệch giữa hai họ.

![So sánh]({folder}/figures/{t}_raw_full.png)

![Khoảng]({folder}/figures/{t}_ci.png)
"""
        if t!='balance':
            text+=f"""
{md('Lớp|Nhãn|Recall TB|F1 TB|AUC OvR TB|Lượt không chọn',([i,g.label.iloc[0],g.recall.mean(),g.f1.mean(),g.auc_ovr.mean(),int((g.predicted==0).sum())] for i,g in r.groupby('code')))}

OvR macro trung bình {fmt(z.auc_ovr_macro.mean())}. Xác suất có thể xếp hạng được một lớp dù argmax thiên về lớp khác. Chỉ số lớp là trung bình mô tả tất cả lượt hợp lệ. """
            text+=('Mã 1 chiếm khoảng 67% mẫu test. Đọc recall thiểu số cùng Macro F1, không gán nghĩa xã hội hoặc suy ra an toàn từ dự đoán đa số.' if t=='married' else 'Giữ cả 10 nhóm nghề. Rủi ro khác nhau theo nghề, không diễn giải AUC OvR như tỷ lệ đoán đúng.')
        else:text+=f"""BA Full trung bình {fmt(z[z.condition=='full'].balanced_accuracy.mean())}. AUC đo thứ hạng nhóm so với mốc train, không phải tỷ lệ khôi phục số dư. monthly_ir vẫn là proxy. Không đánh giá trực tiếp nhiễu trên số dư đã loại."""
        sections.append(text)
    agg=cost.groupby('family')[['serialization_s','forward_s','fit_s']].sum()
    fig,ax=plt.subplots(figsize=(9,5),layout='constrained');(agg/60).plot.barh(stacked=True,ax=ax);ax.set_xlabel('Phút');export(fig,'cost')
    fig,axs=plt.subplots(2,1,figsize=(11,6),layout='constrained')
    x=pd.to_datetime(gpu.utc,utc=True);hours=(x-x.iloc[0]).dt.total_seconds()/3600
    for ax,col,label in zip(axs,['used_mib','temperature'],['VRAM hệ thống (MiB)','Nhiệt độ GPU (°C)']):
        ax.plot(hours,gpu[col]);ax.set_ylabel(label);ax.set_xlabel('Giờ từ lần đo đầu')
    export(fig,'gpu_runtime')
    elapsed=(time.time()-read(N/'clock.json')['epoch'])/3600
    doc('EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md',f"""# B3.4 · Suy luận ba thuộc tính bằng encoder đóng băng

**{a['valid']}/144 probe đạt kiểm toán, {total}/360 tổ hợp chính.** Giữ riêng 12 đối chứng monthly_ir. [Giao thức](EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md) · [Kiểm chứng](EXTENDED_ATTRIBUTE_B3_4_TECHNICAL_VALIDATION.md) · [Kiểm toán](EXTENDED_ATTRIBUTE_B3_4_AUDIT_REPORT.md).

## Độ phủ

Có {len(failed)} lượt chưa được công nhận. Các lượt không hội tụ được giữ riêng, không chấm test, không đổi giới hạn vòng lặp hoặc dùng điểm thay thế. [Bằng chứng]({folder}/failed_probes.csv) · [Độ phủ]({folder}/coverage.csv) · [Cặp hợp lệ]({folder}/pair_coverage.csv). Tên metrics_144 và paired_main_72 chỉ quy mô dự kiến. Các ô ghi n là mô tả trên số seed thực có. Chỉ tính hiệu khi cả hai điều kiện cùng seed hợp lệ. Không so trung bình hai vế khác seed để suy ra hiệu. Hình biểu diễn trung bình trên lượt có sẵn, ô trống là thiếu dữ liệu.

{missing}

Từng bảng dùng trung bình ± SD mẫu ba seed và hiệu Full − Raw. Mỗi cặp giữ nguyên dòng, nhãn và lớp. Không xếp hạng các đích dùng thước đo khác nhau. Dữ liệu tổng hợp, bên nhận biết hai ứng viên còn lại. Trần hội tụ riêng của mDeBERTa và khác biệt tokenizer giới hạn so sánh kiến trúc.

"""+'\n\n'.join(sections)+f"""

## Nhận định theo từng tác vụ

- Mã hôn nhân có 42 lượt hợp lệ. Không lượt nào chỉ dự đoán một lớp nhưng trung bình 99,855% quyết định là mã 1. Có 28 lượt không chọn đủ bốn mã. Recall trung bình các mã 0, 2, 3 đều dưới 0,14%. Điểm gần mức LR/HGB và thấp hơn đối chứng rút theo prior. ViDeBERTa Mean thiếu cả ba Raw nên không có hiệu ghép cặp.
- Nghề nghiệp có 44 lượt hợp lệ. Với PhoBERT, XLM-R Mean và mDeBERTa, Full giảm Macro F1 so với Raw trên các cấu hình đủ seed, trong khi LR/HGB bảng có hiệu trung bình dương nhỏ. XLM-R Mean đạt 0,341342 Raw và 0,259832 Full. mDeBERTa Mean giữ 0,274321 Full, vẫn vượt đối chứng ngẫu nhiên 0,099219. ViDeBERTa Full xấp xỉ ngẫu nhiên. Không suy ra cơ chế từ cảnh báo tokenizer. Cả ba Raw của XLM-R First không hội tụ.
- Nhóm số dư đủ 48 lượt. Cả tám cấu hình có hiệu trung bình âm. PhoBERT First chỉ giảm khoảng 0,0004. ViDeBERTa First giảm khoảng 0,1762, Mean giảm 0,1610. Sáu cấu hình ngoài ViDeBERTa vẫn đạt AUC Full từ 0,8643 đến 0,8699, thấp hơn LR/HGB nhưng cao hơn prior 0,5. Tín hiệu còn lại đáng kể trong giả định công bố đã khóa.
- Mean cho điểm Full nghề cao hơn First ở PhoBERT, XLM-R và mDeBERTa. Với số dư, chiều thay đổi giữa hai pooling khác nhau theo backbone. Không chọn lại pooling sau khi xem test.

## Chi phí và giới hạn

{md('Họ|Mã hóa giây|Forward giây|Fit giây',([f,*vals] for f,vals in agg.iterrows()))}

Từ lúc mở runner đến lúc lập báo cáo khoảng {elapsed:.2f} giờ. Đỉnh VRAM PyTorch dự trữ {cost.reserved_mib.max():.1f} MiB, đỉnh RAM tiến trình forward {cost.peak_ram_mib.max():.1f} MiB. Nhiệt độ GPU cao nhất được lấy mẫu {gpu.temperature.max()}°C. Bảng chỉ tính các khối và fit thành công. Nhật ký tài nguyên có lúc RAM trống chỉ còn khoảng 0,031 GiB, đĩa trống tối thiểu khoảng 25,45 GiB. Đây là mẫu tức thời của toàn máy. Xem steps.csv để tính cả lượt không hội tụ và thời gian chờ. Không có thay đổi cấu hình nhiệt hoặc nguồn. [Theo dõi]({folder}/gpu_monitoring.csv) · [Hình 300 DPI]({folder}/figures/) · [Chi tiết]({folder}/metrics_144.csv).

Bootstrap phân tầng ghép cặp 2.000 lần, khoảng riêng 95% có điều kiện trên probe đã fit và cơ cấu lớp. Không hiệu chỉnh nhiều so sánh, không kiểm định xác nhận. Seed giao nhau 3.205, 3.202 và 3.218 dòng, không độc lập. Không gộp dòng hoặc lấy trung bình cận. Không suy ra tương đương từ CI chứa 0. Đã xem test mô hình bảng, chỉ diễn giải thăm dò. Không kết luận nhân quả, bảo đảm riêng tư hoặc suy rộng tới khách hàng thật.
""")
    doc('EXTENDED_ATTRIBUTE_B3_4_AUDIT_REPORT.md',f"""# Kiểm toán B3.4 · {a['status']}

[Biên bản]({folder}/audit.json) và [manifest]({folder}/manifest.json). SHA-256 khóa `{sha(L)}`. Xác minh nguồn 216 lượt chính, 12 ablation và các CI trước sau. Đối chiếu thứ tự, schema, nhãn, biến đổi bảo vệ, checksum checkpoint, tokenizer, ma trận và hash backbone. [Chẩn đoán]({folder}/serialization_diagnostics.csv) ghi độ dài {diag['min'].min()}–{diag['max'].max()}, UNK tối đa {diag.unk.max():.8f}, số dòng nhập chung tối đa {diag.merged.max()}, không cắt. Có {a['forward']} lượt forward, {a['matrices']} ma trận. [Hội tụ]({folder}/convergence.csv) từ {conv.n_iter.min()} đến {conv.n_iter.max()} vòng trong các probe đạt.

Xác minh lại pipeline, tham số scaler, thứ tự lớp và xác suất validation. Kiểm tra {a['thresholds']} ngưỡng trước test, khóa mô hình riêng. Đối chiếu logits từ hệ số, tính lại chỉ số bằng ma trận nhầm lẫn và thứ hạng, kiểm tra miền và chuẩn hóa. {a['validation_rows']} dòng validation và {a['test_rows']} dòng test, {a['valid']} khóa duy nhất. [Cặp chính]({folder}/paired_main_72.csv) gồm {a['paired']} hiệu, [phụ]({folder}/paired_secondary.csv) gồm {a['secondary']} hiệu. Lấy mẫu lại độc lập bằng chỉ số số nguyên và cộng dồn trọng số theo điểm âm. Sai lệch bootstrap cực đại {a['bootstrap_max_error']}. Khóa thiếu hoặc không đạt được ghi trong audit.json.

Khác biệt kỹ thuật cần lưu ý gồm cảnh báo regex ViDeBERTa, ngoại lệ số học của mDeBERTa và giới hạn vòng V2. Xem [nhật ký]({folder}/error.log) và [tài nguyên]({folder}/gpu_monitoring.csv).
""")
    doc('EXTENDED_ATTRIBUTE_B4_PROPOSAL.md',f"""# Đề xuất B4 · Chờ phê duyệt

Hiện có {total}/360 lượt chính và 12 lượt phụ riêng. Ưu tiên xem xét riêng các lượt không hội tụ bằng hồ sơ thất bại, không lấy điểm test làm tiêu chí. Mọi thay đổi max_iter cần phê duyệt và giao thức phiên bản mới. Chỉ tổng hợp ma trận đầy đủ khi 144 probe B3.4 đã qua kiểm toán. Kiểm tra hash, khóa duy nhất và nguồn chỉ số của sáu đích × mười phương pháp × hai điều kiện × ba seed. Tách pilot, churn và ablation. Dùng bảng riêng cho Macro F1 và ROC-AUC, phân tích theo lớp, pooling, seed và đối chứng cùng schema. Ghi số bootstrap lịch sử khác nhau, giao mẫu và giới hạn so sánh hậu nghiệm. Không lựa chọn cấu hình theo test. B4 chưa triển khai.
""")
    for file in ['PROJECT_SCOPE.md','THESIS_ROADMAP.md']:
        path=Path(file);s=path.read_text(encoding='utf-8-sig')
        if 'EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md' in s:continue
        note=f"[B3.4](EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT.md) có **{a['valid']}/144** probe đã kiểm toán và {a['paired']} cặp mới. Tổng **{total}/360** tổ hợp chính. Giữ riêng 12 ablation. [B4](EXTENDED_ATTRIBUTE_B4_PROPOSAL.md) chưa triển khai."
        if file.startswith('PROJECT'):
            s=s.replace('Trạng thái sau B3.3','Trạng thái sau B3.4')
            i=s.index('[144 probe B3.4]');j=s.index('Phần dưới đây',i);s=s[:i]+note+' '+s[j:]
        else:
            i=s.index('| B3.4 ·');j=s.index('## Các giai đoạn',i)
            s=s[:i]+'| B3.4 · Frozen Probe | '+note+' | [Kiểm toán](EXTENDED_ATTRIBUTE_B3_4_AUDIT_REPORT.md) |\n\n'+s[j:]
            s=s[:s.index('**Dừng sau B3.3')]+ '**Dừng sau B3.4.** '+note+'\n'
        doc(file,s)
if __name__=='__main__':
    with mutex(N.resolve()/'worker.lock'):publish()


