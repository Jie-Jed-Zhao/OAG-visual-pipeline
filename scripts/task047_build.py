"""Run after art. Isolated CP014 child. Task026 BC3 colors + Task029 dedicated face atlases."""
from task047_plan import *
assert baseline()==read(study/'before.json')['history']
switch(cp)
out.mkdir(exist_ok=True)
package=out/'package'
assert not package.exists()
positions={};targets={};qkeys=set()
for tag,i,ks in entries():
 y=8
 for j,k in enumerate(ks):
  if not k:continue
  if tag[1]=='F':
   positions[k]=(8,y);b=Image.open(study/idfile(k)).getbbox();y+=b[3]-b[1]+15
  elif tag=='MB' or j in (1,4):targets[k]=None
 assert y<=512,(tag,i,y)
 for u,k in dynamic(tag[1],i).items():
  if roles[u] in ('hair','eye'):qkeys.add(k)
def art(k):
 a=Image.open(study/idfile(k)).convert('RGBA')
 assert a.size==get(k)[0].size and a.getbbox(),k
 return a
for k in sorted(set(targets)|qkeys):
 targets[k]=art(k)
 assert alpha(targets[k]).tobytes()==alpha(get(k)[0]).tobytes()
keys=list(positions);slots=list(positions.values())
allow=set(keys)|set(targets)
coverage=read(rep/'coverage.json')['inventory']
for name,v in coverage.items():
 if not v['selected']:
  assert not set(v['static'])&allow
  if set(v['battle'])&allow:print('shared',name)
design={k:digest(study/idfile(k)) for k in sorted(allow)}
allow.update(shifts)
dump(out/'allow.json',dict(shifts=shifts,parent=C,design=design,faces=keys,battle=sorted(qkeys),static=sorted(allow-qkeys),roles=roles))
textures.clear()
def safe(im):return alpha(im)
q=src('026')
q=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
q=q.replace("for a in ('R','S2'):","for a in ('S2',):").replace("offset=8 if a=='R' else 0","offset=8").replace("min(t.m_MipCount,3)","min(t.m_MipCount,5)")
q=q.replace('  data=etcpak','  assert not ImageChops.multiply(allow,guard.point(lambda v:255 if v else 0).resize(blocks,Image.Resampling.BOX)).getbbox()\n  data=etcpak')
exec(q)
report=dict(files={},slots={},atlas={},stats=stats,targets=sorted(allow),allow=digest(out/'allow.json'))
blob=bytearray(streams['S2'].read_bytes());patches=[]
for (a,tid),ks in groups.items():encode(a,tid,ks,blob,patches)
assert len(set(p for p,_,_ in patches))==len(patches)
additions={'S2':[(p,new) for p,_,new in patches]}
del blob,patches
targets={k:art(k) for k in keys}
oldmasks={k:mask(k) for k in keys}
q=src('032_build')
exec(q[q.index("q=(here/'task029"):q.index('exec(codec)')])
if shifts:
 s=src('035_build')
 exec(s[s.index('def shift_mesh'):s.index('keys=list(positions)')])
 for k in shifts:get(k)
 assert {records[k]['atlas'] for k in shifts}.isdisjoint(records[k]['atlas'] for k in keys)
 codec=codec.replace(' for aid,ks in groups.items():',' if a=="S2":shift_mesh(put)\n for aid,ks in groups.items():')
exec(codec)
for a in ['S1','S2']:build(a)
n=orig['R'].name
shutil.copyfile(cp/n,package/n)
report['files'][n]=dict(before=C[n],candidate=C[n],restored=C[n])
assert {n:r['restored'] for n,r in report['files'].items()}==C
verify(package,{n:r['candidate'] for n,r in report['files'].items()})
dump(out/'build.json',report)

