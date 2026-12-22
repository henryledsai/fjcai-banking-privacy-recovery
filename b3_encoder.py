from b3_common import *
import gc,importlib
import torch
from transformers import AutoModel,AutoTokenizer
import phobert_serialization as ph

def pho(x,c,t):
    rows=[[t.cls_token_id] for _ in range(len(x))]
    stats=[]
    for col in x:
        values=x[col].tolist()
        mapping={v:ph.field_text(v,ph.segment_vi) for v in x[col].drop_duplicates().tolist()}
        codes={s:ph.field_ids(s,t) for s in set(mapping.values())}
        lengths=[]; unk=0
        for row,v in zip(rows,values):
            seq=codes[mapping[v]]
            assert not set(seq)&{t.pad_token_id,t.mask_token_id}
            row.extend(seq);row.append(t.sep_token_id)
            unk+=seq.count(t.unk_token_id);lengths.append(len(seq))
        stats.append(dict(condition=c,field=col,source_unique=len(mapping),text_unique=len(codes),
                          encoded_unique=len(set(codes.values())),unknown_tokens=unk,tokens=sum(lengths),
                          minimum=min(lengths),mean=np.mean(lengths),maximum=max(lengths)))
    return rows,stats

def encode(f,t,adapter,name,d):
    x=frame(name)
    start=time.perf_counter()
    rows,stats=adapter(x,name,t)
    assert len(rows)==80000 and len(stats)==14
    sample=np.r_[0:32,4000:4016,79984:80000]
    if f=='phobert':
        assert ph.encode_rows(x,sample,t)[0]==[rows[i] for i in sample]
    for k in ['age','gender','full_name']:
        z=pd.read_pickle(R/f'{name}_{k}_check.pkl')
        assert adapter(z,name,t)[0]==rows[:32]
    assert adapter(x.iloc[sample[::-1]],name,t)[0]==[rows[i] for i in sample[::-1]]
    lengths=np.array(list(map(len,rows)))
    assert lengths.max()<=256 and all(v[0]==t.cls_token_id and v[-1]==t.sep_token_id and v.count(t.sep_token_id)==14 for v in rows)
    distinct=len({tuple(v) for v in rows})
    actual=len(x.drop_duplicates())
    assert distinct<=actual
    diag=dict(family=f,representation=name,source_rows_unique=actual,token_rows_unique=distinct,
        merged=actual-distinct,source_duplicate_rows=len(rows)-actual,mean_length=lengths.mean(),
        max_length=int(lengths.max()),min_length=int(lengths.min()),truncation_rate=0,
        unknown_rate=sum(j['unknown_tokens'] for j in stats)/sum(j['tokens'] for j in stats),
        id_sha256=hashlib.sha256(np.concatenate([np.asarray(v,dtype=np.int32) for v in rows]).tobytes()).hexdigest(),
        tokenizer=type(t).__name__,special_ids=t.all_special_ids,mutation_ids_equal=True,
        encode_seconds=time.perf_counter()-start)
    csv(d/'fields.csv',stats)
    put(d/'serialization.json',diag)
    return rows,diag

@torch.inference_mode()
def forward(m,t,rows):
    batch=t.pad([dict(input_ids=v) for v in rows],padding=True,return_tensors='pt')
    x=batch.input_ids
    mask=batch.attention_mask.bool()
    assert x.shape[1]<=256 and torch.equal(mask,x.ne(t.pad_token_id)) and (mask[:,1:]<=mask[:,:-1]).all()
    assert x[:,0].eq(t.cls_token_id).all() and x.eq(t.sep_token_id).sum(1).eq(14).all()
    keep=mask & x.ne(t.cls_token_id) & x.ne(t.sep_token_id)
    assert (keep.sum(1)==mask.sum(1)-15).all() and (keep.sum(1)>=14).all()
    h=m(**batch.to('cuda')).last_hidden_state
    assert not h.requires_grad and h.dtype==torch.float32
    keep=keep.to('cuda')
    return [h[:,0].cpu().numpy(),((h*keep.unsqueeze(-1)).sum(1)/keep.sum(1,keepdim=True)).cpu().numpy()]

def block(m,t,rows,bs):
    arr=[[],[]]
    for i in range(0,len(rows),bs):
        for a,v in zip(arr,forward(m,t,rows[i:i+bs])):a.append(v)
    vs=[np.concatenate(a) for a in arr]
    repeat=forward(m,t,rows[:bs])
    err=max(float(np.abs(v[:bs]-u).max()) for v,u in zip(vs,repeat))
    assert err<1e-5
    return vs,err

def run(f):
    cfg=conf()['models'][f]
    folder=R/f
    base=A.index(f)*22
    if (folder/'backbone.json').exists():
        old=read(folder/'backbone.json')
        assert old['before']==old['after']==cfg['backbone']
        check(old['records'])
        return
    state('loading',base,family=f)
    check(cfg['files'])
    torch.manual_seed(42)
    assert torch.cuda.is_available()
    if f=='phobert':
        t=AutoTokenizer.from_pretrained(cfg['checkpoint'],revision=cfg['revision'],local_files_only=True)
        assert type(t).__name__=='PhobertTokenizer'
        adapter=pho
    else:
        mod=importlib.import_module(f+'_data')
        assert mod.REV==cfg['revision']
        t=mod.tokenizer()
        adapter=mod.encode
    assert t.padding_side=='right'
    opts={'add_pooling_layer':False} if f in ['phobert','xlmr'] else {}
    m,info=AutoModel.from_pretrained(cfg['directory'],local_files_only=True,trust_remote_code=False,
        output_loading_info=True,weights_only=True,use_safetensors=f=='xlmr',**opts)
    assert not info['missing_keys'] and not info['mismatched_keys'] and not hasattr(m,'classifier') and getattr(m,'pooler',None) is None
    m.requires_grad_(False).eval().cuda()
    assert not any(v.requires_grad for v in m.parameters()) and not any(l.training for l in m.modules())
    before=digest(m)
    assert before==cfg['backbone']
    bs=16
    for j,name in enumerate(T):
        d=folder/name
        d.mkdir(exist_ok=True)
        state('serialization',base+5*j,family=f,representation=name)
        rows,diag=encode(f,t,adapter,name,d)
        for a in range(0,80000,4000):
            rec=d/f'{a}.json'
            if rec.exists():
                old=read(rec)
                assert old['ids']==diag['id_sha256'] and old['backbone']==before
                for key,val in old['hash'].items():assert sha(d/f'{a}_{key}.npy')==val
                continue
            torch.cuda.reset_peak_memory_stats()
            start=time.perf_counter()
            while True:
                try:
                    vs,err=block(m,t,rows[a:a+4000],bs)
                    break
                except torch.cuda.OutOfMemoryError:
                    if bs==1:raise
                    bs//=2
                    print('CUDA OOM, next batch',bs,flush=True)
                gc.collect();torch.cuda.empty_cache()
            elapsed=time.perf_counter()-start
            h={}
            for key,v in zip(['first','mean'],vs):
                assert v.shape==(4000,768) and v.dtype==np.float32 and np.isfinite(v).all()
                file=d/f'{a}_{key}.npy'
                np.save(file,v)
                h[key]=sha(file)
            put(rec,dict(offset=a,stop=a+4000,batch=bs,seconds=elapsed,repeat_max=err,
                ids=diag['id_sha256'],hash=h,backbone=before,peak_ram_mib=ram(),
                allocated_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20))
            state('embedding',base+5*j+5*(a+4000)/80000,family=f,representation=name,rows=a+4000)
        del rows
        gc.collect()
    after=digest(m)
    assert before==after
    put(folder/'backbone.json',dict(before=before,after=after,records=hashes(folder.glob('*/*.json')),peak_ram_mib=ram()))
    del m
    torch.cuda.empty_cache()

if __name__=='__main__':
    with mutex('worker.lock'):run(sys.argv[1])

