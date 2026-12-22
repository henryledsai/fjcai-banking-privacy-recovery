from b3_common import *
import traceback
def prepare():
    lock=b.verify_lock()
    b.check(read(b.R/'run.json')['hashes'])
    assert read(b.R/'audit.json')['status']=='passed'
    cfg=lock['config']
    assert len(load(b.G/'comparison_60.csv'))==60 and len(load(b.R/'metrics_24.csv'))==24
    paths=[*Path('.').glob('b3_*.py'),'MULTI_ATTRIBUTE_B3_PROTOCOL.md','protocol.py','evaluation.py',
           'multi_b2.py','audit_b1_1.py','phobert_serialization.py','videberta_data.py','xlmr_data.py','mdeberta_data.py',
           b.R/'locked.json',b.R/'run.json',b.R/'audit.json',b.R/'feature_schema.csv',b.R/'feature_lineage.csv',
           b.R/'metrics_24.csv',b.G/'comparison_60.csv',b.R/'split_indices.csv',b.p.DATASET]
    if (R/'locked.json').exists():
        l=conf()
        check(l['hashes']);check(l['inputs'])
        return
    state('preflight',0)
    schema=b.load('feature_schema.csv')
    fields=schema.field.tolist()
    lineage=b.load('feature_lineage.csv')
    assert fields==cfg['fields']==lineage.loc[lineage.selected,'field'].tolist()
    assert sha(b.S)==cfg['split']==sha(b.R/'split_indices.csv')
    assert not set(fields)&{'age','gender','full_name','origin_province','exit','id','row_index','seed'}
    shutil.copyfile(b.R/'feature_schema.csv',R/'feature_schema.csv')
    shutil.copyfile(b.R/'feature_lineage.csv',R/'feature_lineage.csv')
    data,_,h=b.p.load_data(b.p.DATASET)
    assert h==cfg['data']
    s=b.load('split_indices.csv')
    for seed in cfg['seeds']:b.indices(s,seed)
    np.save(R/'row_index.npy',np.arange(80000))
    checks=[]
    for seed in cfg['seeds']:
        for c in cfg['conditions']:
            x=b.features(data,c,seed,fields)
            h=hashlib.sha256(pd.util.hash_pandas_object(x,index=True).values.tobytes()).hexdigest()
            ref=b.load('feature_checks.csv').set_index(['seed','condition'])
            assert ref.loc[(seed,c),'matrix_hash']==h
            assert list(x.dtypes.astype(str))==schema[c+'_dtype'].tolist()
            name=tag(c,seed)
            if c=='raw' and seed!=42:pd.testing.assert_frame_equal(x,pd.read_pickle(R/'raw.pkl'),check_exact=True)
            else:x.to_pickle(R/(name+'.pkl'))
            for k,v in [('age',np.where(data.age>=50,30,60)),('gender',data.gender.map({'female':'male','male':'female'})),('full_name','masked')]:
                y=b.features(data.assign(**{k:v}),c,seed,fields)
                pd.testing.assert_frame_equal(x,y,check_exact=True)
                y.iloc[:32].set_axis(range(999,1031)).to_pickle(R/f'{name}_{k}_check.pkl')
            checks.append(dict(seed=seed,condition=c,matrix=h,exact_b2=True,mutations=['age','gender','full_name']))
    csv(R/'feature_checks.csv',checks)
    models={}
    env=[subprocess.check_output(['nvidia-smi']).decode(errors='replace'),sys.version]
    for f in A:
        d=Path('runs')/(f+'_frozen_probe_seed42')
        cpath=d/('config_v2.json' if f=='mdeberta' else 'config.json')
        geo=read(cpath)
        paths.extend([cpath,d/'pretrained.json'])
        rev=geo['revision']
        assert rev in Path('MULTI_ATTRIBUTE_B3_PROTOCOL.md').read_text(encoding='utf-8-sig')
        m=Path('runs')/(f+'_prepare_42')/'model'
        if f=='phobert':m=Path(os.environ['HF_HUB_CACHE'])/'models--vinai--phobert-base'/'snapshots'/rev
        if f=='videberta':m=Path('.venv-videberta/model')
        files=hashes([a for a in m.iterdir() if a.is_file()])
        assert any(a.endswith(('.bin','.safetensors')) for a in files)
        backbone=read(d/'pretrained.json')['sha256']
        if f!='phobert':
            ref=read(Path('runs')/(f+'_prepare_42')/'model.json')
            assert ref['backbone']==backbone
            for k,v in ref['sha256'].items():assert files[(m/k).as_posix()]==v,k
        out=subprocess.check_output([python(f),'-B','-c',"import torch,transformers,sklearn,json;assert torch.cuda.is_available();print(json.dumps([torch.__version__,transformers.__version__,sklearn.__version__,torch.cuda.get_device_name(),torch.cuda.mem_get_info()]))"])
        info=json.loads(out)
        assert info[:3]==[geo[k] for k in ['torch','transformers','sklearn']]
        env.append(f+' '+str(info))
        assert geo['lr']['max_iter']==(5000 if f=='mdeberta' else 1000)
        models[f]=dict(revision=rev,checkpoint=geo['checkpoint'],directory=str(m),files=files,backbone=backbone,lr=geo['lr'],environment=info)
    (R/'environment.txt').write_text('\n'.join(env),encoding='utf8')
    inputs=hashes([*R.glob('*.pkl'),R/'feature_schema.csv',R/'feature_lineage.csv',R/'row_index.npy',R/'feature_checks.csv'])
    put(R/'locked.json',dict(utc=now(),models=models,hashes=hashes(paths),inputs=inputs,fields=fields,
        b2=cfg,precision='CUDA FP32 eval inference_mode, LR FP64',pooling=['first','masked mean excluding CLS SEP padding'],
        schema='B2 14 fields V2, right pad, CLS and 14 SEP, max 256, no truncation',batch=16,
        random_state='split seed replaces 42',seeds=[42,43,44],bootstrap=cfg['bootstrap'],threshold=cfg['threshold']))
    print('Locked B3',flush=True)

def run():
    (R/'pid.txt').write_text(str(os.getpid()))
    started=now()
    stages=[]
    def event(label,cmd,env=''):
        rec=dict(stage=label,start=now(),free_gib=disk())
        stages.append(rec)
        put(R/'run.json',dict(start=started,status='running',stages=stages))
        print(rec,flush=True)
        try:subprocess.run([python(env),'-B','-u',*cmd],check=True)
        finally:
            rec['end']=now()
            with (R/'events.jsonl').open('a') as file:file.write(json.dumps(rec)+'\n')
    try:
        if (R/'complete.json').exists():
            check(read(R/'complete.json')['hashes'])
            print('Already audited');return
        prepare()
        event('old tests',['-m','unittest','discover','-s','tests'])
        event('B3 tests',['-m','unittest','b3_tests'])
        failed=[]
        for f in A:
            try:
                event(f+' GPU',['b3_encoder.py',f],f)
                event(f+' probes',['b3_probe.py','fit',f])
            except subprocess.CalledProcessError:
                failed.append(f)
                traceback.print_exc()
        if failed:raise RuntimeError('Incomplete branches: '+str(failed))
        event('seal and test',['b3_probe.py','score'])
        event('aggregate and audit',['b3_probe.py','audit'])
        event('report',['b3_report.py'])
        put(R/'run.json',dict(status='complete',start=started,end=now(),stages=stages))
        put(R/'complete.json',dict(utc=now(),hashes=hashes([R/'locked.json',R/'audit.json',R/'metrics_96.csv','MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md'])))
        state('complete',100,probes=96)
    except BaseException as exc:
        traceback.print_exc()
        put(R/'run.json',dict(status='stopped',start=started,end=now(),stages=stages,error=str(exc)))
        old=read(R/'progress.json') if (R/'progress.json').exists() else {}
        put(R/'progress.json',dict(old,stage='stopped',previous=old.get('stage'),error=str(exc),updated=now()))
        raise
if __name__=='__main__':
    for d in [R,S,R/'figures',*[R/f for f in A]]:d.mkdir(exist_ok=True)
    with mutex('runner.lock'):
        with mutex('worker.lock'):pass
        run()

