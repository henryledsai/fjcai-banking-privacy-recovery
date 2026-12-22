from c6_dashboard import *
from c6_audit import paper
from PIL import Image
def enrich():
 q=table('evidence_registry')
 f=R/'extended_attribute_b3_3_official/validation_test.csv';ref=rd(f)
 for i,r in q[(q.phase=='C3')&(q.unit=='reuse')].iterrows():
  row=ref[(ref.target=='balance')&(ref.branch==('primary' if r.condition=='Full' else 'ablation'))&(ref.condition=='full')&(ref.model==r.method)&(ref.seed==r.seed)]
  near(row.validation.item(),r.value)
  q.loc[i,'origin']=f.as_posix();q.loc[i,'origin_line']=row.index.item()+2
 q['file_sha256']=q.file.map({f:sha(f) for f in q.file.unique()})
 save(D/'evidence_registry.csv',q)
 reg=[]
 for f in [Z/'run.json',Q/'locked_protocol.json',O/'protocol/locked_protocol.json',U/'protocol/locked_protocol.json',V/'protocol/locked_protocol.json',*sorted({P(k) for k in table('v1_360').protocol.unique()})]:
  reg.append(dict(source=f.as_posix(),sha256=sha(f)))
 save(D/'protocol_versions.csv',reg)
 groups=[]
 for p in sorted(R.glob('*/audit/manifest.json')):
  if p.parent.parent not in [B,C,Q,O,T,U,V]:continue
  groups.append(dict(source=p.as_posix(),sha256=sha(p),entries=len(js(p)['files']),audit=sha(p.with_name('audit.json'))))
 save(A/'historical_manifests.csv',groups)
 build_dash()
def check():
 assert sha(paper)==js(A/'manuscript.json')['sha256']
 assert len(list(L.glob('*.md')))==12 and len(list(J.glob('*.schema.json')))==13
 for f in L.glob('*.md'):
  for m in re.findall(r'\]\(([^)]+)\)',read(f)):assert (L/m).is_file(),(f,m)
  assert '\ufffd' not in read(f)
 for s in J.glob('*.schema.json'):
  obj=js(J/s.name.replace('.schema',''));validate(obj,js(s))
  try:validate(dict(**obj,invalid=0),js(s))
  except AssertionError:pass
  else:raise AssertionError
 for row in table('dashboard_catalog').itertuples():
  values=js(J/(row.topic+'.json'))[row.section]
  assert len(values)==row.count
  f=D/(row.source+'.csv')
  if f.exists():
   a=rd(f);assert a.astype(object).where(a.notna(),None).to_dict('records')==values
 for i in range(1,9):
  with Image.open(F/f'{i:02}.png') as im:
   assert min(im.info['dpi'])>299.9;im.verify()
  import xml.etree.ElementTree as ET
  assert ET.parse(F/f'{i:02}.svg').getroot().tag.endswith('svg')
 q=table('evidence_registry')
 assert len(q)==q.id.nunique() and set(q.result_key)<=set(q.id)
 for f,g in q.groupby('file'):
  a=rd(f)
  for row in g.itertuples():
   key='score' if row.phase=='B4' else 'outer_A_roc_auc' if row.phase=='C52' else row.metric
   near(row.value,a.iloc[row.line-2][key])
 for f in D.glob('*.csv'):
  t=rd(f);assert len(t)<1500 and not set(t.columns)&{'row_index','customer_id','full_name','address','email','phone','password','origin_province','exit','y_true'}
 for f,v in js(A/'historical_hashes.json').items():assert sha(f)==v,f
 print('OK',len(list(D.glob('*.csv'))),len(q),len(js(A/'historical_hashes.json')))
if __name__=='__main__':
 enrich();check()
