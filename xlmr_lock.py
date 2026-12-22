"""Preflight gates for XLM-R. Does not inspect any XLM-R test score."""
from pathlib import Path
import json,hashlib,datetime
import pandas as pd
D=Path('runs/xlmr_prepare_42')
def read(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r=read(D/'run.json')
m=read(D/'model.json')
assert __debug__ and r['status']==m['status']=='passed'
assert m==read(Path('runs/xlmr_smoke_42/run.json')) and m['backbone']==m['after']
assert r['source']==sha(Path('xlmr_data.py'))
z=pd.DataFrame(r['lengths'])
assert len(z)==6 and z.query("condition=='raw'").sha256.nunique()==1 and z.query("condition=='full'").sha256.nunique()==3
assert z[['unknown','over256','collisions','truncation_rate']].eq(0).all().all()
f=pd.read_csv(D/'fields.csv')
assert len(f)==156 and (f.source_unique==f.text_unique).all() and (f.text_unique==f.encoded_unique).all()
assert all(list(g.field)==r['feature_order'] for _,g in f.groupby(['seed','condition']))
sources=['xlmr_data.py','xlmr_smoke.py','xlmr_fit.py','xlmr_alignment.py','xlmr_audit.py','xlmr_worker.py','protocol.py','evaluation.py','phobert_pilot.py','phobert_serialization.py']
obj=dict(protocol=sha(Path('XLMR_FROZEN_PROBE_PROTOCOL.md')),sources={n:sha(Path(n)) for n in sources},serialization='V2 field_text, original text, no segmentation, XLMRobertaTokenizerFast, CLS + 26 x (content SEP), no truncation',timestamp=datetime.datetime.now().astimezone().isoformat(),backbone=m['backbone'],inputs=r['lengths'])
with (D/'locked.json').open('x') as out:json.dump(obj,out,indent=2)
print(obj['timestamp'],obj['protocol'])
