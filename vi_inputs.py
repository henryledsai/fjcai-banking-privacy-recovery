"""Seed-specific data preparation, without changing the seed 42 workflow."""
import json,time,shutil
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
import videberta_data as vd
from videberta_pilot import arrays
from protocol import DATASET,HCMC

OLD=Path('runs/videberta_frozen_probe_seed42')
def read(f): return json.loads(f.read_bytes())

def data(seed):
    assert seed in (43,44)
    y,parts,frames,meta=vd.p.matched_data(SimpleNamespace(seed=seed,smoke=False,medium=False,baseline=Path('runs/final_reconstruction'),data=DATASET))
    assert list(map(len,parts))==[48000,16000,16000]
    assert np.array_equal(y,pd.read_csv(DATASET).origin_province.eq(HCMC).astype(int))
    split=pd.concat([pd.DataFrame(dict(seed=seed,partition=k,row_index=i)) for k,i in zip(vd.PARTS,parts)],ignore_index=True)
    for frame in frames.values():
        assert frame.index.equals(pd.RangeIndex(80000)) and list(frame)==meta['feature_order']
    return y,parts,frames,split,meta

def prepare(d,frames,tok,cfg,state,commit):
    old=read(OLD/'run.json')
    for k in ['protocol','revision','checkpoint','batch','dtype','order','shape','torch','transformers','sklearn']:
        assert old[k]==cfg[k]
    assert old['audit']=='passed' and old['source']==vd.sha(Path('videberta_frozen.py'))
    assert old['lr'] | {'random_state':cfg['seed']} == cfg['lr']
    manifest=read(OLD/'manifest.json')
    assert manifest['backbone_sha256_before']==manifest['backbone_sha256_after']==read(vd.D/'model.json')['backbone']
    state('checking_raw')
    # Compare ordered source values and every encoded row, without fitting or scoring seed 42.
    import protocol
    raw=protocol.release_features(protocol.load_data(DATASET)[0],'raw',42,.01)
    pd.testing.assert_frame_equal(raw,frames['raw'],check_exact=True)
    old_ids,off=arrays('raw')
    rows,_=vd.encode(frames['raw'],'raw',tok)
    assert len(rows)==80000 and len(off)==80001
    assert all(row==old_ids[off[i]:off[i+1]].tolist() for i,row in enumerate(rows))
    del rows,raw
    for a in range(0,80000,4000):
        key=f'raw_{a}'
        r=manifest['chunks'][key]
        assert (r['first_row'],r['stop'])==(a,a+4000)
        for method in ('first','mean'):
            name=f'raw_{method}_{a}.npy'
            assert vd.sha(OLD/name)==r['files'][name]
            if not (d/name).exists(): shutil.copyfile(OLD/name,d/(name+'.tmp')); (d/(name+'.tmp')).rename(d/name)
            assert vd.sha(d/name)==r['files'][name]
        commit(d/(key+'.json'),dict(r,reused_from=str(OLD),encode_s=0,forward_pool_s=0,peak_mib=0,reserved_mib=0))
    state('tokenizing_full')
    file=d/'full.npz'
    if not (d/'inputs.json').exists():
        tic=time.perf_counter()
        rows,_=vd.encode(frames['full'],'full',tok)
        lens=np.array(list(map(len,rows)))
        assert len(rows)==80000 and lens.max()<=256
        flat=np.fromiter((v for row in rows for v in row),dtype=np.int32)
        offsets=np.r_[0,lens.cumsum()]
        if file.exists():
            with np.load(file) as z: assert np.array_equal(flat,z['ids']) and np.array_equal(offsets,z['offset'])
        else:
            np.savez_compressed(d/'pending_ids.npz',ids=flat,offset=offsets)
            (d/'pending_ids.npz').rename(file)
        commit(d/'inputs.json',dict(raw_equal_rows=len(rows),raw_source=vd.sha(OLD/'manifest.json'),raw_ids=vd.sha(vd.D/'raw.npz'),full_ids=vd.sha(file),max_tokens=int(lens.max()),full_tokenization_s=time.perf_counter()-tic))
    assert vd.sha(file)==read(d/'inputs.json')['full_ids']!=vd.sha(vd.D/'full.npz')

def ids(d,c):
    if c=='raw':return arrays(c)
    assert c=='full' and read(d/'inputs.json')['full_ids']==vd.sha(d/'full.npz')
    with np.load(d/'full.npz') as z:return z['ids'],z['offset']
