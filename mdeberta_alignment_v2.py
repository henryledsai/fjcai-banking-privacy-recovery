"""Check a fixed batch from every cached block without using labels."""
from mdeberta_data import *
from mdeberta_smoke import checksum
from transformers import AutoModel
import torch
import mdeberta_data as vi, sys
seed=int(sys.argv[1])
assert seed in (42,43,44)
B=D.parent/f'mdeberta_frozen_probe_seed{seed}'
_,_,frames,_,_=vi.data(seed)
t=tokenizer()
m=AutoModel.from_pretrained(M,trust_remote_code=False,local_files_only=True,use_safetensors=False,weights_only=True).requires_grad_(False).eval().cuda()
assert checksum(m)==json.loads((B/'manifest_v2.json').read_bytes())['backbone_sha256_before']
out=[]
with torch.inference_mode():
    for c,frame in frames.items():
        x,off=vi.ids(B,c)
        starts=np.arange(0,80000,4000)
        ix=np.concatenate([np.arange(i,i+16) for i in starts])
        ids,_=encode(frame.iloc[ix],c,t)
        for j,i in enumerate(ix):assert ids[j]==x[off[i]:off[i+1]].tolist()
        for j,i in enumerate(starts):
            batch=t.pad([dict(input_ids=k) for k in ids[16*j:16*j+16]],padding=True,return_tensors='pt').to('cuda')
            h=m(**batch).last_hidden_state
            keep=(batch.attention_mask.bool() & (batch.input_ids!=t.cls_token_id) & (batch.input_ids!=t.sep_token_id))
            for name,z in [('first',h[:,0]),('mean',(h*keep.unsqueeze(-1)).sum(1)/keep.sum(1,keepdim=True))]:
                saved=np.load(B/f'{c}_{name}_{i}.npy',mmap_mode='r')[:16]
                error=float(abs(saved-z.cpu().numpy()).max())
                assert error<1e-5
                out.append(dict(condition=c,method=name,start=i,n=16,max_abs=error))
f=B/'alignment.csv'
if f.exists():pd.testing.assert_frame_equal(pd.read_csv(f),pd.DataFrame(out))
else:
    pd.DataFrame(out).to_csv(B/'pending_alignment.csv',index=False)
    (B/'pending_alignment.csv').rename(f)
print(len(out),max(r['max_abs'] for r in out))
