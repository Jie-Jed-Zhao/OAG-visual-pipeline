"""075 read-only recovery rehearsal. No game or historical files written."""
from pathlib import Path
import hashlib,json,struct,zlib
if not __debug__:raise RuntimeError('assertions required')
W=Path('artifacts/task075');R=Path('reports/task075')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def identity(h):return hashlib.sha256(json.dumps(h,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def replay():
 src=Path('artifacts/task074-r1/package');orig=read(R/'input.json')['parent']
 assert identity(orig)=='995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8'
 assert {p.name:digest(p) for p in src.iterdir()}==orig
 revision=read(R/'revision.json');audit=read(R/'audit.json')
 out={}
 for iteration in (1,2):
  build=read((R/'iteration1' if iteration==1 else R)/'build.json')
  result=orig.copy()
  for a,n in [('R','resources.assets.resS'),('S1','sharedassets1.assets.resS')]:
   buf=bytearray((src/n).read_bytes())
   for tex,item in build['textures'].items():
    if tex.split(':')[0]!=a:continue
    patch=W/('patch2' if iteration==2 and tex in revision['textures'] else 'patch')/tex.replace(':','_')
    assert digest(patch)==item['patch']
    for off,b,c in struct.iter_unpack('<Q8s8s',zlib.decompress(patch.read_bytes())):
     assert buf[off:off+8]==b
     buf[off:off+8]=c
   result[n]=hashlib.sha256(buf).hexdigest();del buf
  assert result==build['files'] and identity(result)==build['identity']
  out[iteration]=identity(result)
 assert out[1]==revision['first'] and out[2]==audit['candidate']==read(R/'review.json')['identity']
 assert {p.name:digest(p) for p in (W/'package').iterdir()}==result
 assert all(digest(Path(p))==v for p,v in read(R/'review.json')['files'].items())
 print(json.dumps(dict(parent=identity(orig),forward=out,reverse=read(R/'reverse.json')['identity'],reviewFiles=len(read(R/'review.json')['files'])),indent=2))
if __name__=='__main__':replay()
