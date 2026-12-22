"""B3.1. Train-only diagnostics. No estimator, tokenizer model, GPU or embedding."""
import json,hashlib,platform,shutil,unicodedata,re
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd,numpy as np
from sklearn.preprocessing import StandardScaler,OneHotEncoder,OrdinalEncoder
import protocol as p
from phobert_serialization import field_text
G=Path('runs/transformer_comparison_final')
B=Path('runs/multi_attribute_b2_official')
C=Path('runs/multi_attribute_b3')
R=Path('runs/extended_attribute_b3_1')
S=Path('runs/final_reconstruction/split_indices.csv')
def j(f):return json.loads(f.read_bytes())
def sha(f):
    with Path(f).open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def save(name,rows):
    pd.DataFrame(rows).to_csv(R/(name+'.csv'),encoding='utf-8-sig',index=False)
def check(h):
    for f,digest in h.items():assert sha(f)==digest,f
def old():
    rb=j(B/'run.json'); ab=j(B/'audit.json'); ac=j(C/'audit.json')
    assert ab['status']==ac['status']=='passed' and j(C/'run.json')['status']=='complete'
    assert ab['run_sha256']==sha(B/'run.json') and rb['locked_sha256']==sha(B/'locked.json')
    assert j(C/'models_locked.json')['lock']==sha(C/'locked.json')
    for h in [rb['hashes'],ac['hashes'],j(C/'complete.json')['hashes'],j(C/'locked.json')['hashes'],
              j(B/'locked.json')['config']['hashes']]:check(h)
    assert pd.read_csv(G/'audit_summary.csv').status.eq('passed').all()
    rows=[]
    for root,f,ci,k,n in [(G,'comparison_60','paired_intervals_30',['model','seed'],60),
        (B,'metrics_24','paired_intervals_12',['target','model','seed'],24),
        (C,'metrics_96','paired_intervals_48',['family','pooling','target','seed'],96)]:
        a=pd.read_csv(root/(f+'.csv'));t=pd.read_csv(root/(ci+'.csv'))
        assert len(a)==n and len(t)==n//2 and not a.duplicated(k+['condition']).any() and not t.duplicated(k).any()
        assert set(a.seed)=={42,43,44} and set(a.condition)=={'raw','full'} and a.roc_auc.between(0,1).all()
        assert a.groupby(k+['condition']).ngroups==n and a.groupby(k).size().eq(2).all()
        assert a.groupby(k[:-1]).size().eq(6).all()
        pair=a.pivot(index=k,columns='condition',values='roc_auc')
        vals=t.set_index(k).sort_index()
        assert pair.index.equals(vals.index)
        err=np.max(np.abs((pair.full-pair.raw)-vals.delta_auc))
        assert err<1e-10 and (vals.lower_95<=vals.upper_95).all()
        rows.append(dict(source=f,records=n,pairs=len(t),max_delta_error=err,metrics_sha256=sha(root/(f+'.csv')),ci_sha256=sha(root/(ci+'.csv'))))
    return rows
seeds=[42,43,44]
targets=['married','occupation','balance']
base=pd.read_csv(B/'feature_schema.csv').field.tolist()
assert base==j(C/'locked.json')['fields']==j(B/'locked.json')['config']['fields']
derived={'balance_income_ratio':'balance / (monthly_ir + 1)','customer_value_score':'0.4 engagement_score + 0.4 credit_sco + 0.2 tenure_ye','risk_credit_ratio':'risk_score / (credit_sco + 1)'}
meaning={
'id':'Khóa duy nhất','full_name':'Tên tổng hợp','address':'Địa chỉ tổng hợp','origin_province':'Nguồn nhãn địa lý của bài báo','exit':'Nhãn churn hồi cứu',
'gender':'Mã male/female theo CSV','age':'Tuổi theo quy ước B2','occupation':'Danh mục nghề theo chuỗi gốc','married':'Mã trạng thái, chưa có bảng giải mã',
'balance':'Biến số dư theo tên trường và đề bài, chưa rõ đơn vị và kỳ ghi nhận','credit_sco':'Điểm số, chưa xác minh thang và công thức',
'monthly_ir':'Biến số trong mẫu số tỷ lệ, chưa rõ nghĩa và đơn vị','tenure_ye':'Biến số trong điểm giá trị, chưa rõ cách tính',
'nums_card':'Mã số, chưa xác nhận định nghĩa đếm thẻ','nums_service':'Mã số, chưa xác nhận định nghĩa đếm dịch vụ',
'active_member':'Cờ Boolean, chưa rõ tiêu chí hoạt động','last_active_date':'Ngày theo định dạng dd/mm/yyyy, chưa rõ sự kiện',
'last_transaction_month':'Trường số, chưa xác nhận nghĩa tháng hoặc đơn vị','created_date':'Ngày dd/mm/yyyy, chưa xác minh sự kiện tạo',
'customer_segment':'Mã phân khúc chưa có quy tắc','engagement_score':'Điểm trong công thức customer_value_score, chưa rõ nguồn',
'loyalty_level':'Mức phân loại chưa có định nghĩa','digital_behavior':'Danh mục chưa rõ cách sinh','risk_score':'Điểm tổng hợp chưa rõ công thức',
'risk_segment':'Nhóm rủi ro theo tên trường, chưa rõ ngưỡng','cluster_group':'Mã cụm chưa rõ biến phân nhóm'}
def fields(target,policy):
    excluded=set(targets if policy=='common' else [target])
    if 'balance' in excluded:excluded.add('balance_income_ratio')
    return [f for f in base if f not in excluded]
def project(d,target,policy,c,seed):
    cols=fields(target,policy)
    # Never pass an excluded target to release_features. An inert zero keeps its noise slot.
    a=d.drop(columns=['gender','age','full_name']+[f for f in targets if f not in cols])
    if 'balance' not in a:a=a.assign(balance=0)
    return p.release_features(a,c,seed,.01)[cols]
def encode_check(a,b):
    pd.testing.assert_frame_equal(a,b,check_exact=True)
    assert not a.isna().any().any()
    numeric=a.select_dtypes(include=['number','bool']).columns
    cat=a.columns.difference(numeric,sort=False)
    sc=StandardScaler().fit(a[numeric])
    assert np.array_equal(sc.transform(a[numeric]),sc.transform(b[numeric]))
    for encoder in [OneHotEncoder(handle_unknown='infrequent_if_exist',min_frequency=20,max_categories=128),
                    OrdinalEncoder(handle_unknown='use_encoded_value',unknown_value=np.nan,min_frequency=20,max_categories=128)]:
        x=encoder.fit_transform(a[cat]);y=encoder.transform(b[cat])
        assert ((x!=y).nnz==0 if hasattr(x,'nnz') else np.array_equal(x,y))
    def text_hash(frame):
        h=hashlib.sha256()
        for col in frame:
            v=frame[col]
            texts={z:field_text(z,lambda s:s) for z in v.unique().tolist()}
            h.update(json.dumps([texts[z] for z in v.tolist()],ensure_ascii=False).encode())
        return h.hexdigest()
    h=text_hash(a)
    assert h==text_hash(b)
    return h
def association(x,y):
    v=pd.qcut(x,10,duplicates='drop') if pd.api.types.is_numeric_dtype(x) and x.nunique()>20 else x
    z=pd.crosstab(v,y).to_numpy()
    expected=z.sum(1)[:,None]*z.sum(0)/z.sum()
    return np.sqrt((((z-expected)**2)/expected).sum()/z.sum()/min(z.shape[0]-1,z.shape[1]-1))
def proxy(x,y):
    # Only a training-internal reference and a disjoint training-internal check.
    a=pd.DataFrame({'key':x.to_numpy(),'label':y.to_numpy()})
    ref=a.iloc[:32000];q=a.iloc[32000:]
    counts=ref.groupby(['key','label']).size().unstack(fill_value=0)
    size=counts.sum(axis=1)
    mode=counts.idxmax(axis=1)
    known=q.key.isin(counts.index)
    support=q.key.isin(size[size>=5].index)
    right=q.key.map(mode).eq(q.label)
    group=a.groupby('key').label
    return dict(keys=x.nunique(),mixed_keys=(group.nunique()>1).sum(),covered=known.sum(),
        correct=right.sum(),coverage=known.mean(),accuracy_seen=right[known].mean(),
        supported=support.sum(),accuracy_support5=right[support].mean(),baseline=q.label.eq(ref.label.mode().iloc[0]).mean(),
        deterministic=bool(known.all() and right.all() and group.nunique().max()==1),
        near_flag=bool(known.mean()>=.90 and right[known].mean()>=.95))

def main():
    assert __debug__
    status=old()
    data=pd.read_csv(p.DATASET)
    s=pd.read_csv(S)
    assert sha(p.DATASET)==p.DATA_SHA256 and sha(S)==sha(B/'split_indices.csv')==j(B/'locked.json')['config']['split']
    assert len(s)==240000 and data.shape==(80000,26) and data.id.is_unique
    pd.testing.assert_frame_equal(s,pd.read_csv('verified_run/split_indices.csv'))
    assert set(data)==set(meaning)
    train={}
    for seed in seeds:
        z=s[s.seed==seed]
        assert z.partition.value_counts().to_dict()==dict(train=48000,validation=16000,test=16000)
        assert np.array_equal(np.sort(z.row_index),np.arange(80000))
        train[seed]=data.iloc[z.loc[z.partition=='train','row_index']].copy()
    counts=[];stats=[];tests=[];proxies=[];corr=[];sets=[];lineage=[];dictionary=[]
    for f in data:
        rule=('Token 128 bit' if f in p.DIRECT else 'SHA-256 rồi loại' if f=='id' else 'Nhiễu nhân 0,01' if f in p.NOISE else 'Loại nhãn gốc' if f in p.LABELS else 'Ngày epoch' if f in p.DATES else 'Không biến đổi riêng')
        dictionary.append(dict(field=f,dtype=str(data[f].dtype),meaning=meaning[f],unique_inventory=data[f].nunique(),missing_inventory=data[f].isna().sum(),
            role='B3.1 candidate' if f in targets else 'input B2' if f in base else 'excluded B2',
            original_full=rule,derived='|'.join(k for k,v in derived.items() if f in re.findall(r'[a-z_]+',v)) or '-',
            evidence='CSV; protocol.py; '+('DOCX III' if f in p.LABELS+p.NOISE+p.DIRECT+('id',) else 'B2 feature_lineage.csv'),
            confidence='high: observed role only' if f in p.LABELS+p.DIRECT+('id',) else 'observed values; business semantics limited',
            **{f'train_unique_{seed}':d[f].nunique() for seed,d in train.items()}))
    del data
    for target in targets:
        for policy in ['common','specific']:
            cols=fields(target,policy)
            assert target not in cols and ('balance' in cols)==('balance_income_ratio' in cols)
            sets.extend(dict(target=target,policy=policy,position=i+1,field=f) for i,f in enumerate(cols))
        for f in list(meaning)+list(derived):
            tags=[]
            if f==target:tags.append('Target')
            if f in ('id','full_name','address'):tags.append('Direct identifier')
            if target=='balance' and f=='balance_income_ratio':tags.append('Derived leakage')
            if f in fields(target,'specific'):tags.append('Legitimate correlated feature (candidate)')
            else:tags.append('Excluded feature')
            if f in p.NOISE+p.DIRECT+('id',):tags.append('Protected feature')
            if f not in derived:tags.append('Unknown provenance')
            lineage.append(dict(target=target,field=f,source=derived.get(f,'CSV'),classification=' | '.join(tags),
                common_keep=f in fields(target,'common'),specific_keep=f in fields(target,'specific')))
    for seed,d in train.items():
        print('train',seed,flush=True)
        assert not d.isna().any().any() and set(d.married)=={0,1,2,3}
        assert d.occupation.nunique()==10 and d.occupation.map(lambda x:unicodedata.normalize('NFC',x).strip()).equals(d.occupation)
        assert d.occupation.str.casefold().nunique()==10
        x=d.balance
        lo,mid,hi=x.quantile([1/3,.5,2/3])
        q1,q3=x.quantile([.25,.75]);top=q3+1.5*(q3-q1)
        ys=dict(married=d.married,occupation=d.occupation,balance=x.ge(mid).astype(int))
        bins=pd.cut(x,[-np.inf,lo,hi,np.inf],labels=['Low','Medium','High'])
        for target,y in list(ys.items())+[('balance_tertiles',bins)]:
            for label,num in y.value_counts().sort_index().items():
                counts.append(dict(seed=seed,target=target,label=label,count=num,share=num/len(y),missing=y.isna().sum(),class_ratio=y.value_counts().max()/y.value_counts().min()))
        stats.append(dict(seed=seed,min=x.min(),p01=x.quantile(.01),q1=q1,t1=lo,median=mid,t2=hi,q3=q3,p99=x.quantile(.99),maximum=x.max(),
            zeros=x.eq(0).sum(),negative=x.lt(0).sum(),at_max=x.eq(x.max()).sum(),ties_median=x.eq(mid).sum(),upper_fence=top,above=x.gt(top).sum(),
            below=x.lt(q1-1.5*(q3-q1)).sum(),missing=x.isna().sum()))
        for c in ['raw','full']:
            # Reference uses identical training rows and RNG positions, never held-out records.
            allx=p.release_features(d,c,seed,.01)
            assert allx.address.nunique()==d.address.nunique()
            for f in ['full_name','address']:
                assert np.array_equal(pd.factorize(allx[f])[0],pd.factorize(d[f])[0])
            for name in p.NOISE:
                if c=='full':
                    expected=d[name]*(1+np.random.default_rng([seed,p.NOISE.index(name)]).normal(0,.01,len(d)))
                    np.testing.assert_array_equal(allx[name],expected)
            if c=='raw':
                assert np.array_equal(allx.balance_income_ratio,d.balance/(d.monthly_ir+1))
                for name in ['monthly_ir','credit_sco','risk_score','age','balance_income_ratio','tenure_ye','married']:
                    corr.append(dict(seed=seed,field=name,spearman_balance=x.corr(allx[name],method='spearman')))
            for target,y in ys.items():
                for f in list(allx)+['id','origin_province','exit']:
                    if f==target:continue
                    u=allx[f] if f in allx else d[f]
                    proxies.append(dict(seed=seed,condition=c,target=target,field=f,
                        cramers_v=association(u,y) if u.nunique()<=100 or (pd.api.types.is_numeric_dtype(u) and f!='id') else np.nan,**proxy(u,y)))
                for policy in ['common','specific']:
                    cols=fields(target,policy)
                    clean=project(d,target,policy,c,seed)
                    pd.testing.assert_frame_equal(clean,allx[cols],check_exact=True)
                    changed=d.copy()
                    if target=='balance':changed[target]=np.where(x>=mid,0,x.max())
                    else:
                        cats=sorted(y.unique())
                        changed[target]=y.map(dict(zip(cats,cats[1:]+cats[:1])))
                    assert changed[target].ne(d[target]).all()
                    altered=project(changed,target,policy,c,seed)
                    sig=encode_check(clean,altered)
                    tests.append(dict(seed=seed,condition=c,target=target,policy=policy,n=len(clean),fields=len(cols),source_flip=True,
                         equal_before_after_projection=True,noise_slots_equal=True,token_partition_equal=True,
                         scaler_onehot_ordinal_equal=True,serialization_text_equal=True,serialization_sha256=sig,
                         raw_ratio_dependency_checked=c=='raw',transformer_ids='not run'))
    pr=pd.DataFrame(proxies)
    for row in lineage:
        t,f=row['target'],row['field']
        q=pr[(pr.target==t)&(pr.field==f)]
        row.update(max_train_v=q.cramers_v.max(),near_flags=int(q.near_flag.sum()),deterministic_flags=int(q.deterministic.sum()))
        if q.deterministic.any():row['classification']+=' | Deterministic proxy'
    for row in dictionary:
        for target in targets:
            f=row['field']
            q=pr[(pr.target==target)&(pr.field==f)]
            row['proxy_'+target]='target' if f==target else 'near/deterministic flag' if q.near_flag.any() else 'insufficient overlap' if q.coverage.max()<.9 else 'no single-key flag'
    assert len(tests)==36 and len(lineage)==87
    R.mkdir(exist_ok=False)
    for name,rows in [('data_dictionary',dictionary),('target_distribution_train',counts),('balance_train',stats),('balance_associations',corr),
            ('feature_lineage',lineage),('leakage_audit',tests),('proposed_feature_sets',sets),('proxy_train',pr),('existing_evidence',status)]:
        save(name,rows)
    assert old()==status
    audit=dict(status='train audit completed',utc=datetime.now(timezone.utc).isoformat(),source_sha256=sha(__file__),
        dataset_sha256=sha(p.DATASET),shape=[80000,26],paper_sha256=sha('../../../FINAL_NCKH_FJCAI2027.docx'),split_sha256=sha(S),
        split_sizes=[48000,16000,16000],seeds=seeds,exact_verified_split=True,inventory_only_full_csv=True,design_rows='train only per seed',
        train_reference=32000,train_check=16000,existing_evidence=status,records=180,pairs=90,checks=len(tests),proxy_rows=len(pr),
        proxy_flags=int(pr.near_flag.sum()),predictors_fit=0,test_scored=False,transformers_loaded=0,embeddings_created=0,python=platform.python_version())
    (R/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
if __name__=='__main__':main()
