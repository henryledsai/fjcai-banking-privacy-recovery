import json, os, sys, subprocess, datetime, msvcrt
from pathlib import Path
seed=int(sys.argv[1])
assert seed in (43,44) and __debug__
d=Path(f'runs/videberta_frozen_probe_seed{seed}')
lock=(d.parent/'videberta_series.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
(d/'worker_pid.txt').write_text(str(os.getpid()))
def status(stage):
    f=d/'worker.json'
    f.write_text(json.dumps(dict(pid=os.getpid(),stage=stage,time=datetime.datetime.now().astimezone().isoformat())))
    print(f.read_text(),flush=True)
try:
    if not (d/'run.json').exists():
        status('fit')
        subprocess.run([sys.executable,'-B','-u','vi_series_fit.py',str(seed)],check=True)
    if json.loads((d/'run.json').read_bytes())['status']!='complete':
        for stage in ('alignment','audit'):
            status(stage)
            subprocess.run([sys.executable,'-B','-u',f'vi_series_{stage}.py',str(seed)],check=True)
    status('complete')
except BaseException:
    status('failed')
    raise
