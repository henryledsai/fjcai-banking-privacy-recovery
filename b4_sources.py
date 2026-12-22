from pathlib import Path as P
import hashlib,json,zipfile,xml.etree.ElementTree as ET,io,gzip,csv,re,itertools
import pandas as pd,numpy as np
R=P('runs')
G,B,F,H,U,V,W,Z=[R/x for x in ['transformer_comparison_final','multi_attribute_b2_official','multi_attribute_b3','extended_attribute_b3_3_official','extended_attribute_b3_4','extended_attribute_b3_4_1_recovery','extended_attribute_b3_4_complete','final_reconstruction']]
O=R/'multi_attribute_b4_final'
M,A,S,D,I,L=[O/x for x in ['master','ablation','statistics','dashboard_data','audit','reports']]
paper=P('../../../FINAL_NCKH_FJCAI2027.docx')
for d in [M,A,S,D,I,L,O/'figures/png',O/'figures/svg']:d.mkdir(exist_ok=True,parents=True)
def sha(p):
    with P(p).open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def rd(p):return pd.read_csv(p,float_precision='round_trip',encoding='utf-8-sig')
def js(p):return json.loads(P(p).read_text(encoding='utf-8-sig'))
def dump(p,a):P(p).write_text(json.dumps(a,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
def save(p,a):pd.DataFrame(a).to_csv(p,index=False,na_rep='NA',encoding='utf-8-sig')
def near(a,b):np.testing.assert_allclose(a,b,rtol=0,atol=1e-12)
def scan():
    req='AGENTS PROJECT_SCOPE THESIS_ROADMAP README RECOVERY FINAL_RECONSTRUCTION reconstruction_protocol THESIS_PROJECT_ASSESSMENT PHOBERT_COMPLETE_RESEARCH_REPORT VIDEBERTA_COMPLETE_RESEARCH_REPORT XLMR_COMPLETE_RESEARCH_REPORT MDEBERTA_COMPLETE_RESEARCH_REPORT TRANSFORMER_COMPARISON_FINAL_REPORT MULTI_ATTRIBUTE_B1_AUDIT MULTI_ATTRIBUTE_PROXY_AUDIT MULTI_ATTRIBUTE_B1_1_REPORT MULTI_ATTRIBUTE_B2_OFFICIAL_REPORT MULTI_ATTRIBUTE_B3_OFFICIAL_REPORT EXTENDED_ATTRIBUTE_FEASIBILITY_REPORT EXTENDED_ATTRIBUTE_LEAKAGE_AUDIT EXTENDED_ATTRIBUTE_B3_3_OFFICIAL_REPORT MONTHLY_IR_ABLATION_OFFICIAL_REPORT EXTENDED_ATTRIBUTE_B3_4_OFFICIAL_REPORT EXTENDED_ATTRIBUTE_B3_4_1_RECOVERY_REPORT EXTENDED_ATTRIBUTE_B3_4_COMPLETE_REPORT EXTENDED_ATTRIBUTE_B4_FINAL_PLAN'.split()
    docs={f.stem.lower():f for f in [*R.rglob('*.md'),*P('.').glob('*.md')] if O not in f.parents}
    files={docs[n.lower()] for n in req}|{paper,*P('.').glob('*PROTOCOL*.md')}
    for d in [G,B,F,H,U,V,W,Z,P('paper_reference'),R/'extended_attribute_b3_1',R/'multi_attribute_b1_1',R/'reconstruction_check_080615/paper_audit',R/'extended_attribute_b3_2',*R.glob('*_research_final'),*R.glob('*_frozen_probe_seed*'),*R.glob('*_frozen_probe_summary')]:
        files.update(f for f in d.rglob('*') if f.is_file() and (f.suffix in ['.csv','.json'] or f.name.endswith('.csv.gz')) and 'preflight_01' not in f.parts)
    historical={}
    for d,k in [(F,'audit'),(B,'run'),(H,'manifest'),(U,'manifest'),(V,'manifest'),(W,'manifest')]:
        x=js(d/(k+'.json'))
        for key,h in x.get('files',x.get('hashes',{})).items():
            if P(key) in files:historical[P(key)]=h
    for (d,name),row in zip([(G,'paired_intervals_30'),(B,'paired_intervals_12'),(F,'paired_intervals_48')],rd(R/'extended_attribute_b3_1/existing_evidence.csv').itertuples()):
        historical[d/(row.source+'.csv')]=row.metrics_sha256;historical[d/(name+'.csv')]=row.ci_sha256
    historical[W/'manifest.json']='65a2de30852ceb6388045ba6b0e949d532e99f516bf5c4cb1b89227c6c5b4afb'
    historical[V/'manifest.json']='39359cb57b94f636b74821a2f9c7668f3223ce8a871e5a9eeaf7c2da9c03d6e2'
    historical[U/'manifest.json']='80b64210509a2f007a4eec0157ace7753a30c9c8b86675f2747726ce1f4c0db4'
    index=[]
    for p in sorted(files):
        h=sha(p);count=None
        if p.suffix=='.md':
            s=p.read_text(encoding='utf-8-sig');count=len(s.splitlines())
            if p.stem in req:print(p.name,count,s.splitlines()[0][:85])
        elif p.suffix=='.json':js(p)
        elif p.suffix in ['.csv','.gz']:
            with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='') as stream:
                count=sum(1 for line in stream)-1
        index.append(dict(path=p.as_posix(),sha256=h,lines_or_records=count,match_prior='not_pinned' if p not in historical else ('yes' if h==historical[p] else 'no')))
    save(I/'source_integrity.csv',index)
    print(len(index),[e['path'] for e in index if e['match_prior']=='no'])
    assert not any(e['match_prior']=='no' for e in index)
def compare():
    tree=ET.fromstring(zipfile.ZipFile(paper).read('word/document.xml'))
    txt=lambda c:''.join(i.text or '' for i in c.findall('.//{*}t')).strip()
    assert 'Controlled Attribute-Inference Evaluation' in txt(tree)
    tables=[[[txt(c) for c in row.findall('{*}tc')] for row in t.findall('{*}tr')] for t in tree.findall('.//{*}tbl')]
    comp=rd(Z/'paper_comparison.csv');ref={}
    for no,table,cols in zip(range(3,8),['IV','V','VI','VII','VIII'],['precision_mean recall_mean f1_mean roc_auc_mean','ap_mean pr_auc_mean balanced_accuracy_mean roc_auc_std','delta_auc lower_95 upper_95','threshold tn fp fn tp','roc_auc_mean ap_mean f1_mean']):
        for row in tables[no][1:]:
            if table in ['VI','VII']:
                model,seed=row[:2];seed=int(seed);condition=row[2] if no==6 else ''
                vals=[row[3],*row[4].split('/')] if no==6 else row[2:]
            else:
                model,condition=row[0].split();seed=0;vals=row[1:]
            for k,v in zip(cols.split(),vals):ref[table,model,condition,seed,k]=float(v)
    assert len(ref)==len(comp)==122
    summaries=rd(Z/'summary.csv').set_index(['task','model','condition'])
    runs=rd(Z/'metrics.csv');interval=rd(Z/'paired_auc_intervals.csv').set_index(['model','seed'])
    assert len(runs)==108 and js(Z/'run.json')['fits']==60
    for row in comp.fillna({'seed':0,'condition':''}).itertuples():
        key=row.table,row.model,row.condition,int(row.seed),row.metric
        assert ref[key]==row.published,key
        if row.table=='VI':v=interval.loc[(row.model,row.seed),row.metric]
        elif row.table=='VII':v=runs[(runs.task=='geography')&(runs.model==row.model)&(runs.seed==row.seed)&(runs.condition==row.condition)][row.metric].item()
        else:v=summaries.loc[(row.task,row.model,row.condition),row.metric]
        near(v,row.reconstructed)
        assert (round(float(v),row.decimals)==row.published)==row.matches_printed_precision
    assert comp.matches_printed_precision.sum()==47
    save(I/'paper_cells_122.csv',comp.assign(docx_verified=True))
if __name__=='__main__':
    compare();scan()
