from b3_common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve,precision_recall_curve

audit=read(R/'audit.json')
check(audit['hashes'])
assert audit['status']=='passed'
m=load(R/'metrics_96.csv')
ci=load(R/'paired_intervals_48.csv')
s=load(R/'summary.csv')
cost=load(R/'computational_cost.csv')
diag=load(R/'serialization_diagnostics.csv')
stats=load(R/'embedding_manifest.csv')
h=load(R/'validation_thresholds.csv')
base=load(S/'baselines.csv')
b2=b.load('summary.csv')
figs=R/'figures'
names=['PhoBERT','ViDeBERTa','XLM-R','mDeBERTa-v3']
targets=['Giới tính','Tuổi ≥ 50']
palette=['#00776B','#BE5627','#3765AD','#7D4894']
def method(f,p):return names[A.index(f)]+' '+p.title()
def by(d,y):return d[d.target==y].sort_values(['family','pooling'])
def table(header,rows):
    return '\n'.join(['| '+' | '.join(header)+' |','|'+'---|'*len(header)]+['| '+' | '.join(map(str,a))+' |' for a in rows])
def n(x):return f'{x:.6f}'.replace('.',',')
def both(x,y):return n(x)+' ± '+n(y)
def scores(y):
    rows=[]
    for a in by(s,y).itertuples():
        g=ci[(ci.family==a.family)&(ci.pooling==a.pooling)&(ci.target==y)].sort_values('seed')
        rows.append([method(a.family,a.pooling),both(a.raw_mean,a.raw_std),both(a.full_mean,a.full_std),
            both(a.delta_auc_mean,a.delta_auc_std),' / '.join('+' if v>0 else '−' if v<0 else '0' for v in g.delta_auc)])
    return table(['Phương pháp','Raw ± SD','Full ± SD','Δ ± SD','Dấu 42/43/44'],rows)
plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True,
    'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlecolor':'#14324D'})
def grid(title,cols=2,rows=1,w=14,height=6):
    global fig,axes
    fig,axes=plt.subplots(rows,cols,figsize=(w,height),squeeze=False,layout='constrained')
    fig.suptitle(title,fontsize=15,color='#14324D',weight='bold')
def save(name):
    fig.savefig(figs/(name+'.png'),dpi=300,bbox_inches='tight')
    plt.close(fig)
for i,y in enumerate(Y):
    g=by(s,y)
    grid(targets[i]+' · ROC-AUC test trung bình và SD mẫu',1,w=10)
    ax=axes[0,0]
    for j,c in enumerate(['raw','full']):
        ax.errorbar(g[c+'_mean'],np.arange(8)+.14*(2*j-1),xerr=g[c+'_std'],fmt='o',color=palette[j],capsize=3,label=c.title())
    ax.set_yticks(range(8),[method(r.family,r.pooling) for r in g.itertuples()])
    ax.legend();ax.set_xlabel('ROC-AUC')
    save(y+'_auc')
    grid(targets[i]+' · ΔAUC theo seed',1,w=10)
    ax=axes[0,0]
    for j,seed in enumerate([42,43,44]):
        z=by(ci[ci.seed==seed],y)
        ax.barh(np.arange(8)+.24*(j-1),z.delta_auc,height=.22,color=palette[j],label=str(seed))
    ax.set_yticks(range(8),[method(r.family,r.pooling) for r in g.itertuples()])
    ax.axvline(0,color='black',lw=.8);ax.legend();ax.set_xlabel('Full − Raw')
    save(y+'_delta')
grid('ROC-AUC Raw và Full · mỗi điểm là một cặp cùng seed')
for i,y in enumerate(Y):
    a=axes[0,i];z=by(ci,y)
    for j,f in enumerate(A):
        q=z[z.family==f];a.scatter(q.raw,q.full,color=palette[j],label=names[j])
    lim=[min(z.raw.min(),z.full.min()),max(z.raw.max(),z.full.max())]
    a.plot(lim,lim,ls=':',color='black');a.legend();a.set(title=targets[i],xlabel='Raw',ylabel='Full')
save('raw_full')
grid('Khoảng bootstrap ghép cặp 95% · 200 lần lấy mẫu',height=10,w=16)
for i,y in enumerate(Y):
    a=axes[0,i];z=by(ci,y).sort_values(['family','pooling','seed'])
    for j,r in enumerate(z.itertuples()):
        color=palette[A.index(r.family)]
        a.hlines(j,r.lower_95,r.upper_95,color=color);a.scatter(r.delta_auc,j,color=color,s=20)
    a.set_yticks(range(24),[method(r.family,r.pooling)+' '+str(r.seed) for r in z.itertuples()],fontsize=8)
    a.axvline(0,color='black',ls=':');a.set(title=targets[i],xlabel='ΔAUC')
save('bootstrap_intervals')
d,_,_=b.p.load_data(b.p.DATASET)
labels={k:v[b.indices(b.load('split_indices.csv'),42)[2]] for k,v in b.labels(d).items()}
for kind,title in [('roc','ROC'),('pr','Precision–Recall'),('probability','Phân phối xác suất'),('stability','ROC-AUC theo seed')]:
    grid(title+(' · seed 42' if kind!='stability' else ''),rows=2,height=10)
    for i,y in enumerate(Y):
        for j,c in enumerate(['raw','full']):
            a=axes[i,j];a.set_title(targets[i]+' · '+c.title())
            for l,f in enumerate(A):
                for p in ['first','mean']:
                    key=(f,p,y,42,c)
                    vals=np.load(R/f/'probes'/ident(*key)/'test.npy')
                    if kind=='roc':x,v,_=roc_curve(labels[y],vals)
                    if kind=='pr':v,x,_=precision_recall_curve(labels[y],vals)
                    if kind=='probability':
                        v,edges=np.histogram(vals,np.linspace(0,1,61));x=(edges[1:]+edges[:-1])/2;v=v/len(vals)
                    if kind=='stability':
                        z=m[(m.family==f)&(m.pooling==p)&(m.target==y)&(m.condition==c)].sort_values('seed')
                        x=z.seed;v=z.roc_auc;a.set_xticks([42,43,44])
                    a.plot(x,v,color=palette[l],ls='-' if p=='first' else '--',label=method(f,p),lw=1.25)
            if kind=='roc':a.plot([0,1],[0,1],color='black',ls=':')
            if kind=='pr':a.axhline(labels[y].mean(),color='black',ls=':')
            a.set_xlabel(dict(roc='Tỷ lệ dương giả',pr='Recall',probability='Xác suất',stability='Seed')[kind])
            a.set_ylabel(dict(roc='Tỷ lệ dương thật',pr='Precision',probability='Tỷ trọng',stability='ROC-AUC')[kind])
            a.legend(fontsize=7,ncol=2)
    save(kind)
grid('Hiệu ROC-AUC trung bình · Mean trừ First')
for i,y in enumerate(Y):
    a=axes[0,i]
    for j,c in enumerate(['raw','full']):
        data=by(s,y).pivot(index='family',columns='pooling',values=c+'_mean').loc[A]
        a.barh(np.arange(4)+.34*(j-.5),data['mean']-data['first'],height=.33,color=palette[j],label=c.title())
    a.set_yticks(range(4),names);a.axvline(0,color='black',lw=.8);a.set_title(targets[i]);a.legend()
save('pooling')
grid('Tài nguyên thực nghiệm',height=5)
z=cost.groupby('family').sum(numeric_only=True).loc[A]
bottom=np.zeros(4)
for j,key in enumerate(['encode_s','forward_pool_s','fit_s']):
    a=axes[0,0];u=z[key].values/60
    a.barh(names,u,left=bottom,color=palette[j],label=['Mã hóa','Forward','Fit LR'][j]);bottom+=u
a.set_xlabel('Phút');a.legend()
a=axes[0,1];a.barh(names,cost.groupby('family').reserved_mib.max().loc[A],color=palette[0]);a.set_xlabel('VRAM dự trữ tối đa (MiB)')
save('cost')

lines=['# B3 · Suy luận nhiều thuộc tính bằng encoder đóng băng',
'## 1. Mục tiêu nghiên cứu',
'Đo khả năng suy luận giới tính nữ và tuổi từ 50 trên dữ liệu ngân hàng tổng hợp khi bỏ đồng thời tên, tuổi và giới tính. Cả hai nhãn được giữ sau khi xem B2. Kết quả là đánh giá mở rộng có nguồn gốc khám phá.',
'## 2. Kiến trúc thực nghiệm',
'Giữ tám mô-đun và 14 trường đúng [B2](MULTI_ATTRIBUTE_B2_PROTOCOL.md). Đối thủ có train và validation gắn nhãn cùng phân phối, không có bảng ánh xạ token. Mỗi seed dùng 48.000 train, 16.000 validation, 16.000 test. Phân tầng gốc theo địa lý và churn. Không cung cấp nhãn, chỉ số dòng hay metadata cho encoder.',
'## 3. Frozen Encoder',
'[Giao thức](MULTI_ATTRIBUTE_B3_PROTOCOL.md) dùng bốn checkpoint địa lý nguyên bản, không dùng lại vector địa lý. CUDA FP32, eval và inference_mode. First lấy vị trí đầu. Mean bỏ CLS, SEP và đệm. Fit StandardScaler và LR FP64 riêng trên train, C=1, LBFGS, tol=1e−4. Giới hạn 1.000 vòng, riêng mDeBERTa-v3 là 5.000 theo V2. Chọn ngưỡng tối đa BA validation rồi khóa toàn bộ mô hình trước test.',
'## 4. Kiểm soát proxy',
'B1 phát hiện tên và token lặp cho phép tra giới tính trên khóa đã gặp. B3 loại cả hai, không đo trực tiếp hiệu quả token hóa tên. Raw giữ địa chỉ, Full dùng token địa chỉ, nhiễu số σ=0,01 và tính lại tỷ số. Đổi riêng tuổi, giới tính, tên không thay ma trận. Kiểm tra lại ID trên mẫu đổi nhãn và đảo chỉ mục. Các proxy thống kê vẫn có thể tồn tại.',
'## 5. Serialization và embedding',
'Đối chiếu theo dòng với B2 trước mã hóa. Bốn tập vector mỗi họ gồm Raw chung ba seed và Full riêng từng seed, dùng chung giữa hai nhãn. Tổng 32 ma trận FP32 80.000 × 768 theo thứ tự CSV. Bảng ghi cực trị qua bốn tập. Cột nhập chung là chênh lệch số bản ghi phân biệt trước và sau mã hóa, đã trừ trùng nguồn.',
table(['Họ','Độ dài tối đa','UNK tối đa','Trùng nguồn tối đa','Nhập chung tối đa','Vector riêng tối thiểu','Phân tán tương đối nhỏ nhất'],
[[names[i],diag[diag.family==f].max_length.max(),n(diag[diag.family==f].unknown_rate),diag[diag.family==f].source_duplicate_rows.max(),diag[diag.family==f].merged.max(),stats[stats.family==f].distinct.min(),n(stats[stats.family==f].relative_dispersion.min())] for i,f in enumerate(A)]),
'Không cắt chuỗi. Phân tán tương đối bằng căn tổng phương sai các chiều chia chuẩn trung bình của từng hàng. Không có NaN hay Inf. Hash backbone không đổi. Xem [chẩn đoán trường](runs/multi_attribute_b3/summary/field_diagnostics.csv) và [vector](runs/multi_attribute_b3/embedding_manifest.csv).',
'## 6. Giới tính',scores(Y[0]),'## 7. Nhóm tuổi',scores(Y[1]),
'Các bảng trình bày trung bình ROC-AUC và độ lệch chuẩn mẫu của ba seed. Dấu theo thứ tự seed 42, 43 và 44. Δ = Full − Raw tính trước làm tròn.',
'## 8. So sánh pooling']
for i,y in enumerate(Y):
    diffs=[]
    for c in ['raw','full']:
        q=by(s,y).pivot(index='family',columns='pooling',values=c+'_mean')
        diffs.extend((q['mean']-q['first']).tolist())
    lines.append(f'{targets[i]} có {sum(x>0 for x in diffs)}/8 so sánh cùng họ và điều kiện với AUC trung bình Mean cao hơn First. Hiệu từ {n(min(diffs))} đến {n(max(diffs))}. Không chọn pooling theo test.')
lines+=['## 9. So sánh với LR và HGB của B2',
table(['Nhãn','Điều kiện','LR','HGB','Khoảng trung bình 8 probe','Số probe vượt cả hai'],
[[targets[i],c,n(b2[(b2.target==y)&(b2.model=='LR')][c+'_mean'].iloc[0]),n(b2[(b2.target==y)&(b2.model=='HGB')][c+'_mean'].iloc[0]),
n(by(s,y)[c+'_mean'].min())+' – '+n(by(s,y)[c+'_mean'].max()),int((by(s,y)[c+'_mean']>b2[b2.target==y][c+'_mean'].max()).sum())] for i,y in enumerate(Y) for c in ['raw','full']]),
'So sánh mô tả trên cùng dòng và 14 trường. Biểu diễn số, tokenizer và mức điều chuẩn có thể ảnh hưởng kết quả. Khoảng CI của Δ không kiểm định chênh lệch giữa mô hình.',
'## 10. Thay đổi Raw và Full']
for i,y in enumerate(Y):
    z=by(ci,y)
    lines.append(f'{targets[i]} có {(z.delta_auc<0).sum()}/24 hiệu âm, {(z.delta_auc>0).sum()}/24 hiệu dương. Giá trị nhỏ nhất {n(z.delta_auc.min())}, lớn nhất {n(z.delta_auc.max())}.')
lines+=['## 11. Bootstrap',
f'Mỗi cặp dùng 200 mẫu ghép theo cùng dòng, phân tầng theo lớp, lấy phân vị 2,5% và 97,5%. Trong 48 khoảng có {(ci.upper_95<0).sum()} hoàn toàn âm, {(ci.lower_95>0).sum()} hoàn toàn dương và {((ci.lower_95<=0)&(ci.upper_95>=0)).sum()} chứa 0. Không trung bình cận. Khoảng có điều kiện trên mô hình đã fit, chưa hiệu chỉnh nhiều so sánh. Chứa 0 không chứng minh tương đương. [Chi tiết từng seed](runs/multi_attribute_b3/paired_intervals_48.csv).',
'## 12. Chất lượng xác suất',
'Bảng tóm tắt khoảng giá trị trung bình ba seed qua 16 cấu hình mỗi nhãn. Đối chứng xác suất hằng theo tỷ lệ train. Quy tắc luôn dương và đa số có AUC 0,5. Chỉ số phụ thuộc ngưỡng cần đọc cùng tỷ lệ dự đoán dương.',
table(['Nhãn','Chỉ số','Nhỏ nhất','Lớn nhất','Hằng train','Luôn dương','Đa số'],
[[targets[i],metric,n(q.min()),n(q.max()),*[n(base[(base.target==y)&(base.baseline==r)][metric].mean()) for r in ['train_rate','always_positive','majority']]] for i,y in enumerate(Y) for metric in ['brier','log_loss','ap','f1','balanced_accuracy','predicted_positive_rate','probability_std'] for q in [m[m.target==y].groupby(['family','pooling','condition'])[metric].mean()]]),
'Log loss và Brier thấp hơn thể hiện sai số xác suất nhỏ hơn. Quy tắc cứng xuất 0/1 có log loss rất lớn khi sai. [Toàn bộ chỉ số](runs/multi_attribute_b3/metrics_96.csv).',
'## 13. Chi phí thực tế',
table(['Họ','Mã hóa (s)','Forward (s)','Fit (s)','VRAM cấp/dự trữ MiB','RAM đỉnh tiến trình MiB','Vòng LR tối đa','Batch nhỏ nhất'],
[[names[i],round(q.encode_s.sum(),1),round(q.forward_pool_s.sum(),1),round(q.fit_s.sum(),1),str(round(q.peak_mib.max()))+' / '+str(round(q.reserved_mib.max())),round(max(q.peak_ram_mib.max(),q.fit_ram_mib.max())),h[h.family==f].n_iter.max(),q.min_batch.min()] for i,f in enumerate(A) for q in [cost[cost.family==f]]]),
'Chỉ tính khối đã lưu, không bao gồm toàn bộ thời gian I/O, khởi động, kiểm toán hoặc lần gián đoạn.',
'## 14. Hạn chế',
'Đã xem test B2 trước khi chạy B3. Mốc tuổi được chọn sau khi xem phân phối. Ba seed có dòng test giao nhau, không gộp như quan sát độc lập. Chỉ 200 bootstrap cho mỗi cặp. Dữ liệu tổng hợp thiếu công thức sinh. Khác biệt tokenizer, số subword và trần hội tụ giới hạn suy luận về kiến trúc. Không suy rộng sang khách hàng thực, tái định danh hay hữu dụng churn.',
'## 15. Kết luận']
for i,y in enumerate(Y):
    q=by(s,y)
    lines.append(f'{targets[i]} trên Full có ROC-AUC trung bình từ {n(q.full_mean.min())} đến {n(q.full_mean.max())}, so với {n(q.raw_mean.min())} đến {n(q.raw_mean.max())} trên Raw.')
lines+=['AUC gần 0,5 chỉ phản ánh khả năng của probe đã xét. [Kiểm toán](runs/multi_attribute_b3/audit.json) xác nhận 96 bộ chỉ số, 96 ngưỡng, 48 CI, 1.536.000 xác suất cho từng tập validation và test. Dừng tại B3, chưa tổng hợp B4.','## Hình minh họa','ROC, PR và phân phối xác suất minh họa seed 42. Các bảng chính dùng đủ ba seed.']
from PIL import Image
for path in sorted(figs.glob('*.png')):
    im=Image.open(path)
    assert round(im.info['dpi'][0])==300
    im.verify()
    lines.append(f'![{path.stem}]({path.as_posix()})')
assert len(list(figs.glob('*.png')))>=11
Path('MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md').write_text('\n\n'.join(lines)+'\n',encoding='utf-8-sig')
road=Path('THESIS_ROADMAP.md')
src=road.read_text(encoding='utf-8-sig').splitlines()
for i,line in enumerate(src):
    if line.startswith('| B3 '):src[i]='| B3 · Transformer | [Hoàn tất 96 probe](MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md) | [Kiểm toán đạt](runs/multi_attribute_b3/audit.json). Dừng trước B4, chờ chủ nhiệm đánh giá. |'
    if line.startswith('**Dừng sau B2'):src[i]='**Dừng sau B3.** Đã có 60 tổ hợp địa lý, 24 LR/HGB bổ sung và 96 probe bổ sung. Chưa tổng hợp Phase B4. Giữ nguyên hồ sơ các giai đoạn trước.'
road.write_text('\n'.join(src)+'\n',encoding='utf-8-sig')

