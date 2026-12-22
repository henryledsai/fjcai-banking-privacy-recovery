"""Preflight gates for mDeBERTa-v3. Does not inspect any mDeBERTa-v3 test score."""
from pathlib import Path
import json,hashlib,datetime
import pandas as pd
D=Path('runs/mdeberta_prepare_42')
def read(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
r=read(D/'run.json')
m=read(D/'model.json')
assert __debug__ and r['status']==m['status']=='passed'
assert m==read(Path('runs/mdeberta_smoke_42/run.json')) and m['backbone']==m['after']
assert r['source']==sha(Path('mdeberta_data.py'))
assert r['serialization']==m['serialization']=='V2 field_text, original text, no word segmentation, DebertaV2Tokenizer (SentencePiece spm.model), CLS + 26 x (content SEP), right padding, no truncation'
z=pd.DataFrame(r['lengths'])
assert len(z)==6 and z.query("condition=='raw'").sha256.nunique()==1 and z.query("condition=='full'").sha256.nunique()==3
assert z[['unknown','over256','collisions','truncation_rate']].eq(0).all().all()
f=pd.read_csv(D/'fields.csv')
assert len(f)==156 and (f.source_unique==f.text_unique).all() and (f.text_unique==f.encoded_unique).all()
assert all(list(g.field)==r['feature_order'] for _,g in f.groupby(['seed','condition']))
sources=['mdeberta_data.py','mdeberta_smoke.py','mdeberta_fit_v2.py','mdeberta_alignment_v2.py','mdeberta_audit_v2.py','mdeberta_worker_v2.py','protocol.py','evaluation.py','phobert_pilot.py','phobert_serialization.py']
assert not any(Path('runs').glob('mdeberta_frozen_probe_seed*/test_probabilities.csv'))
assert not any(Path('runs').glob('mdeberta_frozen_probe_seed*/validation_probabilities.csv'))
assert read(D/'locked.json')['protocol']==sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL.md'))
obj=dict(previous_lock=sha(D/'locked.json'),max_iter=5000,protocol=sha(Path('MDEBERTA_FROZEN_PROBE_PROTOCOL_V2.md')),sources={n:sha(Path(n)) for n in sources},serialization=r['serialization'],timestamp=datetime.datetime.now().astimezone().isoformat(),backbone=m['backbone'],inputs=r['lengths'])
with (D/'locked_v2.json').open('x') as out:json.dump(obj,out,indent=2)
print(obj['timestamp'],obj['protocol'])
