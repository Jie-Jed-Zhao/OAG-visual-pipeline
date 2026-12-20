"""Independent disk-only audit of the combined package. No writes to installation."""
from pathlib import Path
import hashlib,json,struct,zlib
from PIL import Image, ImageChops
from task024_save import game
p=Path('artifacts/task030')
load=lambda f:json.loads(f.read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(f):
 with f.open('rb') as b:return hashlib.file_digest(b,'sha256').hexdigest()
v=load(p/'verification.json')
m=load(Path('reports/checkpoint010/evidence.json'))
assert __debug__
out={}
for n,h in m['retainedCandidateSHA256'].items():
 q=p/'package'/n
 assert digest(game/n)==m['installedOriginalSHA256'][n]
 assert digest(Path('artifacts/task029/final/package')/n)==h
 a={'resources.assets.resS':'R','sharedassets2.assets.resS':'S2'}.get(n)
 if a:
  b=bytearray(q.read_bytes());r=v['hashes'][a];d=(p/(a+'.delta.zlib')).read_bytes()
  assert sha(b)==r['candidate'] and sha(d)==r['delta']
  d=zlib.decompress(d);i=end=count=0
  while i<len(d):
   off,size=struct.unpack_from('<QB',d,i);i+=9
   assert size in (8,16) and end<=off and off+size<=len(b)
   assert b[off:off+size]==d[i+size:i+2*size]
   b[off:off+size]=d[i:i+size];i+=size*2;end=off+size;count+=1
  assert sha(b)==h==r['original'] and r['records']==count
  del b
 else:assert digest(q)==h
 out[n]=dict(package=digest(q),recoveredParent=h,installationVerified=True)
poses=load(p/'poses.json');curves=poses['layers']
assert len(curves)==5 and len(poses['tints'])==4
assert set(v['changed'])=={k for g in v['stats'].values() for k in g['targets']}
assert all(k not in v['changed'] for k in ['R:1730','R:4639','R:4242'])
check=Image.new('RGB',(360,120),'#35465e')
spot=[]
for i,label in enumerate(['orig','prev','pose']):
 im=Image.open(p/(label+'-Attack.png')).crop((1032,910,1152,1030))
 check.paste(im,(120*i,0),im)
 spot.append(im.getchannel('A').crop((45,50,78,80)).getextrema())
check.save(p/'spot-ab.png')
evidence=dict(files=out,spotAlpha=spot,actionCount=len(curves),parentSHA=m['referenceSHA256'],scripts={f.name:digest(f) for f in Path('scripts').glob('task030*.py')})
assert digest(Path('artifacts/task029/final/portrait.png'))==m['referenceSHA256']
print(spot,len(poses['skin']),len(v['changed']))
(p/'audit.json').write_text(json.dumps(evidence,indent=2))
