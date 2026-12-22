from c4_common import *
from PIL import Image
import statistics as st, re,posixpath,xml.etree.ElementTree as ET
legacy()
ck=js(P4/'locked_protocol.json')
assert sha(P4/'locked_protocol.json')==read(P4/'locked_protocol.sha256')
assert sha(L4/doc4.name)==sha(doc4)==ck['protocol_sha256'] and sha(A4/'before.json')==ck['sources_sha256']
before=js(A4/'before.json');after={k:sha(k) for k in before}
changed=[k for k in before if before[k]!=after[k]]
assert set(changed)=={p.name for p in guides}
save(A4/'source_integrity.csv',[dict(path=k,before=h,after=after[k],changed=k in changed) for k,h in before.items()])
save(A4/'code_hashes.csv',[dict(path=str(p),sha256=sha(p)) for p in [*sorted(P('.').glob('c4_*.py')),P('pipeline_v2_candidate_a.py')]])
v=get('validation_metrics_48');conv=rd(A4/'convergence.csv');grid=get('paired_comparisons');inter=get('interaction_effects')
assert conv.start_utc.min()>ck['timestamp_utc'] and len(conv)==12 and conv.passed.all()
assert len(list((A4/'local').glob('*.started')))==len(list(M4.glob('*.joblib')))==len(list(V4.glob('*.csv.gz')))==12
assert len(v)==48 and set(v[key4].itertuples(index=False,name=None))==set(itertools.product(primary,models,seeds,conds))
assert set(v.fingerprint)=={c['fingerprint'] for c in ck['configurations']} and v.fingerprint.nunique()==48
pd.testing.assert_frame_equal(v.query('config=="V2"').reset_index(drop=True),get('candidate_a_metrics_12'),check_exact=True)
assert old.source.eq('new').all() and v[v.config!='V2'].source.eq('C3').all()
old=old.drop(columns='source')
pd.testing.assert_frame_equal(v.assign(prevalence=(v.tp+v.fn)/16000).query('config!="V2"')[old.columns].reset_index(drop=True),old.reset_index(drop=True),check_exact=True)
for r in conv.itertuples():
 stem=f'{r.task}_{r.model}_{r.seed}'
 assert sha(M4/(stem+'.joblib'))==r.model_sha256 and sha(V4/(stem+'.csv.gz'))==r.validation_sha256
for r in v.itertuples():
 assert r.fp+r.fn+r.tp+r.tn==16000
 near([r.f1,r.accuracy,r.precision,r.recall,r.predicted_positive_rate,r.balanced_accuracy],[2*r.tp/(2*r.tp+r.fp+r.fn),(r.tn+r.tp)/16000,r.tp/(r.tp+r.fp),r.tp/(r.tp+r.fn),(r.fp+r.tp)/16000,(r.recall+r.tn/(r.tn+r.fp))/2])
w=v.set_index(key4);assert len(grid)==60 and len(inter)==12
for r in grid.itertuples():
 k=(r.task,r.model,r.seed)
 near([getattr(r,c) for c in metrics],w.loc[k+(r.left,),metrics].astype(float)-w.loc[k+(r.right,),metrics].astype(float))
for r in inter.itertuples():
 b=grid[(grid.task==r.task)&(grid.model==r.model)&(grid.seed==r.seed)].set_index(['left','right'])
 near([getattr(r,c) for c in metrics],b.loc[('V2','G1'),metrics].astype(float)-b.loc[('G2','Full'),metrics].astype(float))
for r in get('threshold_analysis').itertuples():
 for c in ['fp','fn','tp','tn','precision','recall','balanced_accuracy','f1','accuracy','predicted_positive_rate']:
  near(getattr(r,'score_step_'+c)+getattr(r,'cutoff_step_'+c),w.at[(r.task,r.model,r.seed,'V2'),'delta_'+c])
 assert abs(r.cutoff_step_fp)+abs(r.cutoff_step_fn)==r.v2_cutoff_only_changes
 assert pd.isna(r.full_to_v2_changed_rows)
for tab,name,keys in [(v,'summary',['model','task','config']),(grid,'comparison_summary',['task','model','left','right']),(inter,'interaction_summary',['task','model']),(get('privacy_utility'),'privacy_utility_summary',['model','config']),(get('operational_error_analysis'),'operational_summary',['model'])]:
 for _,row in get(name).iterrows():
  block=tab
  for k in keys:block=block[block[k]==row[k]]
  assert len(block)==3 and set(block.seed)==set(seeds)
  for col in row.index:
   if col.endswith('_mean'):
    c=col[:-5];nums=block[c].astype(float).tolist()
    near([row[col],row[c+'_std']],[st.mean(nums),st.stdev(nums)])
for r in get('privacy_utility').itertuples():
 for t,f in zip(primary,['privacy','utility']):
  near([getattr(r,f),getattr(r,'delta_'+f)],[w.at[(t,r.model,r.seed,r.config),'roc_auc'],w.at[(t,r.model,r.seed,r.config),'delta_roc_auc']])
assert len(rd(F4/'captions.csv'))==12 and len(list(L4.glob('*.md')))==7
for r in rd(F4/'captions.csv').itertuples():
 with Image.open(F4/'png'/(r.file+'.png')) as im:im.load();assert min(im.info['dpi'])>299
 assert ET.parse(F4/'svg'/(r.file+'.svg')).getroot().tag.endswith('svg')
tables=0;links=[]
for p in [*O.rglob('*.md'),*guides,doc4]:
 s=read(p)
 for u in re.findall(r'\]\(([^)]+)\)',s):
  if not u.startswith('http'):links.append((p,u))
 for block in re.findall(r'(?m)(?:^\|[^\n]+(?:\n|$))+',s):
  lines=block.strip().splitlines();assert len(lines)>1 and len({l.count('|') for l in lines})==1 and re.fullmatch('[ |:-]+',lines[1]),(p,lines[:2]);tables+=1
dump(A4/'audit.json',dict(phase='C4',protocol_sha256=sha(P4/'locked_protocol.json'),c3_lock_verified=c3hash,locked=ck['timestamp_utc'],first_fit=conv.start_utc.min(),seeds=seeds,validation_only=True,preselected_on_same_validation=True,train=48000,validation=16000,conditions={c:len(cols[c]) for c in conds},source_files=len(before),changed_guidance=changed,other_source_changes=0,exact_projection_cells=int(rd(A4/'leakage_checks.csv').cells_verified.sum()),candidate_token_calls=0,lookup='Not applicable — field not released',new_fits=12,converged=12,reused=36,total=48,comparisons=60,interaction_rows=12,model_and_probability_hashes_verified=True,reloaded_validation_checked=True,full_to_v2_decision_changes='not available: C3 has no row probabilities',supplementary_v2_fixed_cutoff=True,figures_per_format=12,reports=7,markdown_tables=tables,local_links=len(links),C5_started=False))
for p,u in links:assert (p.parent/u.split('#')[0]).exists(),(p,u)
def packaged(p):return not any(d in p.parents for d in [M4,V4,A4/'local']) and p!=A4/'before.json'
manifest={p.relative_to(O).as_posix():dict(sha256=sha(p),packaged=packaged(p)) for p in sorted(O.rglob('*')) if p.is_file() and p!=A4/'manifest.json'}
dump(A4/'manifest.json',dict(algorithm='SHA-256',files=manifest))
parts={k:(O/k).read_bytes() for k,r in manifest.items() if r['packaged']}
parts['audit/manifest.json']=(A4/'manifest.json').read_bytes()
for k,b in parts.items():
 assert P(k).suffix in ['.md','.csv','.svg','.png','.json','.sha256']
 if k.endswith('.md'):
  for u in re.findall(r'\]\(([^)]+)\)',b.decode('utf-8-sig')):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),u)) in parts,(k,u)
 if k.endswith('.csv'):
  a=rd(O/k);assert len(a)<600 and not set(a.columns).intersection({'row_index','probability','label','customer_id','name_token','address_token','full_name','address','token_mapping'})
 if not k.endswith('.png'):assert not re.search(rb'hf_[A-Za-z0-9]{20,}|[A-Za-z]:[\\/]Users[\\/]|-----BEGIN .*PRIVATE KEY',b),k
h=lambda b:hashlib.sha256(b).hexdigest()
parts['SHA256SUMS']=''.join(h(v)+'  '+k+'\n' for k,v in sorted(parts.items())).encode()
dest=P('FJCAI2027_C4_RESEARCH_REVIEW.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for k,b in parts.items():z.writestr(k,b)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None and set(z.namelist())==set(parts) and len(z.namelist())==len(parts)
 for line in z.read('SHA256SUMS').decode().splitlines():
  sig,k=line.split('  ',1);assert h(z.read(k))==sig
 for k,r in json.loads(z.read('audit/manifest.json'))['files'].items():
  if r['packaged']:assert h(z.read(k))==r['sha256']
  else:assert k not in z.namelist()
out=dest.with_suffix('.zip.sha256');out.write_text(sha(dest)+'  '+dest.name+'\n',encoding='ascii')
assert sha(dest)==read(out).split()[0]
print(len(parts),dest.stat().st_size,sha(dest),tables,len(links))



