from c51_audit import *
import posixpath
assert __debug__
before=js(A/'before.json')
after={k:sha(k) for k in before}
changed=[k for k in before if before[k]!=after[k]]
assert set(changed)=={p.name for p in guides}
save(A/'source_integrity.csv',[dict(file=k,sha256_before=v,sha256_after=after[k],changed=k in changed) for k,v in before.items()])
save(A/'analysis_files.csv',[dict(file=p.name,sha256=sha(p)) for p in sorted(P('.').glob('c51_*.py'))])
m=data('partition_overlap');assert len(m)==81
z=rd(Z/'split_indices.csv').pivot(index='row_index',columns='seed',values='partition')
for r in m.itertuples():
 assert ((z[r.seed1]==r.part1)&(z[r.seed2]==r.part2)).sum()==r.shared
for r in rd(B/'statistics/seed_overlap.csv').itertuples():
 assert ((z[r.seed_a]=='test')&(z[r.seed_b]=='test')).sum()==r.shared
for r in rd(Q/'audit/overlap.csv').itertuples():
 assert ((z[r.seed1]==r.part1)&(z[r.seed2]==r.part2)).sum()==r.shared
assert len(z)==80000 and z.eq('test').any(axis=1).sum()==38990 and z.eq('train').all(axis=1).sum()==17427
assert data('three_seed_patterns').records.sum()==data('exposure_patterns').records.sum()==80000
assert len(data('temporal_audit'))==11 and data('temporal_audit').unknown_provenance.sum()==6
c=data('cost_scenarios');b=data('cost_break_even');orig=rd(O/'data/threshold_analysis.csv').query('task=="churn"').set_index(['model','seed'])
assert len(c)==60 and len(data('cost_summary'))==20
for r in c.itertuples():
 a=orig.loc[(r.model,r.seed)]
 step='score_step' if r.policy=='V1_fixed' else 'total_delta'
 near(r.delta,a[step+'_fp']+r.ratio*a[step+'_fn'])
for r in b.itertuples():
 if pd.notna(r.positive_break_even):near(r.delta_fp+r.positive_break_even*r.delta_fn,0)
 else:assert r.delta_fp*r.delta_fn>=0
for r in data('cost_summary').itertuples():
 g=c[(c.model==r.model)&(c.policy==r.policy)&(c.ratio==r.ratio)]
 assert len(g)==3
 near([g.delta.mean(),g.delta.min(),g.delta.max(),g.delta.std()],[r.mean_delta,r.minimum,r.maximum,r.sample_sd])
assert len(list(L.glob('*.md')))==9 and len(data('residual_design'))==7
assert len(data('split_artifacts'))==34 and data('split_artifacts').relation.eq('exact_order').sum()==24
links=[];tables=0
for p in [*T.rglob('*.md'),*guides]:
 s=read(p)
 for u in re.findall(r'\]\(([^)]+)\)',s):
  if not u.startswith('http'):links.append((p,u))
 for block in re.findall(r'(?m)(?:^\|[^\n]+(?:\n|$))+',s):
  lines=block.strip().splitlines()
  assert len(lines)>1 and len({l.count('|') for l in lines})==1 and re.fullmatch('[ |:-]+',lines[1]),(p,lines[:2])
  tables+=1
dump(A/'audit.json',dict(phase='C5.1',status='review and design only',independent_confirmation='NO-GO',internal_robustness='CONDITIONAL GO',retrospective_description='GO',dataset_sha256=sha(raw),split_sha256=sha(Z/'split_indices.csv'),rows=80000,unique_source_ids=80000,customer_independence_verified=False,independent_source_verified=False,split_files=34,seed_pairs_checked=3,overlap_matrix_cells=81,test_union=38990,proposed_pool=41010,always_train=17427,proposed_pool_with_prior_validation=23583,cost_rows=60,cost_summaries=20,temporal_fields=11,unknown_provenance=6,source_hashes_checked=len(before),manifest_files_verified={'B4':109,'C1_C2':64,'C3':53,'C4':102},changed_guidance=changed,other_changes=0,source_documents=len(rd(A/'document_index.csv')),reports=9,markdown_tables=tables,local_links=len(links),new_fits=0,new_scoring=0,test_scoring=False,new_embeddings=0,folds_created=0,C5_2_executed=False,forecast_fits_if_approved=120))
for p,u in links:assert (p.parent/u.split('#')[0]).exists(),(p,u)
h=lambda t:hashlib.sha256(t).hexdigest()
parts={p.relative_to(T).as_posix():p.read_bytes() for p in sorted(T.rglob('*')) if p.is_file() and p not in [A/'before.json',A/'manifest.json']}
for k,bts in parts.items():
 assert P(k).suffix in ['.md','.csv','.json']
 if k.endswith('.md'):
  for u in re.findall(r'\]\(([^)]+)\)',bts.decode()):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),u)) in parts,(k,u)
 if k.endswith('.csv'):
  a=rd(T/k)
  assert len(a)<1000 and not set(a.columns).intersection({'row_index','id','probability','full_name','address','label','token','customer_id'})
 assert not re.search(rb'hf_[A-Za-z0-9]{20,}|[A-Za-z]:[\\/]Users[\\/]|-----BEGIN .*PRIVATE KEY',bts)
dump(A/'manifest.json',dict(algorithm='SHA-256',files={k:h(v) for k,v in parts.items()}))
parts['audit/manifest.json']=(A/'manifest.json').read_bytes()
parts['SHA256SUMS']=''.join(h(v)+'  '+k+'\n' for k,v in sorted(parts.items())).encode()
dest=P('FJCAI2027_C5_1_RESEARCH_REVIEW.zip')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for k,v in parts.items():z.writestr(k,v)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None and len(z.namelist())==len(parts) and set(z.namelist())==set(parts)
 for line in z.read('SHA256SUMS').decode().splitlines():
  sig,k=line.split('  ',1);assert h(z.read(k))==sig
 for k,sig in json.loads(z.read('audit/manifest.json'))['files'].items():assert h(z.read(k))==sig
out=dest.with_suffix('.zip.sha256');out.write_text(sha(dest)+'  '+dest.name+'\n',encoding='ascii')
assert read(out).split()[0]==sha(dest)
print(len(parts),dest.stat().st_size,sha(dest),tables,len(links),len(before))


