"""Reverse Task015 patch into a NEW workspace file. Never writes installation files.
Defaults reproduce the original stream under artifacts/task015/rollback-check/.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def workspace(p):
    p=p.resolve();p.relative_to(ROOT.resolve())
    return p
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,default=ROOT/'artifacts/task015/package/sharedassets2.assets.resS')
    ap.add_argument('--output',type=Path,default=ROOT/'artifacts/task015/rollback-check/sharedassets2.assets.resS')
    args=ap.parse_args();src=workspace(args.input);dst=workspace(args.output)
    if dst.exists():raise FileExistsError('Refuse overwrite')
    spec=json.loads((ROOT/'reports/task015/patch.json').read_text(encoding='utf-8'))
    if src.stat().st_size!=spec['file_size'] or digest(src)!=spec['patched_sha256']:raise ValueError('Input is not the exact Task015 patched stream')
    # Validate all before/after records before writing anything.
    with src.open('rb') as f:
        last=-1
        for p in sorted(spec['patches'],key=lambda p:p['offset']):
            offset=p['offset'];old=bytes.fromhex(p['old_hex']);new=bytes.fromhex(p['new_hex'])
            assert len(old)==len(new)==8 and offset>=last and offset+8<=spec['file_size']
            f.seek(offset);assert f.read(8)==new;last=offset+8
    dst.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents accidental overwrite even if another process creates dst.
    with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,4*1024*1024)
    with dst.open('r+b') as f:
        for p in spec['patches']:f.seek(p['offset']);f.write(bytes.fromhex(p['old_hex']))
    result={'input':str(src),'output':str(dst),'restored_sha256':digest(dst),'expected_original_sha256':spec['original_sha256'],
            'input_unchanged':digest(src)==spec['patched_sha256'],'bytes':dst.stat().st_size}
    assert result['restored_sha256']==spec['original_sha256'] and result['input_unchanged']
    log=dst.parent/'rollback-validation.json'
    with log.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))
if __name__=='__main__':main()
