from b3_common import *
import traceback,itertools,gc,platform
import pilot_b32 as pilot
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.exceptions import ConvergenceWarning
import warnings,joblib
from threadpoolctl import threadpool_limits
N=Path('runs/extended_attribute_b3_4')
N.mkdir(exist_ok=True)
OLD=Path('runs/extended_attribute_b3_3_official')
L=N/'locked_protocol.json'
Y=pilot.T
seeds=pilot.SEEDS
P=['first','mean']
models=conf()['models']
cfg=read(OLD/'locked_protocol.json')['settings']
schema={t:cfg['features'][t+'_primary'] for t in Y}
def keys():return list(itertools.product(A,P,Y,seeds,['raw','full']))
def idx(s):return b.indices(load(pilot.S),s)
def labels(t,s,data):
    rule=cfg['classes'][str(s)]
    if t=='balance':return (data.balance>=rule['median_train']).to_numpy(int)
    if t=='married':return data.married.to_numpy(int)
    return data.occupation.map({n:i for i,n in enumerate(rule['labels'][t])}).to_numpy(int)
def lr(f,s):
    pipe=make_pipeline(StandardScaler(),LogisticRegression(max_iter=5000 if f=='mdeberta' else 1000,random_state=s))
    assert pipe[-1].get_params()==dict(models[f]['lr'],random_state=s)
    return pipe
def resources():
    a=(ctypes.c_ulonglong*8)();a[0]=64
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(a))
    return dict(ram_gib=round(a[2]/2**30,3),disk_gib=round(shutil.disk_usage(N).free/2**30,3))
def monitor():
    v=resources()
    try:
        q=subprocess.check_output(['nvidia-smi','--query-gpu=memory.free,memory.used,utilization.gpu,temperature.gpu','--format=csv,noheader,nounits'],timeout=8,creationflags=subprocess.CREATE_NO_WINDOW)
        v.update(zip(['free_mib','used_mib','utilization','temperature'],map(int,q.decode().strip().split(','))))
    except Exception:pass
    return v
def safety(gpu=False):
    for _ in range(6):
        r=monitor() if gpu else resources()
        if r['disk_gib']<4:break
        if r['ram_gib']>.45 and r.get('temperature',0)<86 and r.get('free_mib',4096)>128:return
        print('resource pause',r,flush=True);time.sleep(30)
    raise MemoryError(str(r))
def update(stage,**extra):
    start=read(N/'clock.json')
    dt=time.time()-start['epoch']
    blocks=len(list(N.glob('gpu/*/*/*/[0-9]*.json')))
    fits=len(list(N.glob('probes/*/fit.json')))
    scores=len(list((N/'test_probabilities').glob('*.csv.gz')))
    done=blocks*.78/960+fits*.19/144+scores*.02/144
    info=dict(pid=start['pid'],worker=os.getpid(),utc=now(),stage=stage,blocks=blocks,fits=fits,test=scores,elapsed_s=round(dt),eta_s=round(dt*(1-done)/done) if done else None,**resources(),**extra)
    if stage=='complete':info['eta_s']=0
    put(N/'progress.json',info);print(info,flush=True)
def matrix(f,t,name,p):
    d=N/'gpu'/f/t/name
    x=np.empty((80000,768),np.float32)
    for a in range(0,80000,4000):
        h=read(d/f'{a}.json')
        file=d/f'{a}_{p}.npy'
        assert h['offset']==a and h['hash'][p]==sha(file) and h['backbone']==models[f]['backbone']
        x[a:a+4000]=np.load(file)
    assert np.isfinite(x).all()
    return x
def sourcecheck():
    assert sha(OLD/'locked_protocol.json')==(OLD/'locked_protocol.sha256').read_text()
    check(read(OLD/'manifest.json')['files'])
    assert pilot.integrity()==cfg['hashes'] and pilot.schemas()==cfg['features']
    assert read(OLD/'audit.json')['status']=='passed'
    check(read(R/'audit.json')['hashes'])
    return hashes([OLD/'manifest.json',R/'audit.json',R/'locked.json',OLD/'locked_protocol.json',*cfg['hashes']])
def verify():
    assert sha(L)==(N/'locked_protocol.sha256').read_text()
    x=read(L);check(x['code']);check(x['sources'])
    return x
def inputpath(t,name):return N/f'{t}_{name}.pkl'
def smoke_path(f,t):return N/f'smoke_{f}_{t}.json'
def cert(f,t):return N/'gpu'/f/t/'done.json'
def root(k):return N/'probes'/ident(*k)
def proba(k,part):return N/(part+'_probabilities')/(ident(*k)+'.csv.gz')
def prepare():
    assert sourcecheck()
    if (N/'prepared.json').exists():
        check(read(N/'prepared.json'));return
    assert resources()['disk_gib']>27
    checks=[]
    data=pd.read_csv(pilot.p.DATASET)
    assert data.shape==(80000,26) and data.id.is_unique
    np.save(N/'row_index.npy',np.arange(80000))
    for s in seeds:
        tr,va,te=idx(s)
        for t in Y:
            y=labels(t,s,data)
            for part,ix in [('validation',va),('test',te)]:
                ref=load((pilot.R if part=='validation' else OLD)/(part+'_probabilities')/f'{t}_primary_LR_raw_{s}.csv.gz')
                assert np.array_equal(ix,ref.row_index) and np.array_equal(y[ix],ref.label)
            np.save(N/f'y_{t}_{s}.npy',y)
            for c in ['raw','full']:
                name=tag(c,s);cols=schema[t]
                x=pilot.design(data,tr,np.r_[va,te],s,c,t,cols)
                assert x.index.equals(pd.RangeIndex(80000)) and t not in x and list(x)==cols
                for hold,omit in [(va,te),(te,va)]:
                    ref=pilot.design(data.drop(index=omit),tr,hold,s,c,t,cols)
                    pd.testing.assert_frame_equal(x.loc[ref.index],ref,check_exact=True)
                alt=pilot.design(data.assign(**{t:'removed' if t=='occupation' else 0}),tr,np.r_[va,te],s,c,t,cols)
                pd.testing.assert_frame_equal(x,alt,check_exact=True)
                path=inputpath(t,name)
                if c=='raw' and s!=42:pd.testing.assert_frame_equal(x,pd.read_pickle(path),check_exact=True)
                else:x.to_pickle(path)
                checks.append(dict(target=t,seed=s,condition=c,columns=len(cols),exact_b33=True,mutation=True,file=sha(path),serialization_source=pilot.text_hash(x)))
                print(t,s,c,flush=True)
    csv(N/'feature_checks.csv',checks)
    put(N/'prepared.json',hashes([*N.glob('*.pkl'),*N.glob('*.npy'),N/'feature_checks.csv']))
if __name__=='__main__':
    with mutex(N.resolve()/'worker.lock'):prepare()
