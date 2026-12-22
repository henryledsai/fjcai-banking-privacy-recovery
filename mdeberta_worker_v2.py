"""Sequential, resumable mDeBERTa-v3 worker. Start using Start-MDEBERTA.ps1."""
from pathlib import Path
import os,sys,subprocess,datetime,json,msvcrt,hashlib,shutil
R=Path('runs')
S=R/'mdeberta_frozen_probe_summary'
A=R/'mdeberta_prepare_42'
lock=(S/'runner.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
def now():return datetime.datetime.now().astimezone().isoformat()
def read(f):return json.loads(f.read_bytes())
def write(f,obj):
    tmp=f.with_suffix('.pending')
    tmp.write_text(json.dumps(obj,indent=2))
    tmp.replace(f)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def state(stage):
    obj=dict(pid=os.getpid(),seed=seed,stage=stage,time=now())
    write(S/'progress.json',obj)
    write(d/'worker.json',obj)
    print(obj,flush=True)
def child(stage):
    state(stage)
    with (d/'stdout.log').open('ab') as out,(d/'stderr.log').open('ab') as err:
        p=subprocess.Popen([sys.executable,'-B','-u',f'mdeberta_{stage}_v2.py',str(seed)],stdout=out,stderr=err)
        write(d/'child.json',dict(pid=p.pid,stage=stage,start=now()))
        assert p.wait()==0,stage
assert __debug__ and shutil.disk_usage(R).free>5*2**30
assert read(A/'run.json')['status']=='passed' and read(R/'mdeberta_smoke_42/run.json')['status']=='passed'
assert read(A/'locked_v2.json')['protocol']==sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md'))
for f,h in read(A/'locked_v2.json')['sources'].items():assert sha(Path(f))==h
(S/'pid.txt').write_text(str(os.getpid()))
for seed in [42,43,44]:
    d=R/f'mdeberta_frozen_probe_seed{seed}'
    if (d/'run.json').exists() and read(d/'run.json')['status']=='complete':continue
    (d/'worker_pid.txt').write_text(str(os.getpid()))
    try:
        if not (d/'run.json').exists():child('fit')
        child('alignment')
        child('audit')
        assert read(d/'run.json')['audit']=='passed'
        state('audited')
    except BaseException:
        state('failed')
        raise
state('complete')
write(S/'run.json',dict(serialization=read(A/'locked_v2.json')['serialization'],status='complete',seeds=[42,43,44],time=now(),pid=os.getpid()))
