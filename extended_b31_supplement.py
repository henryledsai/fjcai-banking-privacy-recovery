"""Additional train-only group checks and planning estimates using saved timings."""
from extended_b31 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import combinations
def load(n):return pd.read_csv(R/(n+'.csv'))
s=pd.read_csv(S)
d=pd.read_csv(p.DATASET)
parts=[]; tails=[]
for seed in seeds:
    x=d.iloc[s.loc[(s.seed==seed)&s.partition.eq('train'),'row_index']]
    for target,y in dict(married=x.married,occupation=x.occupation,balance=x.balance.ge(x.balance.median()).astype(int)).items():
        # Evaluate only stable keys identified on the first 32k train rows.
        for col in ['monthly_ir','address','occupation','married','credit_sco','customer_segment','cluster_group','full_name','age']:
            if col==target:continue
            z=pd.crosstab(x[col].iloc[:32000],y.iloc[:32000])
            keys=z[(z.sum(axis=1)>=20)&(z.max(axis=1)/z.sum(axis=1)>=.95)]
            r=x[col].iloc[32000:].map(keys.idxmax(axis=1) if len(keys) else {})
            tails.append(dict(seed=seed,target=target,field=col,reference_keys=len(keys),covered=r.notna().sum(),correct=r.eq(y.iloc[32000:]).sum()))
        # Low/moderate-cardinality pairs retained by either candidate policy.
        for a,b in combinations([c for c in fields(target,'specific') if x[c].nunique()<=300] if target=='balance' else [c for c in fields(target,'specific') if c in x and x[c].nunique()<=300],2):
            key=x.groupby([a,b],sort=False).ngroup()
            parts.append(dict(seed=seed,target=target,field_a=a,field_b=b,**proxy(key,y)))
save('local_purity_train',tails)
save('joint_proxy_train',parts)
z=load('proxy_train')
for key in ('full_name','address'):
    v=z[z.field==key].pivot(index=['target','seed'],columns='condition',values=['mixed_keys','covered','correct'])
    for a in ['mixed_keys','covered','correct']:assert v[a].raw.equals(v[a].full)
comparison=[
('Mục tiêu','Ba đích cùng bị ẩn','Chỉ ẩn mục tiêu và dẫn xuất ngoài chính sách nền B2'),
('Trường giữ lại','10 cho cả ba','13 / 13 / 12 theo married / occupation / balance'),
('Thông tin','Dễ đối chiếu cùng bản phát hành, bỏ tín hiệu hợp lệ','Giữ hai đích khác, mô phỏng công bố từng phần'),
('Đối chiếu','Cùng X, thước đo vẫn khác nhau','So Raw–Full trong từng đích, không xếp hạng chéo'),
('Tái lập','Một schema, ít khóa cache','Ba schema, phải khóa theo đích và kiểm tra riêng'),
('GPU','16 lượt 80k, 32 ma trận','48 lượt 80k, 96 ma trận'),
('Rủi ro','Có thể đánh giá thấp rủi ro khi chỉ ẩn một cột','Cần xác nhận 2 thuộc tính khác được phép quan sát trong giả định nghiên cứu')]
save('protocol_comparison',[dict(dimension=a,common=b,specific=c) for a,b,c in comparison])
cost=pd.read_csv(C/'computational_cost.csv')
start=datetime.fromisoformat(j(B/'locked.json')['config']['utc'])
end=datetime.fromisoformat(j(B/'audit.json')['utc'])
b2=(end-start).total_seconds()
b3=(cost.forward_pool_s+cost.encode_s).sum()/3600
fit=cost.fit_s.sum()/3600
plan=[]
for policy,n in [('common',1),('specific',3)]:
    # 4-class, 10-class, binary. Times in hours. Planning assumptions, not measured fits.
    for task,low,high,mat in [('LR_HGB_36',.1,.5,0),
         ('Frozen_144',.75*n*b3+fit/2*(1+2+4)+.25,1.25*n*b3+fit/2*(1+5+12)+1,32*n)]:
        plan.append(dict(policy=policy,task=task,min_hours=low,max_hours=high,matrices=mat,embedding_gib=mat*80000*768*4/2**30,
          reserve_disk_gib=('1–3' if not mat else ('15–25' if n==1 else '32–45')),vram_gib='0' if not mat else '3–4',
          available_ram_goal_gib='4–6' if not mat else '7–10',B2_config_to_audit_seconds=b2,B3_encoding_forward_hours=b3,B3_96fit_hours=fit))
save('resource_estimate',plan)
q=load('target_distribution_train')
figdir=R/'figures'
figdir.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
                     'axes.axisbelow':True,'axes.titleweight':'bold','axes.titlecolor':'#173858','text.color':'#173858'})
colors=['#155A85','#C45A2C','#068577']
def finish(fig,name):
    fig.savefig(figdir/(name+'.png'),dpi=300,bbox_inches='tight',pad_inches=.2)
    plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(13,5.6),layout='constrained',gridspec_kw={'width_ratios':[1,1.65]})
for ax,target,title in zip(axes,['married','occupation'],['Mã married','Nhãn occupation']):
    a=q[q.target==target].pivot(index='label',columns='seed',values='share')*100
    for i,seed in enumerate(seeds):
        ax.barh(np.arange(len(a))+.24*(i-1),a[seed],height=.22,label=str(seed),color=colors[i])
    ax.set_yticks(range(len(a)),a.index,fontsize=9)
    ax.set_title(title,loc='left');ax.set_xlabel('Tỷ lệ trong train (%)');ax.grid(axis='x',alpha=.25)
axes[0].legend(title='Seed')
fig.suptitle('Phân phối lớp trên 48.000 dòng train mỗi seed',fontsize=15,weight='bold')
finish(fig,'train_classes')
fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained')
for i,seed in enumerate(seeds):
    y=trainx=d.iloc[s.loc[(s.seed==seed)&s.partition.eq('train'),'row_index']].balance
    ax.plot(np.sort(y),np.arange(1,len(y)+1)/len(y),color=colors[i],label=str(seed),ls=['-','--',':'][i])
    ax.scatter(y.median(),.5,color=colors[i])
ax.set_xscale('log');ax.grid(alpha=.2);ax.legend(title='Seed');ax.set_title('Số dư trên train · phân phối tích lũy và trung vị',loc='left')
ax.set_xlabel('Giá trị gốc theo thang log, chưa xác minh đơn vị');ax.set_ylabel('Tỷ lệ tích lũy')
finish(fig,'balance_train')
fig,ax=plt.subplots(figsize=(10,5),layout='constrained')
a=z[(z.condition=='raw')&z.field.isin(['full_name','address','monthly_ir','customer_segment','cluster_group'])].groupby(['target','field'])[['accuracy_seen','baseline']].mean()
for i,target in enumerate(targets):
    u=a.loc[target];v=100*(u.accuracy_seen-u.baseline)
    ax.barh(np.arange(len(u))+.25*(i-1),v,height=.22,label=target,color=colors[i])
ax.axvline(0,color='#183852',lw=1);ax.set_yticks(range(len(u)),u.index);ax.legend()
ax.set_title('Tra cứu khóa đơn trong train · Raw',loc='left')
ax.set_xlabel('Độ chính xác trên khóa đã gặp trừ tỷ lệ lớp đa số trên phần kiểm tra (điểm %)')
ax.grid(axis='x',alpha=.2)
finish(fig,'train_lookup')
meta=j(R/'audit.json')
meta.update(joint_proxy_checks=len(parts),joint_flags=int(sum(v['near_flag'] for v in parts)),token_lookup_invariance=True,
    supplemental_source=sha(__file__),disk_free_gib=shutil.disk_usage(R).free/2**30)
(R/'audit.json').write_text(json.dumps(meta,indent=2),encoding='utf8')

