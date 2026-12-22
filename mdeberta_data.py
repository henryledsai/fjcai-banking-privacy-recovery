from pathlib import Path
import hashlib,json,re,time
from functools import lru_cache
from types import SimpleNamespace
import numpy as np,pandas as pd

from transformers import AutoTokenizer
import sentencepiece as sp
import phobert_pilot as p
from phobert_serialization import check_columns,field_text
from protocol import DATASET, HCMC, IDENTITY,LABELS
M=Path('runs/mdeberta_prepare_42/model')
D=Path('runs/mdeberta_prepare_42')
REV='a0484667b22365f84929a935b5e50a51f71f159d'
PARTS=['train','validation','test']
def save(f,x):f.write_text(json.dumps(x,indent=2,ensure_ascii=False,default=str),encoding='utf8')
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def tokenizer():
    t=AutoTokenizer.from_pretrained(M,use_fast=False,local_files_only=True,trust_remote_code=False)
    print(type(t).__name__,t.vocab_size,len(t),t.all_special_ids,flush=True)
    assert not t.is_fast and t.vocab_size==250101 and len(t)<=251000 and (t.cls_token_id,t.pad_token_id,t.sep_token_id,t.unk_token_id)==(1,0,2,3) and t.padding_side=='right'
    assert not t.do_lower_case and not t.split_by_punct
    t.model_max_length=512
    return t

SER='V2 field_text, original text, no word segmentation, DebertaV2Tokenizer (SentencePiece spm.model), CLS + 26 x (content SEP), right padding, no truncation'
MODEL='microsoft/mdeberta-v3-base'
import sys,os,msvcrt
def text(v):return field_text(v,lambda s:s)
def read(f):return json.loads(f.read_bytes())
def data(seed):
    assert seed in (42,43,44)
    y,parts,frames,meta=p.matched_data(SimpleNamespace(seed=seed,smoke=False,medium=False,baseline=Path('runs/final_reconstruction'),data=DATASET))
    meta['serialization']=SER
    assert list(map(len,parts))==[48000,16000,16000]
    assert np.array_equal(y,pd.read_csv(DATASET).origin_province.eq(HCMC).astype(int))
    split=pd.concat([pd.DataFrame(dict(seed=seed,partition=k,row_index=i)) for k,i in zip(PARTS,parts)],ignore_index=True)
    for frame in frames.values():
        assert frame.index.equals(pd.RangeIndex(80000)) and list(frame)==meta['feature_order']
    return y,parts,frames,split,meta

def encode(frame,c,t):
    check_columns(frame.columns)
    direct=sp.SentencePieceProcessor(model_file=str(M/'spm.model'))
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
            assert ids==direct.encode(batch,out_type=int,num_threads=4)
            codes.update(zip(batch,map(tuple,ids)))
        unk=0;length=[]
        for row,s in zip(rows,strings):
            v=codes[s]
            assert len(v) and not set(v)&{t.cls_token_id,t.sep_token_id,t.pad_token_id,t.mask_token_id}
            row.extend(v);row.append(t.sep_token_id)
            unk+=v.count(t.unk_token_id);length.append(len(v))
        stats.append(dict(condition=c,field=col,source_unique=len(values),text_unique=len(unique),encoded_unique=len(set(codes.values())),unknown_tokens=unk,tokens=sum(length),minimum=min(length),mean=np.mean(length),maximum=max(length)))
    return rows,stats

def tag(seed,c):return 'raw' if c=='raw' else f'full_{seed}'
def ids(d,c):
    seed=int(d.name[-2:])
    k=tag(seed,c)
    f=D/(k+'.npz')
    assert sha(f)==read(D/(k+'.json'))['sha256']
    with np.load(f) as z:return z['ids'],z['offset']
def prepare():
    lock=(D/'prepare.lock').open('a+b')
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    if (D/'run.json').exists():return
    (D/'pid.txt').write_text(str(os.getpid()))
    tok=tokenizer()
    stats=[];rows_out=[]
    for seed in (42,43,44):
        y,parts,frames,split,meta=data(seed)
        pd.testing.assert_frame_equal(split,pd.read_csv('runs/final_reconstruction/split_indices.csv').query('seed==@seed').reset_index(drop=True))
        if seed==42:
            ref=meta
            raw=frames['raw']
        else:
            pd.testing.assert_frame_equal(frames['raw'],raw,check_exact=True)
        for c in ['raw','full']:
            key=tag(seed,c)
            print(seed,c,flush=True)
            save(D/'progress.json',dict(stage='tokenization',seed=seed,condition=c,pid=os.getpid()))
            tic=time.perf_counter()
            rows,info=encode(frames[c],c,tok)
            secs=time.perf_counter()-tic
            lens=np.array(list(map(len,rows)))
            assert all(row.count(tok.sep_token_id)==26 for row in rows)
            flat=np.fromiter((v for row in rows for v in row),dtype=np.int32)
            offset=np.r_[0,lens.cumsum()]
            f=D/(key+'.npz')
            if not f.exists():
                np.savez_compressed(D/'temp.npz',ids=flat,offset=offset)
                (D/'temp.npz').rename(f)
            else:
                with np.load(f) as z:assert np.array_equal(flat,z['ids']) and np.array_equal(offset,z['offset'])
            rec=D/(key+'.json')
            if not rec.exists():save(rec,dict(sha256=sha(f),key=key))
            assert read(rec)['sha256']==sha(f)
            stats.extend(dict(seed=seed,**v) for v in info)
            totals=dict(seed=seed,condition=c,total=int(lens.sum()),mean=lens.mean(),maximum=int(lens.max()),p95=np.percentile(lens,95),p99=np.percentile(lens,99),unknown=int((flat==tok.unk_token_id).sum()),unknown_rate=float((flat==tok.unk_token_id).mean()),over256=int((lens>256).sum()),truncation_rate=0,distinct=len({tuple(r) for r in rows}),collisions=sum(v['source_unique']-v['encoded_unique'] for v in info),seconds=secs,sha256=sha(f))
            rows_out.append(totals)
            print(totals,flush=True)
            del rows
    pd.DataFrame(stats).to_csv(D/'fields.csv',index=False)
    pd.DataFrame(rows_out).to_csv(D/'lengths.csv',index=False)
    ok=all(r['unknown']==r['over256']==r['collisions']==0 and r['distinct']==80000 for r in rows_out)
    save(D/'run.json',dict(**ref,status='passed' if ok else 'review',revision=REV,model=MODEL,special=dict(zip(tok.all_special_tokens,tok.all_special_ids)),vocab=tok.vocab_size,with_added=len(tok),tokenizer=type(tok).__name__,source=sha(Path(__file__)),lengths=rows_out))
    save(D/'progress.json',dict(stage='passed' if ok else 'review',pid=os.getpid()))
if __name__=='__main__':prepare()
