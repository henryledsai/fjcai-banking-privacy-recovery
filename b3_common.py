"""Offline, resumable B3. No import of any geographic runner."""
import os,sys,json,hashlib,time,shutil,ctypes,subprocess,msvcrt,contextlib
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
    HF_HUB_CACHE=str(Path('.venv-phobert/hf/hub').resolve()),PYTHONUTF8='1',
    OPENBLAS_NUM_THREADS='4',MKL_NUM_THREADS='4',OMP_NUM_THREADS='4',TOKENIZERS_PARALLELISM='false')
import numpy as np,pandas as pd
import multi_b2 as b
from multi_b2 import sha,hashes,check,now,read
assert __debug__
R=Path('runs/multi_attribute_b3')
S=R/'summary'
A=['phobert','videberta','xlmr','mdeberta']
T=['raw','full_42','full_43','full_44']
Y=['gender_female','age_ge50']
K=['family','pooling','target','seed','condition']
def python(f):
    v='videberta' if f=='xlmr' else f
    return str(Path(('.venv-'+v if v else '.venv')+'/Scripts/python.exe').resolve())
def disk():
    n=shutil.disk_usage(R).free/2**30
    assert n>4,'Below 4 GiB free'
    return round(n,2)
def ram():
    buf=(ctypes.c_size_t*12)()
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(buf),ctypes.sizeof(buf))
    return round(buf[1]/2**20,2)
@contextlib.contextmanager
def mutex(name):
    with (R/name).open('a+b') as f:
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        yield
def replace(temp,f):
    for i in range(20):
        try:os.replace(temp,f);return
        except PermissionError:time.sleep(.3)
    os.replace(temp,f)
def put(f,obj):
    temp=f.with_suffix('.tmp')
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False,default=str),encoding='utf8')
    replace(temp,f)
def csv(f,obj):
    temp=Path(str(f)+'.pending')
    pd.DataFrame(obj).to_csv(temp,index=False,compression='gzip' if f.suffix=='.gz' else None)
    replace(temp,f)
def load(f):return pd.read_csv(f,float_precision='round_trip')
def state(stage,percent,**kw):
    d=dict(pid=int((R/'pid.txt').read_text()),worker=os.getpid(),updated=now(),stage=stage,
           percent=round(percent,3),free_gib=disk(),**kw)
    put(R/'progress.json',d)
    print(d['updated'],stage,d['percent'],kw,flush=True)
def frame(tag):
    f=R/(tag+'.pkl')
    assert sha(f)==read(R/'locked.json')['inputs'][f.as_posix()]
    x=pd.read_pickle(f)
    assert x.index.equals(pd.RangeIndex(80000)) and list(x)==read(R/'locked.json')['fields']
    return x
def digest(model):
    h=hashlib.sha256()
    for v in model.parameters():h.update(v.detach().cpu().numpy().tobytes())
    return h.hexdigest()
def tag(c,seed):return 'raw' if c=='raw' else f'full_{seed}'
def ident(f,p,y,s,c):return f'{f}_{p}_{y}_{s}_{c}'
def expected():
    import itertools
    return list(itertools.product(A,['first','mean'],Y,[42,43,44],['raw','full']))
def conf():
    assert (R/'locked.json').exists()
    return read(R/'locked.json')
def emb(f,t,p):
    d=R/f/t
    a=[]
    for i in range(0,80000,4000):
        record=read(d/f'{i}.json')
        path=d/f'{i}_{p}.npy'
        assert record['offset']==i and record['hash'][p]==sha(path)
        a.append(np.load(path))
    x=np.concatenate(a)
    assert x.shape==(80000,768) and x.dtype==np.float32 and np.isfinite(x).all()
    return x


