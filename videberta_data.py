from pathlib import Path
import hashlib,json,re,time
from functools import lru_cache
from types import SimpleNamespace
import numpy as np,pandas as pd
from pyvi import ViTokenizer
from transformers import AutoTokenizer
from tokenizers import Tokenizer
import phobert_pilot as p
from phobert_serialization import check_columns,field_text
from protocol import DATASET, HCMC, IDENTITY,LABELS
M=Path('.venv-videberta/model')
D=Path('runs/videberta_prepare_42')
REV='a27c8175098cc2b2b55585763fe26c60b117804c'
PARTS=['train','validation','test']
def save(f,x):f.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str),encoding='utf8')
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def tokenizer():
    t=AutoTokenizer.from_pretrained(M,local_files_only=True,trust_remote_code=False)
    assert t.is_fast and len(t)==128000 and t.padding_side=='right'
    return t
@lru_cache(maxsize=20000)
def segment(v):
    if re.fullmatch(r'[0-9a-f]{32}|[+-]?[0-9.]+([Ee][+-]?\d+)?',v):return v
    return ViTokenizer.tokenize(v)
def text(v):return field_text(v,segment)
def data(mode='prepare'):
    y,idx,frames,meta=p.matched_data(SimpleNamespace(seed=42,smoke=mode=='smoke',medium=mode=='medium',baseline=Path('runs/final_reconstruction'),data=DATASET))
    ref=json.loads(Path('runs/phobert_official_seed42/run.json').read_bytes())
    for k in ['dataset_sha256','baseline_split_sha256','feature_order','sigma','noise_scheme']:assert meta[k]==ref[k]
    assert np.array_equal(y,pd.read_csv(DATASET).origin_province.eq(HCMC).astype(int))
    assert not set(meta['feature_order'])&set(IDENTITY+LABELS)
    split=pd.concat([pd.DataFrame(dict(seed=42,partition=k,row_index=i)) for k,i in zip(PARTS,idx)],ignore_index=True)
    assert split.row_index.nunique()==len(split)
    for source in dict(prepare=['phobert_official_seed42'],smoke=['phobert_smoke_42_v2','phobert_stability/smoke'],medium=['phobert_medium_pilot_42'])[mode]:
        pd.testing.assert_frame_equal(split,pd.read_csv(Path('runs')/source/'split_indices.csv'))
    meta['serialization']='PyVi, ViDeBERTa Unigram, CLS + 26 x (content SEP), V2 field_text, no truncation'
    meta.update(revision=REV,model='Fsoft-AIC/videberta-base',mode=mode,sizes=list(map(len,idx)))
    return y,idx,frames,split,meta
def encode(frame,c,t):
    check_columns(frame.columns)
    direct=Tokenizer.from_file(str(M/'tokenizer.json'))
    rows=[[t.cls_token_id] for _ in range(len(frame))]
    stats=[]
    for col in frame:
        series=frame[col]
        values=series.drop_duplicates().tolist()
        mapping={v:text(v) for v in values if not pd.isna(v)}
        strings=[mapping[v] if not pd.isna(v) else 'missing' for v in series.tolist()]
        unique=list(dict.fromkeys(strings))
        codes={}
        for i in range(0,len(unique),2048):
            batch=unique[i:i+2048]
            ids=t(batch,add_special_tokens=False,truncation=False,return_attention_mask=False,return_token_type_ids=False).input_ids
            assert ids==[b.ids for b in direct.encode_batch(batch,add_special_tokens=False)]
            codes.update(zip(batch,map(tuple,ids)))
        unk=0;length=[]
        for row,s in zip(rows,strings):
            v=codes[s]
            assert len(v) and not set(v)&{t.cls_token_id,t.sep_token_id,t.pad_token_id,t.mask_token_id}
            row.extend(v);row.append(t.sep_token_id)
            unk+=v.count(t.unk_token_id);length.append(len(v))
        stats.append(dict(condition=c,field=col,source_unique=len(values),text_unique=len(unique),encoded_unique=len(set(codes.values())),unknown_tokens=unk,tokens=sum(length),minimum=min(length),mean=np.mean(length),maximum=max(length)))
    return rows,stats
def prepare():
    tic=time.perf_counter()
    t=tokenizer()
    y,idx,frames,split,meta=data()
    split.to_csv(D/'split_indices.csv',index=False,mode='x')
    stats=[];seq=[]
    for c,frame in frames.items():
        print('Encoding',c,flush=True)
        rows,info=encode(frame,c,t)
        stats.extend(info)
        lens=np.array(list(map(len,rows)))
        seq.append(dict(condition=c,n=len(rows),min=lens.min().item(),mean=lens.mean(),p95=np.percentile(lens,95),p99=np.percentile(lens,99),maximum=lens.max().item(),above256=int((lens>256).sum()),above512=int((lens>512).sum()),unique_sequences=len({tuple(v) for v in rows})))
        assert all(row.count(t.sep_token_id)==26 for row in rows)
        with (D/(c+'.npz')).open('xb') as f:np.savez_compressed(f,ids=np.fromiter((v for r in rows for v in r),dtype=np.int32),offset=np.r_[0,lens.cumsum()])
        del rows
    pd.DataFrame(stats).to_csv(D/'fields.csv',index=False,mode='x')
    pd.DataFrame(seq).to_csv(D/'lengths.csv',index=False,mode='x')
    meta.update(seconds=time.perf_counter()-tic,special=dict(zip(t.all_special_tokens,t.all_special_ids)),tokenizer=type(t).__name__,hashes={f.name:sha(f) for f in D.glob('*.npz')},lengths=seq)
    save(D/'run.json',meta)
    print(seq)
if __name__=='__main__':prepare()
