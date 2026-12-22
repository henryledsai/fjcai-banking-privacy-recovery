"""Cross-check B3.1 metadata against the feature expressions actually executed by protocol.py."""
from extended_b31 import *
from PIL import Image
import ast,inspect
def load(name):return pd.read_csv(R/(name+'.csv'))
assert __debug__
expressions={}
for node in ast.walk(ast.parse(inspect.getsource(p.release_features))):
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Subscript):
        dest=node.targets[0].slice
        if isinstance(dest,ast.Constant) and dest.value in derived:
            expressions[dest.value]={x.slice.value for x in ast.walk(node.value) if isinstance(x,ast.Subscript) and isinstance(x.slice,ast.Constant)}
assert set(expressions)==set(derived)
for f,parents in expressions.items():
    assert parents==set(re.findall('[a-z_]+',derived[f]))
d=load('data_dictionary')
assert d.field.nunique()==len(d)==26 and d.missing_inventory.sum()==0
d['derived']=['|'.join(k for k,v in derived.items() if f in re.findall('[a-z_]+',v)) or '-' for f in d.field]
for row in d.itertuples():
    assert set(row.derived.split('|'))-{'-'}=={k for k,v in expressions.items() if row.field in v}
save('data_dictionary',d)
a=load('target_distribution_train')
assert a.groupby(['seed','target'])['count'].sum().eq(48000).all()
assert a.groupby('seed').size().eq(19).all()
assert len(load('feature_lineage'))==87
tests=load('leakage_audit')
assert len(tests)==36 and tests.select_dtypes('bool').drop(columns='raw_ratio_dependency_checked').all().all()
assert tests[tests.policy=='common'].groupby(['condition','seed']).serialization_sha256.nunique().eq(1).all()
fs=load('proposed_feature_sets')
for (name,policy),g in fs.groupby(['target','policy']):
    assert g.field.tolist()==fields(name,policy) and name not in g.field.values
    if name=='balance':assert 'balance_income_ratio' not in g.field.values
assert not load('joint_proxy_train').near_flag.any() and not load('proxy_train').near_flag.any()
meta=j(R/'audit.json')
assert meta['existing_evidence']==old()
assert meta['paper_sha256']==sha('../../../FINAL_NCKH_FJCAI2027.docx')
files=list(Path('.').glob('EXTENDED_ATTRIBUTE_*.md'))
assert len(files)==4
links=0
for f in files+[Path('PROJECT_SCOPE.md'),Path('THESIS_ROADMAP.md')]:
    for path in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
        assert Path(path).exists(),path
        links+=1
figures=list((R/'figures').glob('*.png'))
assert len(figures)==3
for path in figures:
    im=Image.open(path)
    assert round(im.info['dpi'][0])==300
    im.verify()
meta.update(source_sha256=sha('extended_b31.py'),verification_code_sha256=sha(__file__),
    verified_dependencies={k:sorted(v) for k,v in expressions.items()},verification='passed',
    dictionary_correction='Matched complete identifiers and cross-checked AST to avoid false age substring in engagement_score.',
    output_hashes={f.as_posix():sha(f) for f in files+figures+list(R.glob('*.csv'))},links_checked=links,
    recommendations={'married':'CONDITIONAL GO','occupation':'GO','balance':'GO (relative median train only)'})
(R/'audit.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
print(meta['verification'],links,len(meta['output_hashes']),meta['verified_dependencies'])

