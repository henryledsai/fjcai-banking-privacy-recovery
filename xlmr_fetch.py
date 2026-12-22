from pathlib import Path
import requests,hashlib,json,subprocess,msvcrt,os
D=Path('runs/xlmr_prepare_42')
lock=(D/'fetch.lock').open('a+b')
msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
(D/'fetch.pid').write_text(str(os.getpid()))
repo='FacebookAI/xlm-roberta-base'
rev='e73636d4f797dec63c3081bb6ed5c7b0bb3f2089'
meta=requests.get(f'https://huggingface.co/api/models/{repo}/revision/{rev}?blobs=true',timeout=60).json()
assert meta['sha']==rev and meta['cardData']['license']=='mit'
if not (D/'source.json').exists():(D/'source.json').write_text(json.dumps(meta,indent=2))
for name in ['config.json','tokenizer_config.json','tokenizer.json','sentencepiece.bpe.model','README.md','model.safetensors']:
    f=D/'model'/name
    r=next(v for v in meta['siblings'] if v['rfilename']==name)
    print(name,r['size'],flush=True)
    tmp=f.with_suffix(f.suffix+'.part')
    if not f.exists() and (not tmp.exists() or tmp.stat().st_size<r['size']):
        subprocess.run(['curl.exe','-fsSL','--retry','4','-C','-','-o',str(tmp),f'https://huggingface.co/{repo}/resolve/{rev}/{name}'],check=True)
    v=f if f.exists() else tmp
    assert v.stat().st_size==r['size']
    if 'lfs' in r:
        with v.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==r['lfs']['sha256']
    else:assert hashlib.sha1(f'blob {r["size"]}\0'.encode()+v.read_bytes()).hexdigest()==r['blobId']
    if v==tmp:tmp.rename(f)
print('verified')
