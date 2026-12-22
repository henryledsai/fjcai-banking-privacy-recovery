"""B1.1 only. Run from project root with .venv/Scripts/python.exe -B audit_b1_1.py"""
from pathlib import Path
import json, time, platform, warnings
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
from optionB import pilot_b as b
import protocol as p
import evaluation as ev

out=Path("runs/multi_attribute_b1_1")
fields="credit_sco occupation balance monthly_ir address tenure_ye married nums_card nums_service active_member last_active_date last_transaction_month created_date balance_income_ratio".split()
groups="customer_segment engagement_score loyalty_level digital_behavior risk_score risk_segment cluster_group".split()
derived=dict(balance_income_ratio="balance / (monthly_ir + 1)",customer_value_score="0.4 engagement_score + 0.4 credit_sco + 0.2 tenure_ye",risk_credit_ratio="risk_score / (credit_sco + 1)")
reasons={
"id":"Khóa cá nhân, bỏ cả digest",
"full_name":"Tên và token tên tra được gender trên khóa lặp",
"gender":"Nguồn trực tiếp gender_female",
"age":"Nguồn trực tiếp age_ge50",
"origin_province":"Nhãn địa lý cũ, chỉ phân tầng",
"exit":"Nhãn churn cũ, chỉ phân tầng",
"address":"Địa chỉ theo nhóm, kiểm tra hai lớp trên train, Full dùng token",
"credit_sco":"Điểm đầu vào B1, nguồn sinh chưa rõ, có nhiễu Full",
"occupation":"Nghề có thể liên hệ tuổi, kiểm tra theo nhóm",
"balance":"Số dư, có thể liên hệ tuổi, có nhiễu Full",
"monthly_ir":"Biến số gốc trong mẫu số, có nhiễu Full, chưa rõ đơn vị",
"tenure_ye":"Thâm niên liên hệ ngày tạo, không phải tuổi",
"married":"Bốn mã có thể liên hệ tuổi, chưa rõ chiều sinh",
"nums_card":"Số thẻ, biến đếm gốc",
"nums_service":"Số dịch vụ, biến đếm gốc",
"active_member":"Cờ hoạt động, kiểm tra trùng digital_behavior",
"last_active_date":"Ngày hoạt động, đổi sang ngày epoch",
"last_transaction_month":"Giữ số gốc, ngữ nghĩa chưa xác minh",
"created_date":"Ngày tạo, đổi sang ngày epoch, liên hệ thâm niên",
"balance_income_ratio":"Tỷ số B1, kế thừa hai đầu vào sau biến đổi",
"customer_value_score":"Ngoài B1, phụ thuộc engagement_score",
"risk_credit_ratio":"Ngoài B1, phụ thuộc risk_score"}
def save(rows,name):
    pd.DataFrame(rows).to_csv(out/(name+".csv"),index=False,encoding="utf-8-sig")
def controlled(d,c,seed):
    return p.release_features(d.drop(columns=["gender","age","full_name"]),c,seed,0.01)[fields]
def lineage(d):
    rows=[]
    for col in list(d)+list(derived):
        tag="Statistical association; Unknown provenance"
        if col in groups: tag="Unknown provenance"
        if col in ["id","address"]: tag="Identifier"
        if col=="full_name": tag="Identifier; Deterministic proxy"
        if col in ["gender","age"]: tag="Sensitive target; Direct target leakage"
        if col in p.LABELS: tag="Sensitive target"
        if col in derived: tag="Engineered features"
        source=derived.get(col,"CSV."+col)
        if col in p.NOISE: source+=" -> Full noise"
        if col in p.DATES: source+=" -> epoch days"
        if col in p.DIRECT: source+=" -> Full token (B1)"
        rows.append(dict(field=col,source=source,classification=tag,selected=col in fields,
            position=fields.index(col)+1 if col in fields else None,
            reason=reasons.get(col,"Loại từ B1, chưa xác minh đầu vào sinh điểm hoặc phân nhóm")))
    assert len(rows)==29 and len(fields)==14 and b.FIELDS==["full_name"]+fields
    save(rows,"feature_lineage")
    save([r for r in rows if r["selected"]],"selected_features")

def inspect_train(x,y,target,seed,condition,col):
    g=y.groupby(x,observed=True).agg(["size","sum"])
    mixed=(g["sum"]>0)&(g["sum"]<g["size"])
    repeat=g["size"]>1
    if col in fields:
        assert mixed.any() or g.loc[repeat,"size"].sum()<0.01*len(x), (col,target)
        if pd.api.types.is_numeric_dtype(x):
            assert not np.array_equal(x.to_numpy(),y.to_numpy())
    bins=pd.qcut(x,10,duplicates="drop") if x.nunique()>20 and pd.api.types.is_numeric_dtype(x) else x
    rates=y.groupby(bins,observed=True).agg(["size","mean"])
    rates=rates.loc[rates["size"]>=100,"mean"]
    return dict(seed=seed,condition=condition,field=col,target=target,train_n=len(x),unique=len(g),
        repeated_keys=repeat.sum(),repeated_rows=g.loc[repeat,"size"].sum(),mixed_keys=mixed.sum(),
        pure_repeated_keys=(repeat&~mixed).sum(),groups_n100=len(rates),min_rate=rates.min(),max_rate=rates.max())

def encoder_check(old,tr,va,y,seed,c,learner):
    train=old.iloc[tr]
    proc=ev.make_model(train,learner,seed)[0].fit(train)
    enc=proc.named_transformers_["categorical"][-1]
    assert enc.min_frequency==20 and enc.max_categories==128
    cols=proc.transformers_[1][2]
    assert cols[0]=="full_name"
    freq=train.full_name.value_counts()
    v=old.iloc[va]
    count=v.full_name.map(freq)
    rare=count.lt(20)
    unseen=count.isna()
    assert set(enc.infrequent_categories_[0])==set(freq[freq<20].index)
    codes=enc.transform(v[cols].to_numpy())
    if learner=="LR":
        block=codes[:,:int((freq>=20).sum()+1)].toarray()
        assert (block.sum(axis=1)==1).all()
        code=block.argmax(axis=1)
    else:
        code=codes[:,0]
        assert np.array_equal(np.isnan(code),unseen)
    bucket=code==code[np.flatnonzero(rare)[0]]
    assert np.array_equal(bucket,rare|unseen if learner=="LR" else rare)
    lookup=y.iloc[tr].groupby(train.full_name)
    assert lookup.nunique().max()==1
    mapped=v.full_name.map(lookup.first())
    return dict(seed=seed,condition=c,learner=learner,encoder=type(enc).__name__,min_frequency=20,max_categories=128,
        train_names=len(freq),train_ge20=(freq>=20).sum(),train_rare=(freq<20).sum(),
        validation_seen_rare=rare.sum(),validation_unseen=unseen.sum(),validation_below20_or_unseen=(rare|unseen).sum(),
        actual_infrequent=bucket.sum(),encoded_nan=np.isnan(code).sum(),lookup_covered=mapped.notna().sum(),
        lookup_errors=(mapped.notna()&mapped.ne(y.iloc[va])).sum())

def main():
    assert __debug__
    warnings.simplefilter("error",ConvergenceWarning)
    start=time.monotonic()
    d,t,h=p.load_data(p.DATASET)
    ref=Path("optionB/cloud_validation/validation.csv")
    split=Path("runs/final_reconstruction/split_indices.csv")
    files=[p.DATASET,split,ref,Path(__file__).resolve().relative_to(Path.cwd()),Path("optionB/pilot_b.py"),
           Path("protocol.py"),Path("evaluation.py"),Path("MULTI_ATTRIBUTE_B1_1_PROTOCOL.md"),
           Path("MULTI_ATTRIBUTE_B1_AUDIT.md"),Path("runs/transformer_comparison_final/comparison_60.csv")]
    hashes={str(f):b.sha(f) for f in files}
    assert h==p.DATA_SHA256 and d.shape==(80000,26) and set(d.gender)=={"male","female"} and not d.isna().any().any()
    s=pd.read_csv(split)
    pd.testing.assert_frame_equal(s,pd.read_csv("verified_run/split_indices.csv"),check_exact=True)
    assert len(s)==240000
    ys=dict(gender_female=d.gender.eq("female").astype(int),age_ge50=d.age.ge(50).astype(int))
    out.mkdir(exist_ok=False)
    meta=dict(status="preflight",start_utc=datetime.now(timezone.utc).isoformat(),sha256=hashes,
        fields=fields,seeds=list(b.SEEDS),python=platform.python_version(),numpy=np.__version__,
        pandas=pd.__version__,sklearn=sklearn.__version__,threads=1,test_scored=False,
        transformers=False,geographic_embeddings=False,probability_std_ddof=0,summary_sd_ddof=1)
    def record():
        (out/"run.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf8")
    record()
    lineage(d)
    enc,proxy,tests,plans=[],[],[],[]
    for seed in b.SEEDS:
        z=s[s.seed==seed]
        tr,va,te=[z.loc[z.partition==k,"row_index"].to_numpy() for k in ("train","validation","test")]
        assert [len(tr),len(va),len(te)]==[48000,16000,16000]
        assert np.array_equal(np.sort(np.r_[tr,va,te]),np.arange(len(d))) and d.id.is_unique
        assert all(np.array_equal(a,m) for a,m in zip((tr,va,te),p.make_split(t,seed)))
        for c in ("raw","full"):
            old=b.features(d,c,seed)
            X=controlled(d,c,seed)
            assert X.columns.tolist()==fields and X.index.equals(d.index)
            pd.testing.assert_frame_equal(X,old.drop(columns="full_name"),check_exact=True)
            np.testing.assert_array_equal(X.balance_income_ratio,X.balance/(X.monthly_ir+1))
            for key,val in [("gender",d.gender.map({"male":"female","female":"male"})),("age",np.where(d.age>=50,30,60))]:
                pd.testing.assert_frame_equal(X,controlled(d.assign(**{key:val}),c,seed),check_exact=True)
            a=d.iloc[tr]
            audit=p.release_features(d.drop(columns=["age","gender"]),c,seed,.01).iloc[tr].copy()
            for col in ["id","origin_province","exit"]:
                audit[col]=a[col]
            for target,y in ys.items():
                for col in audit:
                    proxy.append(inspect_train(audit[col],y.iloc[tr],target,seed,c,col))
            for learner in ("LR","HGB"):
                enc.append(encoder_check(old,tr,va,ys["gender_female"],seed,c,learner))
                proc=ev.make_model(X.iloc[tr],learner,seed)[0].fit(X.iloc[tr])
                assert list(proc.feature_names_in_)==fields
                assert proc.named_transformers_["numerical"][-1].n_samples_seen_==48000
            tests.append(dict(seed=seed,condition=c,train=48000,validation=16000,test_structure_only=16000,
                split_disjoint_order=True,schema=True,ratio_exact=True,b1_retained_exact=True,gender_flip=True,
                age_flip=True,train_only_preprocessing=True,no_embeddings=True,
                digital_equals_active=(a.digital_behavior.eq("mobile")==a.active_member).all(),
                min_age_by_job=a.groupby("occupation").age.min().max(),max_age_by_job=a.groupby("occupation").age.max().min()))
            plans.append((seed,c,X,tr,va))
            print("preflight",seed,c,flush=True)
    save(enc,"categorical_encoder_audit")
    save(proxy,"proxy_audit")
    save(tests,"leakage_tests")
    meta.update(status="preflight_passed",before_fit_utc=datetime.now(timezone.utc).isoformat())
    record()
    rows=[]
    for seed,c,X,tr,va in plans:
        for target,y in ys.items():
            for learner in ("LR","HGB"):
                model=ev.make_model(X.iloc[tr],learner,seed)
                model.fit(X.iloc[tr],y.iloc[tr])
                assert model[0].named_transformers_["numerical"][-1].n_samples_seen_==len(tr)
                prob=model.predict_proba(X.iloc[va])[:,1]
                assert np.isfinite(prob).all() and 0<=prob.min()<=prob.max()<=1
                labels=y.iloc[va].to_numpy()
                th=ev.choose_threshold(labels,prob)
                m=ev.measure(labels,prob,th)
                m.update(accuracy=np.mean((prob>=th)==labels),predicted_positive_rate=np.mean(prob>=th),
                         probability_std=np.std(prob,ddof=0))
                rows.append(dict(seed=seed,condition=c,target=target,learner=learner,**m))
                print(seed,c,target,learner,m["roc_auc"],flush=True)
    frame=pd.DataFrame(rows)
    keys=["target","learner","condition"]
    assert len(frame)==24 and frame.groupby(keys).seed.nunique().eq(3).all()
    save(frame,"validation_metrics")
    summary=frame.groupby(keys)[list(m)].agg(["mean","std"])
    summary.columns=[k+"_"+v for k,v in summary.columns]
    save(summary.reset_index(),"validation_summary")
    base=pd.read_csv(ref)
    base["accuracy"]=(base.tp+base.tn)/16000
    base["predicted_positive_rate"]=(base.tp+base.fp)/16000
    both=base.merge(frame,on=keys+["seed"],suffixes=("_b1_cloud","_b1_1"),validate="one_to_one")
    assert len(both)==24
    for col in list(m):
        if col in base:
            both[col+"_change"]=both[col+"_b1_1"]-both[col+"_b1_cloud"]
    save(both,"b1_vs_b1_1")
    pairs=frame.pivot(index=["target","learner","seed"],columns="condition",values="roc_auc")
    pairs["delta"]=pairs.full-pairs.raw
    save(pairs.reset_index(),"paired_auc")
    assert hashes=={str(f):b.sha(f) for f in files}
    meta.update(status="complete",fits=len(rows),elapsed_seconds=time.monotonic()-start)
    record()

if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()

