"""PowerShell entry point for interrupted B3.3 runs. Never refit."""
from audit_b33 import *
from figures_b33 import draw
from reports_b33 import make
from PIL import Image
import re
def files():
    return {f.as_posix():sha(f) for f in O.rglob('*') if f.is_file() and f.name not in ['process.lock','progress.json','manifest.json','events.log'] and not f.name.startswith('tmp_')}
def finish():
    cfg=verify()
    if (O/'manifest.json').exists():
        a=read(O/'manifest.json')
        assert files()==a['files']
        for f,h in a['documents_and_code'].items():assert sha(f)==h,f
        print('Verified',len(a['files']),'artifacts')
        return
    assert read(O/'started.json')['lock']==sha(LOCK)
    if not (O/'predictions.json').exists():score(cfg)
    assert read(O/'predictions.json')=={n:sha(O/probfile(n)) for n in cfg['records']}
    if not (O/'audit.json').exists():
        boot(cfg)
        results(cfg)
        audit(cfg)
    a=read(O/'audit.json')
    assert a['status']=='passed' and a['code']==sha('audit_b33.py')
    if len(list((O/'figures').glob('*.png')))!=13:draw()
    figs=list((O/'figures').glob('*.png'))
    assert len(figs)==13
    for path in figs:
        with Image.open(path) as im:
            assert round(im.info['dpi'][0])==300
            im.verify()
    make()
    docs=[DOC33,Path('EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT.md'),Path('MONTHLY_IR_ABLATION_OFFICIAL_REPORT.md'),Path('EXTENDED_ATTRIBUTE_B3_4_TRANSFORMER_PLAN.md'),Path('THESIS_ROADMAP.md'),Path('PROJECT_SCOPE.md')]
    for f in docs:
        s=f.read_text(encoding='utf-8-sig')
        for link in re.findall(r'\]\(([^)]+)\)',s):assert Path(link).exists() or link==(O/'manifest.json').as_posix(),link
        assert '| nan |' not in s
    assert '216/360' in docs[-1].read_text(encoding='utf8') and '216/360' in docs[-2].read_text(encoding='utf8')
    assert 'Ran 9 tests' in (O/'tests.txt').read_text(encoding='utf16') and (O/'tests.txt').read_text(encoding='utf16').strip().endswith('OK')
    assert cfg==verify()
    save('run.json',dict(status='completed',lock=sha(LOCK),opened=read(O/'started.json')['utc'],audited=a['utc'],versions=versions(),test_seconds=50.38,bootstrap_seconds=41.76,audit_seconds=a['seconds'],main=36,ablation=12,total_main=216,previous=180,planned=360,training=False,transformer=False,tests=9,figures=13))
    save('manifest.json',dict(status='verified',utc=now(),files=files(),documents_and_code={str(p):sha(p) for p in docs+list(Path('.').glob('*_b33.py'))},pipelines=cfg['records'],test_files={n:probfile(n) for n in cfg['records']}))
    progress('completed',48,48,datetime.fromisoformat(read(O/'started.json')['utc']).timestamp())
if __name__=='__main__':
    with guard(),threadpool_limits(limits=1):finish()
