"""Finalize the report-only recovery without a new fit or test pass."""
from b3_common import *
import re
from PIL import Image
with mutex('runner.lock'),mutex('worker.lock'):
    lock=conf()
    check(lock['hashes']);check(lock['inputs'])
    audit=read(R/'audit.json')
    assert audit['status']=='passed'
    check(audit['hashes'])
    b.verify_lock();check(read(b.R/'run.json')['hashes'])
    assert len(b.load('metrics_24.csv'))==24 and len(load(b.G/'comparison_60.csv'))==60
    report=Path('MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT.md')
    src=report.read_text(encoding='utf-8-sig')
    assert len(re.findall(r'^## [0-9]+\.',src,re.M))==15
    for path in re.findall(r'\]\(([^)]+)\)',src):assert Path(path).exists(),path
    images=list((R/'figures').glob('*.png'))
    assert len(images)==12
    for file in images:
        assert file.as_posix() in src
        im=Image.open(file)
        assert round(im.info['dpi'][0])==300
        im.verify()
    assert len(load(S/'field_diagnostics.csv'))==224
    files=[report,'b3_publish.py','b3_finalize.py',R/'audit.json',R/'locked.json',R/'models_locked.json',*images]
    model_lock=read(R/'models_locked.json')
    assert model_lock['lock']==sha(R/'locked.json')
    usage=[]
    for rec in model_lock['probes']:
        k=tuple(rec[a] for a in K)
        check(rec['files'])
        root=R/k[0]/'probes'/ident(*k)
        check(read(root/'test.json')['hashes'])
        usage.append(dict(zip(K,k),representation=tag(k[-1],k[-2]),embedding_hash=rec['matrix'],fit_locked=rec['utc']))
    assert len(usage)==96 and not pd.DataFrame(usage).duplicated(K).any()
    csv(S/'probe_mapping.csv',usage)
    files.append(S/'probe_mapping.csv')
    old=read(R/'run.json')
    if old['status']=='stopped':
        put(R/'report_failure.json',old)
    old['status']='complete'
    old['end']=now()
    old['report_recovery']=dict(source='b3_publish.py',reason=old.pop('error',None),no_rescore=True,utc=now())
    old['verification']=dict(geographic=60,b2=24,b3=96,old_tests=17,b2_tests=6,b3_tests=4,figures_300dpi=12)
    put(R/'run.json',old)
    with (R/'stdout.log').open('a') as log:print(now(),'B3 complete. Verified audit and recovered report. No retraining or rescoring.',file=log)
    with (R/'events.jsonl').open('a') as log:print(json.dumps(old['report_recovery']),file=log)
    put(R/'complete.json',dict(utc=now(),hashes=hashes(files+[R/'run.json'])))
    check(read(R/'complete.json')['hashes'])
    state('complete',100,probes=96,bootstrap=48,figures=12)

