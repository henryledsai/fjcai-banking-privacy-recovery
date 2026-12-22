from b34_common import *
from b3_encoder import pho,AutoModel,AutoTokenizer,torch,importlib,ph
import transformers,sklearn

def setup(f):
    c=models[f];check(c['files'])
    torch.manual_seed(42)
    env=[torch.__version__,transformers.__version__,sklearn.__version__,torch.cuda.get_device_name()]
    assert torch.cuda.is_available() and env==c['environment'][:4] and sys.version_info[:2]==(3,12)
    if f=='phobert':
        tok=AutoTokenizer.from_pretrained(c['checkpoint'],revision=c['revision'],local_files_only=True)
        adapter=pho
    else:
        mod=importlib.import_module(f+'_data')
        assert mod.REV==c['revision']
        tok=mod.tokenizer();adapter=mod.encode
    assert tok.padding_side=='right' and type(tok).__name__==load(R/'serialization_diagnostics.csv').query('family==@f').tokenizer.iloc[0]
    opts={'add_pooling_layer':False} if f in ['phobert','xlmr'] else {}
    m,info=AutoModel.from_pretrained(c['directory'],local_files_only=True,trust_remote_code=False,output_loading_info=True,weights_only=True,use_safetensors=f=='xlmr',**opts)
    assert not info['missing_keys'] and not info['mismatched_keys'] and not hasattr(m,'classifier') and getattr(m,'pooler',None) is None
    m.requires_grad_(False).eval().cuda()
    assert not any(v.requires_grad for v in m.parameters()) and not any(v.training for v in m.modules())
    assert digest(m)==c['backbone']
    print(f,env,torch.cuda.mem_get_info(),flush=True)
    return m,tok,adapter,env

@torch.inference_mode()
def forward(m,t,rows,k,smoke=None):
    batch=t.pad([dict(input_ids=v) for v in rows],padding=True,return_tensors='pt').to(next(m.parameters()).device)
    x=batch.input_ids;mask=batch.attention_mask.bool()
    assert x.shape[1]<=256 and torch.equal(mask,x.ne(t.pad_token_id)) and (mask[:,1:]<=mask[:,:-1]).all()
    assert x[:,0].eq(t.cls_token_id).all() and x.eq(t.sep_token_id).sum(1).eq(k).all()
    keep=mask & x.ne(t.cls_token_id) & x.ne(t.sep_token_id)
    assert (keep.sum(1)==mask.sum(1)-k-1).all() and (keep.sum(1)>=k).all()
    h=m(**batch).last_hidden_state
    assert not h.requires_grad and (h.dtype==torch.float32 or smoke=='double')
    out=torch.stack([h[:,0],(h*keep.unsqueeze(-1)).sum(1)/keep.sum(1,keepdim=True)])
    if smoke:
        assert torch.isfinite(h).all()
        i=int(mask.sum(1).argmin());n=int(mask[i].sum())
        single=m(input_ids=x[i:i+1,:n],attention_mask=batch.attention_mask[i:i+1,:n]).last_hidden_state[0]
        diff=single-h[i,:n]
        err=float(diff.abs().max());rel=float(diff.norm()/single.norm())
        if smoke=='double':
            assert err<1e-7,err
            return err
        pooled=torch.stack([single[0],single[keep[i,:n]].mean(0)])
        pe=float((pooled-out[:,i]).abs().max())
        assert torch.allclose(pooled,out[:,i],atol=1e-4,rtol=1e-4),(pe,rel)
        if smoke=='mdeberta':
            alt=x.clone();alt[~mask]=int(x[0,1])
            assert rel<1e-4 and torch.equal(h[mask],m(input_ids=alt,attention_mask=batch.attention_mask).last_hidden_state[mask])
        elif smoke=='xlmr':assert torch.allclose(single,h[i,:n],atol=1e-4,rtol=1e-4),err
        return dict(max_error=err,relative=rel,pooled=pe)
    return out.cpu().numpy()

def chunk(m,t,rows,k,bs):
    v=np.concatenate([forward(m,t,rows[i:i+bs],k) for i in range(0,len(rows),bs)],axis=1)
    repeat=np.concatenate([forward(m,t,rows[i:i+bs],k) for i in range(0,16,bs)],axis=1)
    err=float(abs(v[:,:16]-repeat).max())
    assert v.shape==(2,len(rows),768) and np.isfinite(v).all() and err<1e-5
    return v,err

def smoke(f):
    m,t,adapter,env=setup(f)
    results={};cpu=[]
    d,tr,_=pilot.inputs(42)
    # Only the training subset enters release, serialization and the smoke probe.
    d=d.loc[np.sort(tr)];ix=tr[:256]
    for y in Y:
        result=[]
        try:
            for c in ['raw','full']:
                cols=schema[y];k=len(cols)
                a=pilot.design(d,tr,np.array([],dtype=int),42,c,y,cols).loc[ix]
                alt=pilot.design(d.assign(**{y:'removed' if y=='occupation' else 0}),tr,np.array([],dtype=int),42,c,y,cols).loc[ix]
                pd.testing.assert_frame_equal(a,alt,check_exact=True)
                rows,_=adapter(a,c,t)
                assert rows==adapter(alt.reset_index(drop=True),c,t)[0]
                pad=forward(m,t,rows[:16],k,f)
                v,err=chunk(m,t,rows,k,16)
                target=labels(y,42,d.loc[ix]);n=len(cfg['classes']['42']['labels'][y])
                assert set(target[:192])==set(range(n))
                for z in v:
                    probe=lr(f,42).fit(z[:192].astype(float),target[:192])
                    p=probe.predict_proba(z[192:].astype(float))
                    assert list(probe.classes_)==list(range(n)) and p.shape==(64,n) and np.isfinite(p).all() and np.max(abs(p.sum(1)-1))<=1e-6
                result.append(dict(condition=c,classes=n,shape=list(v.shape),padding=pad,repeat=err))
                if f=='mdeberta':cpu.append((rows[:16],k,result[-1]))
            results[y]=result
            print('smoke',y,result,flush=True)
        except Exception:
            traceback.print_exc()
    after=digest(m);assert after==models[f]['backbone']
    if cpu:
        m.cpu().double()
        for rows,k,item in cpu:item['fp64']=forward(m,t,rows,k,'double')
    for y,z in results.items():
        put(smoke_path(f,y),dict(family=f,target=y,train_only=True,env=env,python=platform.python_version(),before=models[f]['backbone'],after=after,checks=z,utc=now(),allocated=torch.cuda.max_memory_allocated()/2**20))
    assert len(results)==3

def encode(f,y,m,t,adapter):
    folder=cert(f,y).parent
    if cert(f,y).exists():check(read(cert(f,y))['files']);return
    bs=16
    for name in T:
        d=folder/name;d.mkdir(parents=True,exist_ok=True)
        if (d/'complete.json').exists():check(read(d/'complete.json')['files']);continue
        update('serialize',family=f,target=y,representation=name)
        x=pd.read_pickle(inputpath(y,name));k=len(schema[y])
        assert list(x)==schema[y] and x.index.equals(pd.RangeIndex(80000)) and y not in x
        start=time.perf_counter()
        rows,stats=adapter(x,name,t)
        assert len(stats)==k and len(rows)==80000
        sample=np.r_[0:32,4000:4016,79984:80000]
        assert adapter(x.iloc[sample[::-1]].reset_index(drop=True),name,t)[0]==[rows[i] for i in sample[::-1]]
        if f=='phobert':assert ph.encode_rows(x,sample,t)[0]==[rows[i] for i in sample]
        lengths=np.array(list(map(len,rows)))
        assert lengths.max()<=256 and all(r.count(t.sep_token_id)==k and r[-1]==t.sep_token_id for r in rows)
        actual=len(x.drop_duplicates());distinct=len({tuple(r) for r in rows})
        unk=sum(j['unknown_tokens'] for j in stats)/sum(j['tokens'] for j in stats)
        if f=='mdeberta':assert unk==0 and actual==distinct
        h=hashlib.sha256()
        for r in rows:h.update(np.asarray([len(r),*r],np.int32).tobytes())
        diag=dict(family=f,target=y,representation=name,id_sha256=h.hexdigest(),tokenizer=type(t).__name__,source=sha(inputpath(y,name)),min=int(lengths.min()),max=int(lengths.max()),mean=lengths.mean(),p95=np.percentile(lengths,95),unk=unk,merged=actual-distinct,truncated=0,seconds=time.perf_counter()-start)
        if (d/'serialization.json').exists():assert read(d/'serialization.json')['id_sha256']==diag['id_sha256']
        else:
            csv(d/'fields.csv',stats);put(d/'serialization.json',diag)
        for a in range(0,80000,4000):
            rec=d/f'{a}.json'
            if rec.exists():
                r=read(rec)
                assert r['ids']==h.hexdigest() and r['backbone']==models[f]['backbone']
                for p in P:assert r['hash'][p]==sha(d/f'{a}_{p}.npy')
                continue
            safety(True);torch.cuda.reset_peak_memory_stats();start=time.perf_counter()
            while True:
                try:
                    v,err=chunk(m,t,rows[a:a+4000],k,bs);break
                except torch.cuda.OutOfMemoryError:
                    if bs==1:raise
                    bs//=2;print('OOM batch',bs,flush=True)
                gc.collect();torch.cuda.empty_cache()
            files={}
            for p,z in zip(P,v):
                file=d/f'{a}_{p}.npy';temp=d/'pending.npy'
                np.save(temp,z);replace(temp,file);files[p]=sha(file)
            put(rec,dict(offset=a,batch=bs,ids=h.hexdigest(),hash=files,backbone=models[f]['backbone'],repeat=err,seconds=time.perf_counter()-start,peak_ram=ram(),reserved=torch.cuda.max_memory_reserved()/2**20,allocated=torch.cuda.max_memory_allocated()/2**20))
            update('embedding',family=f,target=y,representation=name,rows=a+4000)
        put(d/'complete.json',dict(files=hashes(d.iterdir())))
        del rows,x;gc.collect()
    before=models[f]['backbone'];after=digest(m);assert before==after
    put(cert(f,y),dict(before=before,after=after,files=hashes(folder.glob('*/*.json'))))
def run(f):
    verify();check(read(N/'prepared.json'))
    m,t,adapter,_=setup(f)
    for y in Y:
        if not smoke_path(f,y).exists():continue
        try:encode(f,y,m,t,adapter)
        except MemoryError:raise
        except Exception:traceback.print_exc()
        gc.collect();torch.cuda.empty_cache()
    assert digest(m)==models[f]['backbone']
if __name__=='__main__':
    with mutex(N.resolve()/'worker.lock'),threadpool_limits(limits=4):
        (smoke if sys.argv[1]=='smoke' else run)(sys.argv[2])
