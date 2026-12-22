"""Run from project root. No seed 42 execution. Windows process lock inherited by worker."""
import sys,os,time,msvcrt,json,shutil,subprocess,datetime,hashlib
from pathlib import Path
S=Path('runs/phobert_official_summary')
S.mkdir(exist_ok=True)
lock=(S/'series.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
os.set_handle_inheritable(msvcrt.get_osfhandle(lock.fileno()),True)
os.environ.update(PYTHONPATH=str(Path.cwd()),HF_HUB_OFFLINE='1',HF_HUB_CACHE=str(Path('.venv-phobert/hf/hub').resolve()),PYTHONUTF8='1')
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def load(f):return json.loads(f.read_bytes())
def put(f,v):
    tmp=f.with_suffix('.tmpjson')
    tmp.write_text(json.dumps(v,indent=2),encoding='utf8')
    tmp.replace(f)
def code(f):return Path(f).read_text(encoding='utf8')
def install(f,v):
    if f.exists():assert code(f)==v,f
    else:
        with f.open('x',encoding='utf8') as out:out.write(v)
def generate(seed,d):
    n=str(seed)
    src=code('phobert_official.py').replace('42',n)
    assert 'ce23bbd954438fd5299906435183a8f9c93d009a' in src
    src=src.replace('"phobert_official.py"',repr((d/'phobert_official.py').as_posix()))
    src=src.replace('history=restore(c,done,model,meta,opt,gen)','history=restore(c,done,model,meta,opt,gen)\n        pd.DataFrame(history).to_csv(ROOT/f"{c}_history.csv",index=False)')
    src=src.replace('model.load_state_dict(state["model"])','''assert state["updates"]==epoch*3000 and state["next_epoch"]==epoch+1 and state["next_batch"]==0
    assert state["scheduler"] is None and len(state["history"])==epoch
    assert all(int(v["step"])==epoch*3000 for v in state["optimizer"]["state"].values())
    model.load_state_dict(state["model"])''')
    src=src.replace('if not resume:\n        env=', 'if not resume or not (ROOT/"split_indices.csv").exists():\n        env=')
    src=src.replace('        predictions=[]','''        cached=ROOT/f"{part}_probabilities.csv.gz"
        if cached.exists():
            old=pd.read_csv(cached,float_precision="round_trip")
            old["probability"]=old.probability.astype(np.float32)
            predictions=[old[old.condition==c] for c in p.CONDITIONS]
            for c,g in zip(p.CONDITIONS,predictions):
                assert np.array_equal(g.row_index,indices) and np.array_equal(g.label,y[indices])
                if part=="validation": thresholds[c]=p.choose_threshold(y[indices],g.probability.to_numpy())
                assert g.threshold.eq(thresholds[c]).all()
            if part=="validation":
                lockfile=ROOT/"locked_thresholds.json"
                if lockfile.exists():assert json.loads(lockfile.read_bytes())["thresholds"]==thresholds
                else:save(lockfile,dict(thresholds=thresholds,epoch=2,revision=REV))
                meta.update(status="testing",thresholds=thresholds)
                save(cfg,meta)
            continue
        predictions=[]''').replace('pd.concat(predictions).to_csv(ROOT/f"{part}_probabilities.csv.gz",index=False)','pd.concat(predictions).to_csv(ROOT/"pending.csv.gz",index=False)\n        (ROOT/"pending.csv.gz").rename(cached)')
    install(d/'phobert_official.py',src)
    install(d/'audit.py',code('phobert_official_audit.py').replace('42',n).replace('dpi=180','dpi=300'))
    ref=Path('runs/phobert_diagnostics_seed42')
    install(d/'analysis.py',code(ref/'analysis42.py').replace('42',n))
    install(d/'probe.py',code(ref/'probe.py').replace("print('max error'","assert np.array_equal(ref.probability.to_numpy(np.float32),prob)\n            print('max error'"))
    install(d/'plots.py',code(ref/'plots.py').replace('analysis42','analysis').replace('seed 42','seed '+n).replace('center=[.483598,.487742][j]','center=float(p.mean())').replace('center:.6f','center:.10f').replace('bins=np.linspace(*[(-5,7),(-1.1,.6)][j],42 if j==0 else 23)','bins=np.histogram_bin_edges(x,bins=40)'))
state=dict(pid=os.getpid(),start=now(),end=None,events=[])
def update(**kw):
    state.update(kw,heartbeat=now())
    if r.exists():
        state.update(phase=load(r/'run.json')['status'] if (r/'run.json').exists() else 'sanity',
                     logged={f.stem:sum(1 for _ in f.open())-1 for f in r.glob('*_[12]_steps.csv')},
                     checkpoints=[f.stem for f in (r/'checkpoints').glob('*.pt')])
    put(S/'progress.json',state)
    if r.exists():put(r/'progress.json',state)
def worker(stage,*args):
    with (S/'stdout.log').open('ab',buffering=0) as out,(S/'stderr.log').open('ab',buffering=0) as err:
        for f in (out,err):f.write(f'\n{now()} {seed} {stage}\n'.encode())
        p=subprocess.Popen([sys.executable,'-B','-u',*args],stdout=out,stderr=err,close_fds=False)
        e=dict(seed=seed,stage=stage,pid=p.pid,start=now())
        state['events'].append(e)
        while True:
            update(stage=stage,child=p.pid)
            try:rc=p.wait(timeout=60);break
            except subprocess.TimeoutExpired:pass
        e.update(end=now(),exit=rc)
        update(child=None)
        if rc:raise RuntimeError(f'{stage} exit {rc}')
def archive(files):
    dest=S/f'interrupted_{seed}_{time.time_ns()}'
    for f in files:
        if f.exists():
            dest.mkdir(exist_ok=True)
            f.rename(dest/f.name)
if not __debug__:raise RuntimeError('Assertions required')
old=load(Path('runs/phobert_official_seed42/run.json'))
for k,v in {**old['source'],'PHOBERT_EXPERIMENT_PROTOCOL.md':old['protocol']}.items():assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==v
if (S/'progress.json').exists():shutil.copy2(S/'progress.json',S/f'previous_{time.time_ns()}.json')
(S/'pid.txt').write_text(str(os.getpid()))
try:
    for seed in [43,44]:
        r=Path(f'runs/phobert_official_seed{seed}')
        d=Path(f'runs/phobert_diagnostics_seed{seed}')
        d.mkdir(exist_ok=True)
        generate(seed,d)
        state.update(seed=seed,logged={},checkpoints=[])
        cfg=r/'run.json'
        if not cfg.exists():
            if r.exists() and not (r/'sanity.json').exists():archive([r])
            if r.exists() and not all(load(r/'sanity.json')['conditions'].get(c,{}).get('passed') for c in ('raw','full')):
                if len(load(r/'sanity.json')['conditions'])==2:raise RuntimeError('Sanity failed')
                archive([r])
            if not r.exists():worker('sanity',d/'phobert_official.py','--sanity')
            archive([r/'checkpoints',r/'figures'])
            worker('train',d/'phobert_official.py')
        elif load(cfg)['status'] not in ['pending_audit','complete']:
            shutil.copy2(cfg,S/f'before_{seed}_{time.time_ns()}.json')
            worker('resume',d/'phobert_official.py','--resume')
        if load(cfg)['status']=='pending_audit':worker('audit',d/'audit.py')
        assert load(cfg)['audit']=='passed' and load(cfg)['audited_updates']==12000
        for name,outputs in [('analysis','distribution.csv scores.csv comparison.csv epochs.csv blocks100.csv token_groups.csv fields.csv'),('probe','weights.csv logits.csv logit_summary.csv representations.csv'),('plots','figures')]:
            marker=d/(name+'.done')
            if not marker.exists():
                archive([d/f for f in outputs.split()])
                worker(name,d/(name+'.py'))
                marker.write_text(now())
        update(stage='seed_complete')
    worker('reports','phobert_series_report.py')
    update(stage='complete',end=now())
except BaseException as exc:
    update(stage='failed',error=str(exc),end=now())
    raise
