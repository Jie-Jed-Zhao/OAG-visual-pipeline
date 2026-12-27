"""Read-only Task076 replay. Run from project root with the existing environment."""
from task076 import *
def replay():
 verifyparent();check()
 st=j(R/'resume.json');build=a.candidate();plan=j(R/'plan.json');au=j(R/'audit.json')
 assert st['plan']==digest(R/'plan.json') and all(digest(p)==v for p,v in plan['dependencies'].items())
 assert all(digest(p)==v for p,v in st['artHashes'].items())
 assert au['candidate']==st['latestVerified']==build['identity']=='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
 assert au['actual']==plan['allow'] and not set(plan['allow'])&set(plan['protected'])
 assert not au['controls']['weaponChanges'] and au['identityRestored']==pin
 rev=build['files'].copy();fwd=B.copy();blocks=0
 for alias,n in [('R',res),('S1','sharedassets1.assets.resS')]:
  buf=bytearray((parent/n).read_bytes())
  def stream():
   for tex,info in build['textures'].items():
    if tex.split(':')[0]!=alias:continue
    patch=W/'patch'/tex.replace(':','_')
    assert digest(patch)==info['patch'] and info['parent']==pin
    yield from struct.iter_unpack('<Q8s8s',zlib.decompress(patch.read_bytes()))
  for offset,b,c in stream():
   assert buf[offset:offset+8]==b and b!=c
   buf[offset:offset+8]=c;blocks+=1
  fwd[n]=sha(buf);assert fwd[n]==build['files'][n]
  del buf
  buf=bytearray((P/n).read_bytes())
  for offset,b,c in stream():
   assert buf[offset:offset+8]==c;buf[offset:offset+8]=b
  rev[n]=sha(buf);del buf
 assert rev==B and fwd==build['files'] and blocks==au['blocks']
 links=j(R/'review.json')
 assert links['identity']==identity(fwd)
 for path,v in links['files'].items():assert digest(path)==v,path
 for path,v in st['evidence'].items():assert digest(path)==v,path
 print(json.dumps(dict(forward=identity(fwd),reverse=identity(rev),blocks=blocks,art=len(st['artHashes']),review=len(links['files']),evidence=len(st['evidence']),installed=identity(A),original=identity(A)),indent=2))
if __name__=='__main__':replay()
