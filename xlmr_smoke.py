from xlmr_data import *
import torch,hashlib,ctypes,transformers
from transformers import AutoModel
from safetensors import safe_open
S=Path('runs/xlmr_smoke_42')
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
    assert files['model.safetensors']==next(x['lfs']['sha256'] for x in meta['siblings'] if x['rfilename']=='model.safetensors')
    tok=tokenizer()
    m,info=AutoModel.from_pretrained(M,local_files_only=True,trust_remote_code=False,use_safetensors=True,add_pooling_layer=False,output_loading_info=True)
    assert not info['missing_keys'] and not info['mismatched_keys'] and not info['error_msgs']
    assert not hasattr(m,'classifier') and m.pooler is None
    with safe_open(M/'model.safetensors',framework='pt') as sf:
        count=sum(int(np.prod(sf.get_slice(k).get_shape())) for k in sf.keys())
        for k,v in m.named_parameters():assert torch.equal(v,sf.get_tensor('roberta.'+k))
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
        assert torch.allclose(single,h[i,:n],atol=1e-4,rtol=1e-4),err
        costs.append(dict(condition=c,shape=list(h.shape),seconds=seconds,peak_mib=torch.cuda.max_memory_allocated()/2**20,reserved_mib=torch.cuda.max_memory_reserved()/2**20,pad_error=err,repeat_error=0))
    assert checksum(m)==bh
    result=dict(sha256=files,backbone=bh,after=checksum(m),stored=count,parameters=sum(v.numel() for v in m.parameters()),architecture=type(m).__name__,tokenizer=type(tok).__name__,gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,torch=torch.__version__,transformers=transformers.__version__,costs=costs,peak_ram_mib=peak_ram(),status='passed')
    save(D/'model.json',result)
    save(S/'run.json',result)
    save(S/'progress.json',dict(stage='complete',pid=os.getpid()))
    print(costs)
if __name__=='__main__':smoke()
