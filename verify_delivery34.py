from b34_details import *
import re
from PIL import Image
manifest=read(N/'manifest.json')
for group in ('files','code','reports'):check(manifest[group])
assert verify()['sources']==sourcecheck()
assert len(remaining())==10
for part in ['validation','test']:
    paths=list((N/(part+'_probabilities')).glob('*.csv.gz'))
    assert len(paths)==134
    print(part,len(paths))
for doc in list(manifest['reports'])+['PROJECT_SCOPE.md','THESIS_ROADMAP.md']:
    for link in re.findall(r'\]\(([^)]+)\)',Path(doc).read_text(encoding='utf-8-sig')):
        assert Path(link).exists(),link
for f in (N/'figures').glob('*.png'):
    with Image.open(f) as im:assert round(im.info['dpi'][0])>=300;im.verify()
a=read(N/'audit.json')
assert len(load(N/'metrics_144.csv'))==a['valid']==134
assert len(load(N/'paired_main_72.csv'))==a['paired']==63
assert len(load(N/'paired_secondary.csv'))==a['secondary']==39
assert len(load(N/'baseline_comparison.csv'))==402
assert len(load(N/'per_class_metrics.csv'))==704
assert len(list((N/'figures').glob('*.png')))==31
progress=read(N/'progress.json')
assert progress['stage']=='partial'
put(N/'progress.json',dict(progress,eta_s=None,terminal=True,failed=10,paired=63,secondary=39))
print('Verified',len(manifest['files']),sha(N/'manifest.json'))
