from b34_common import *
import csv as csvlib
def lock():
    src=sourcecheck();inputs=read(N/'prepared.json');check(inputs)
    if L.exists():
        if not (N/'locked_protocol.sha256').exists():raise ValueError('Unconfirmed protocol')
        assert verify()['inputs']==inputs;return
    smoke={}
    for f in A:
        check(models[f]['files'])
        for y in Y:
            path=smoke_path(f,y)
            if not path.exists():continue
            item=read(path)
            assert item['before']==item['after']==models[f]['backbone'] and item['train_only'] and len(item['checks'])==2
            smoke[path.as_posix()]=sha(path)
    assert smoke
    fields=load(N/'feature_checks.csv')
    assert len(fields)==18 and fields.exact_b33.all() and fields.mutation.all()
    for t in Y:
        sub=fields[(fields.target==t)&(fields.condition=='raw')]
        assert len(sub)==3 and sub.file.nunique()==sub.serialization_source.nunique()==1
    files=['b34_common.py','b34_gpu.py','b34_probe.py','b3_common.py','b3_encoder.py','multi_b2.py','pilot_b32.py','evaluation.py','protocol.py','phobert_serialization.py','bootstrap_b33.py','audit_b33.py','EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md',*[f+'_data.py' for f in A[1:]]]
    put(L,dict(utc=now(),sources=src,inputs=inputs,code=hashes(files),smoke=smoke,models=models,features=schema,classes=cfg['classes'],bootstrap=cfg['bootstrap']|dict(families=dict(main=72,secondary=48)),primary=cfg['primary'],seeds=seeds,pooling=P,conditions=['raw','full'],batch=16,precision='CUDA FP32, LR FP64',threshold='B3.3 validation for balance only',serialization='field_text V2, CLS + K(content SEP), right pad, no truncation'))
    (N/'locked_protocol.sha256').write_text(sha(L))
def event(script,args,env=''):
    safety()
    stage=' '.join([script,*args]);update('start',step=stage)
    start=time.time()
    with (N/'execution.log').open('ab',buffering=0) as out,(N/'error.log').open('ab',buffering=0) as err:
        proc=subprocess.Popen([python(env),'-B','-u',script,*args],stdout=out,stderr=err,stdin=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        while True:
            data=dict(utc=now(),step=stage,pid=proc.pid,**monitor())
            path=N/'gpu_monitoring.csv'
            with path.open('a',newline='') as h:
                w=csvlib.DictWriter(h,fieldnames=['utc','step','pid','ram_gib','disk_gib','free_mib','used_mib','utilization','temperature'])
                if not h.tell():w.writeheader()
                w.writerow(data)
            try:proc.wait(timeout=30);break
            except subprocess.TimeoutExpired:pass
    print(now(),stage,proc.returncode,flush=True)
    with (N/'steps.csv').open('a',newline='') as h:
        w=csvlib.writer(h)
        if not h.tell():w.writerow(['stage','end_utc','seconds','exit_code'])
        w.writerow([stage,now(),time.time()-start,proc.returncode])
    return proc.returncode==0
def run():
    with mutex(N.resolve()/'worker.lock'):pass
    if (N/'complete.json').exists():return
    for d in ['validation_probabilities','test_probabilities','probes','figures','confusion_matrices','bootstrap']:(N/d).mkdir(exist_ok=True)
    start=read(N/'clock.json') if (N/'clock.json').exists() else dict(epoch=time.time(),utc=now())
    put(N/'clock.json',dict(start,pid=os.getpid()))
    update('preflight')
    put(N/'run.json',dict(start=start,status='running',pid=os.getpid(),resources=monitor()))
    lock();x=verify();check(x['smoke'])
    if not (N/'models_locked.json').exists():
        for f in A:
            if any(smoke_path(f,t).exists() and not cert(f,t).exists() for t in Y):event('b34_gpu.py',['encode',f],f)
            if any(cert(f,t).exists() for t in Y):event('b34_probe.py',['fit',f])
        failures=list(N.glob('probes/*/failure.json'))
        fitfiles=list(N.glob('probes/*/fit.json'))
        # A technical interruption must not silently exclude a trained probe.
        if len(fitfiles)+len(failures)!=12*sum(cert(f,t).exists() for f in A for t in Y):raise RuntimeError('Incomplete fit stage, resume after diagnosis')
        assert fitfiles
        for file in fitfiles:check(read(file)['files'])
        put(N/'models_locked.json',dict(utc=now(),lock=sha(L),fits=hashes(fitfiles),failures=hashes(failures)))
    seal=read(N/'models_locked.json');check(seal['fits']);assert seal['lock']==sha(L)
    for f in A:
        if any(k[0]==f and (root(k)/'fit.json').exists() and not (root(k)/'test.json').exists() for k in keys()):event('b34_probe.py',['score',f])
    assert event('b34_audit.py',[]) and event('b34_publish.py',[])
    a=read(N/'audit.json')
    status='complete' if a['status']=='passed' and a['valid']==144 else 'partial'
    update(status,valid=a['valid'])
    put(N/'run.json',dict(start=start,status=status,end=now(),pid=os.getpid(),elapsed_s=time.time()-start['epoch'],valid=a['valid']))
    put(N/'manifest.json',dict(files=hashes(f for f in N.rglob('*') if f.is_file() and f.name not in ['manifest.json','complete.json','execution.log','error.log','runner.lock','worker.lock','progress.json']),code=hashes(Path('.').glob('b34_*.py')),reports=hashes([*Path('.').glob('EXTENDED_ATTRIBUTE_B3_4*.md'),'EXTENDED_ATTRIBUTE_B4_PROPOSAL.md'])))
    if status=='complete':put(N/'complete.json',dict(utc=now(),manifest=sha(N/'manifest.json')))
if __name__=='__main__':
    with mutex(N.resolve()/'runner.lock'),(N/'execution.log').open('a',encoding='utf8') as out,(N/'error.log').open('a',encoding='utf8') as err,contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
        try:run()
        except BaseException as ex:
            traceback.print_exc();update('stopped',error=repr(ex));raise
