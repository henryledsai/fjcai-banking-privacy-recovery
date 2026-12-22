from mdeberta_data import *
import torch,hashlib,ctypes,transformers
from transformers import AutoModel
import gc
S=Path('runs/mdeberta_smoke_42')
def peak_ram():
    buf=(ctypes.c_size_t*12)()
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(buf),ctypes.sizeof(buf))
    return buf[1]/2**20
def checksum(m):
    h=hashlib.sha256()
    for t in m.parameters():h.update(t.detach().cpu().numpy().tobytes())
    return h.hexdigest()
@torch.inference_mode()
def smoke():
    assert __debug__ and torch.cuda.is_available()
    lock=(S/'runner.lock').open('a+b')
    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    if (S/'run.json').exists():return
    (S/'pid.txt').write_text(str(os.getpid()))
    save(S/'progress.json',dict(stage='loading',pid=os.getpid()))
    meta=read(D/'source.json')
    assert meta['sha']==REV and meta['id']==MODEL
    files={f.name:sha(f) for f in M.iterdir() if f.is_file()}
    assert files['pytorch_model.bin']==next(x['lfs']['sha256'] for x in meta['siblings'] if x['rfilename']=='pytorch_model.bin')
    tok=tokenizer()
    m,info=AutoModel.from_pretrained(M,local_files_only=True,trust_remote_code=False,use_safetensors=False,weights_only=True,output_loading_info=True)
    assert not info['missing_keys'] and not info['mismatched_keys'] and not info['error_msgs']
    assert not hasattr(m,'classifier') and getattr(m,'pooler',None) is None
    sf=torch.load(M/'pytorch_model.bin',map_location='cpu',weights_only=True)
    count=sum(v.numel() for v in sf.values() if torch.is_tensor(v))
    for k,v in m.named_parameters():
        val=sf.get('deberta.'+k,sf.get(k))
        assert val is not None and torch.equal(v,val.float()), k
    del sf
    gc.collect()
    m.requires_grad_(False).eval().cuda()
    assert not any(v.requires_grad for v in m.parameters())
    bh=checksum(m)
    print(type(m).__name__,count,bh)
    costs=[]
    _,_,frames,_,_=data(42)
    for c in ['raw','full']:
        flat,offset=ids(S,c)
        idx=np.arange(16)
        rows,_=encode(frames[c].iloc[idx],c,tok)
        assert rows==[flat[offset[i]:offset[i+1]].tolist() for i in idx]
        batch=tok.pad([dict(input_ids=r) for r in rows],padding=True,return_tensors='pt').to('cuda')
        x=batch.input_ids
        mask=batch.attention_mask.bool()
        keep=mask & x.ne(tok.cls_token_id) & x.ne(tok.sep_token_id)
        assert torch.equal(mask,x.ne(tok.pad_token_id)) and (~mask).any() and (keep.sum(1)==mask.sum(1)-27).all()
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        tic=time.perf_counter()
        h=m(**batch).last_hidden_state
        torch.cuda.synchronize()
        seconds=time.perf_counter()-tic
        assert h.shape==(*x.shape,768) and torch.isfinite(h).all() and h.dtype==torch.float32 and not h.requires_grad
        assert torch.equal(h,m(**batch).last_hidden_state)
        mean=(h*keep.unsqueeze(-1)).sum(1)/keep.sum(1,keepdim=True)
        assert torch.allclose(mean,torch.stack([a[b].mean(0) for a,b in zip(h,keep)]),atol=1e-5)
        i=int(mask.sum(1).argmin())
        n=int(mask[i].sum())
        single=m(input_ids=x[i:i+1,:n],attention_mask=batch.attention_mask[i:i+1,:n]).last_hidden_state[0]
        err=(single-h[i,:n]).abs().max().item()
        # Isolate padding content from changes in matrix dimensions.
        alt=x.clone()
        alt[~mask]=int(x[0,1])
        assert torch.equal(h[mask],m(input_ids=alt,attention_mask=batch.attention_mask).last_hidden_state[mask])
        def pooled(a):
            return torch.stack([a[0],a[keep[i,:n]].mean(0)])
        pe=(pooled(single)-pooled(h[i,:n])).abs().amax(dim=1).tolist()
        rel=float((single-h[i,:n]).norm()/single.norm())
        print(c,'max',err,'relative',rel,'pool',pe,flush=True)
        assert all(torch.isfinite(single).flatten().cpu().numpy())
        assert rel<1e-4
        assert torch.allclose(pooled(single),pooled(h[i,:n]),atol=1e-4,rtol=1e-4)
        costs.append(dict(condition=c,shape=list(h.shape),seconds=seconds,peak_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,pad_error=err,pool_error=pe,relative_error=rel,masked_change=0,repeat_error=0))
    assert checksum(m)==bh
    # CPU reference in double on the same first 16 rows. Keep original CUDA weights unchanged.
    after=checksum(m)
    params=sum(v.numel() for v in m.parameters())
    emb=sum(v.numel() for v in m.embeddings.parameters())
    enc=sum(v.numel() for v in m.encoder.parameters())
    arch=type(m).__name__
    del m
    torch.cuda.empty_cache()
    torch.set_num_threads(4)
    ref=AutoModel.from_pretrained(M,local_files_only=True,trust_remote_code=False,use_safetensors=False,weights_only=True).requires_grad_(False).eval()
    assert checksum(ref)==bh
    ref.double()
    for rec in costs:
        c=rec['condition']
        rows,_=encode(frames[c].iloc[:16],c,tok)
        b=tok.pad([dict(input_ids=r) for r in rows],padding=True,return_tensors='pt')
        n,i=min((len(r),i) for i,r in enumerate(rows))
        h=ref(**b).last_hidden_state[i,:n]
        u=ref(input_ids=b.input_ids[i:i+1,:n],attention_mask=b.attention_mask[i:i+1,:n]).last_hidden_state[0]
        rec['fp64_pad_error']=float((h-u).abs().max())
        print(c,'fp64',rec['fp64_pad_error'])
        assert rec['fp64_pad_error']<1e-7
    del ref
    result=dict(embedding=emb,encoder=enc,unused=info['unexpected_keys'],serialization=SER,revision=REV,model=MODEL,sha256=files,backbone=bh,after=after,stored=count,parameters=params,architecture=arch,tokenizer=type(tok).__name__,gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,torch=torch.__version__,transformers=transformers.__version__,costs=costs,peak_ram_mib=peak_ram(),status='passed')
    save(D/'model.json',result)
    save(S/'run.json',result)
    save(S/'progress.json',dict(stage='complete',pid=os.getpid()))
    print(costs)
if __name__=='__main__':smoke()
