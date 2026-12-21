"""Patch BC3 blocks locally. No new atlas slots or serialized metadata."""
from task040_shape import *
expected=hashes.copy()
k4=beardid(4)
get(ink)
targets={ink:bridge(True),k4:wing(4)}
for k,im in targets.items():im.save(out/idfile(k))
def safe(im):
 m=Image.new('L',im.size)
 m.paste(255,(640,1300-548,680,1300-490))
 return m
q=source('026')
codec=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
codec=codec.replace("for a in ('R','S2'):","for a in ('S1','S2'):").replace('min(t.m_MipCount,3)','min(t.m_MipCount,5)')
codec=codec.replace('  desired.paste','  if a=="S2":mask.paste(0,(506,0,im.width,im.height))\n  desired.paste')
assert 'if a=="S2"' in codec
exec(codec)
report={'files':{},'stats':stats,'targets':list(targets)}
q=source('029');exec(q[q.index('def sha('):q.index('def rect(')])
for (a,tid),ks in groups.items():
 blob=bytearray(streams[a].read_bytes());patches=[]
 encode(a,tid,ks,blob,patches)
 assert patches and stats[f'{a}:{tid}']['mips'][0]['blocks']
 commit_copy(streams[a],[(off,new) for off,old,new in patches])
 del blob
for n,h in expected.items():
 if n not in report['files']:
  shutil.copyfile(before/n,package/n)
  report['files'][n]=dict(before=h,candidate=h,restored=h)
assert expected=={n:v['restored'] for n,v in report['files'].items()}
verify(package,{n:v['candidate'] for n,v in report['files'].items()})
(out/'build.json').write_text(json.dumps(report,indent=2))
