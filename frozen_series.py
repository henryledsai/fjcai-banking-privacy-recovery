"""Sequential frozen probe replication for 43 and 44. Run from project root."""
from pathlib import Path
import sys,os,subprocess,hashlib,json,datetime,msvcrt,shutil
S=Path('runs/phobert_frozen_probe_summary')
S.mkdir(exist_ok=True)
L=(S/'runner.lock').open('a+b')
msvcrt.locking(L.fileno(),msvcrt.LK_NBLCK,1)
os.set_handle_inheritable(msvcrt.get_osfhandle(L.fileno()),True)
os.environ.update(PYTHONUTF8='1',HF_HUB_OFFLINE='1',HF_HUB_CACHE=str(Path('.venv-phobert/hf/hub').resolve()))
def js(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def now():return datetime.datetime.now().astimezone().isoformat()
def put(f,v):
    tmp=f.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,indent=2),encoding='utf8')
    tmp.replace(f)
def install(f,text):
    if f.exists():assert f.read_text(encoding='utf8')==text
    else:
        with f.open('x',encoding='utf8') as out:out.write(text)
def worker(name):
    os.environ['PYTHONPATH']=os.pathsep.join([str(diag.resolve()),str(Path.cwd())])
    with (S/'stdout.log').open('ab',buffering=0) as out,(S/'stderr.log').open('ab',buffering=0) as err:
        for f in (out,err):f.write(f'\n{now()} seed {seed} {name}\n'.encode())
        p=subprocess.Popen([sys.executable,'-B','-u',d/name],stdout=out,stderr=err,close_fds=False)
        event=dict(seed=seed,stage=name,start=now(),child=p.pid)
        progress['events'].append(event)
        progress.update(seed=seed,stage=name)
        put(S/'progress.json',progress)
        event.update(exit=p.wait(),end=now())
        put(S/'progress.json',progress)
        if event['exit']:raise RuntimeError(name)
ref=Path('runs/phobert_frozen_probe_seed42')
cfg=js(ref/'run.json')
assert __debug__ and cfg['audit']=='passed' and cfg['status']=='complete'
assert cfg['source']==sha(Path('frozen_probe.py')) and cfg['protocol']==sha(Path('PHOBERT_FROZEN_PROBE_PROTOCOL.md'))
assert all((ref/f).exists() for f in ['metrics.csv','locked.json','test_probabilities.csv','comparison.csv','paired_all.csv','manifest.json'])
base=js(Path('runs/phobert_official_seed42/run.json'))
assert all(sha(Path(f))==h for f,h in base['source'].items())
if (S/'progress.json').exists():
    if js(S/'progress.json')['stage']=='complete':sys.exit(0)
    shutil.copy2(S/'progress.json',S/f'previous_{os.getpid()}.json')
progress=dict(pid=os.getpid(),start=now(),events=[])
(S/'pid.txt').write_text(str(os.getpid()))
try:
    for seed in (43,44):
        diag=Path(f'runs/phobert_diagnostics_seed{seed}')
        d=Path(f'runs/phobert_frozen_probe_seed{seed}')
        d.mkdir(exist_ok=True)
        if (d/'run.json').exists() and js(d/'run.json').get('audit')=='passed':continue
        # Bound imported official module to the corresponding seed via PYTHONPATH.
        src=Path('frozen_probe.py').read_text(encoding='utf8').replace('42',str(seed))
        src=src.replace('ref=read(o.ROOT',f'assert o.ROOT==Path("runs/phobert_official_seed{seed}")\n    ref=read(o.ROOT')
        src=src.replace('manifest=extract(m,tok,frames)',"""reuse_raw(before,config,frames,meta)
    manifest=extract(m,tok,frames)""")
        src=src.replace('def run():','''def reuse_raw(before,config,frames,meta):
    import shutil
    from protocol import release_features,load_data,DATASET
    source=Path('runs/phobert_frozen_probe_seed42')
    original=read(source/'manifest.json')
    assert before==original['backbone_sha256_before']==original['backbone_sha256_after']
    for key in ['revision','checkpoint','protocol','batch','dtype','torch','transformers','shape','order']:
        assert config[key]==original['config'][key]
    old=read(source/'pretrained.json')
    assert all(meta[k]==old[k] for k in ['feature_order','dataset_sha256','noise_scheme','sigma'])
    df,_,fingerprint=load_data(DATASET)
    assert fingerprint==old['dataset_sha256']
    # Raw has no seed-dependent operations. Reconstruct only its feature frame for exact comparison.
    pd.testing.assert_frame_equal(frames['raw'],release_features(df,'raw',42,meta['sigma'],meta['noise_scheme']),check_exact=True)
    for a in range(0,80000,4000):
        item=original['chunks'][f'raw_{a}'].copy()
        assert item['first_row']==a and item['stop']==a+4000
        for f,h in item['files'].items():
            assert o.digest(source/f)==h
            if not (D/f).exists():
                shutil.copyfile(source/f,D/'copy.tmp')
                (D/'copy.tmp').rename(D/f)
            assert o.digest(D/f)==h
        item.update(encode_s=0.,forward_pool_s=0.,peak_mib=0.,reserved_mib=0.,reused_from=str(source))
        commit(D/f'raw_{a}.json',item)
def run():''')
        install(d/'frozen_probe.py',src)
        audit=Path('frozen_probe_audit.py').read_text(encoding='utf8').replace('42',str(seed)).replace("sha(Path('frozen_probe.py'))","sha(D/'frozen_probe.py')")
        audit=audit.replace("['Dùng chung 80.000 dòng'","['Raw tái sử dụng · Full trích xuất mới'")
        install(d/'audit.py',audit)
        if not (d/'run.json').exists():worker('frozen_probe.py')
        worker('audit.py')
        assert js(d/'run.json')['audit']=='passed'
    progress.update(stage='complete',end=now())
except BaseException:
    progress.update(stage='failed',end=now())
    raise
finally:put(S/'progress.json',progress)
