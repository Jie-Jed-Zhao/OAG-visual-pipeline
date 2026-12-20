"""Offline battle specimen built on verified CP010 files. Uses Task024 appearance snapshot only."""
from pathlib import Path
import shutil,textwrap,UnityPy
here=Path(__file__).parent
init=(here/'task027.py').read_text('utf-8-sig').split('raster0=raster')[0].replace("out=root/'artifacts/task027'","out=root/'artifacts/task030'")
exec(init)
(out/'.gitignore').write_text('*\n')
cp=root/'artifacts/task029/final';proof=read('reports/checkpoint010/evidence.json')
cp26=(here/'task026.py').read_text('utf-8-sig')
channel=alpha
exec(cp26[cp26.index('def parts(which)'):cp26.index("if '--parts'")])
states=['Idle','Attack','Hit','Chanting']
fn=code[code.index('def battle('):code.index('# Verify the hair')].replace("assert state=='Idle'","assert state in states")
exec(fn)
B,bl=battle(hair)
assert not diff(B,Image.open(prior/'battle-rgba.png'))
B.save(out/'cp009.png')
allbody=body['parts']['body']
face={st:['S2:'+str(t['sprite']) for t in read('reports/task021/mapping.json')['states'][st]] for st in states}
order=list(dict.fromkeys([v for k,v,*_ in bl]+sum(face.values(),[])+allbody))
def name(k):return k.replace(':','_')+'.png'
def share(k):return [t for t,v in trees.items() if k in v['renderers'].values()]
if '--probe' in sys.argv:
 print(face,rows[hair],rows[d['Face']],rows[d['Beard']])
 for k in order:
  im,s,m=get(k);im.save(out/name(k))
  if k not in allbody:print(k,records[k]['name'],im.size,im.getbbox(),records[k]['texture'],len(share(k)))
 print('body',len(allbody),[(k,body['paths'][k]) for k,v in body['renderers'].items() if v in allbody][:3])
 print('hair',rows['S2:7487'])
 print('tree',list(body.keys()))
 flat(B.crop((811,159,1281,629))).save(out/'head.png')
 sys.exit()
import task030_paint as paint
from collections import Counter
def clear():textures.clear();pixels.clear()
def full(st='Idle',ha=hair):
 return battle(ha,st)[0]
def show(im,n):flat(im.crop((811,159,1281,629))).save(out/(n+'.png'))
def frames(tag):
 for st in states:show(full(st),tag+st)
frames('cp')
source={k:get(k)[0] for k in order}
default=files.copy();streams.update(orig);clear()
O,ol=battle(hair);assert bl==ol;O.save(out/'original.png')
frames('original')
# Adopt CP010 metadata, static streams and object IDs exactly.
for a,path in orig.items():
 target=cp/'package'/path.name
 assert digest(path)==proof['installedOriginalSHA256'][path.name]
 assert digest(target)==proof['retainedCandidateSHA256'][path.name]
 streams[a]=target
 if a!='R':
  q=target.with_suffix('')
  assert digest(q)==proof['retainedCandidateSHA256'][q.name]
  assert digest(game/q.name)==proof['installedOriginalSHA256'][q.name]
  files[a]=UnityPy.load(q.read_bytes()).file
clear();P,pl=portrait(hair)
assert not diff(P,Image.open(cp/'portrait.png'))
assert not diff(O,full())
pre=streams.copy()
baseline={k:get(k)[0] for k in order}
assert all(not diff(source[k],baseline[k]) for k in ('R:1730','R:4639','R:4242'))
targets={k:paint.metal(source[k]) for k in allbody}
for k in ('S2:1484','S2:1774'):targets[k]=paint.metal(source[k],.56)
targets['S2:1390']=paint.shield(source['S2:1390'])
for k in ('S2:2469','S2:1077'):targets[k]=paint.hairpaint(source[k])
targets['S2:1067']=paint.beard(source['S2:1067'])
for k in set(sum(face.values(),[])):
 targets[k]=paint.face(source[k],k.split(':')[1])
# Keep every custom mark inside the original mesh.
for k,t in targets.items():
 coverage=mask(k);t.putalpha(ImageChops.multiply(alpha(t),coverage))
 assert t.size==baseline[k].size
 t.save(out/('paint-'+name(k)))
get0=get
def painted(k):
 im,s,m=get0(k);return targets.get(k,im),s,m
get=painted
D,dl=battle(hair);assert dl==bl
D.save(out/'draft.png');frames('draft')
get=get0
if '--draft' in sys.argv:sys.exit()
# Encode against the frozen static package. Each patch is reversible to that exact parent.
expanded={k for k in targets if k.startswith('S2:')}
enc=cp26[cp26.index('groups=collections.defaultdict(list)'):cp26.index("for a in ('R','S2'):\n blob=")]
enc=enc.replace('mask=safe(im)','mask=channel(im).point(lambda v:255 if v>=128 else 0)')
exec(enc)
package=out/'package';package.mkdir(exist_ok=True)
for a in ['R','S2']:
 blob=bytearray(pre[a].read_bytes());startHash=sha(blob);patches=[]
 for (idx,tid),ks in groups.items():
  if idx==a:encode(a,tid,ks,blob,patches)
 exec(textwrap.dedent(cp26[cp26.index(' patches.sort()'):cp26.index('textures.clear();pixels.clear()')]).replace('startHash==digest(orig[a])','startHash==digest(pre[a])'))
for n,h in proof['retainedCandidateSHA256'].items():
 dst=package/n
 if n not in (orig['R'].name,orig['S2'].name):
  shutil.copyfile(cp/'package'/n,dst)
  assert digest(dst)==h
for a in ('S1','S2'):files[a]=UnityPy.load((package/pre[a].name).with_suffix('').read_bytes()).file
streams['S1']=package/pre['S1'].name
clear();F,fl=battle(hair);assert fl==bl
F.save(out/'final.png');frames('final')
assert not diff(P,portrait(hair)[0])
after={k:get(k)[0] for k in order}
changed=[k for k in order if diff(after[k],baseline[k])]
assert set(changed)<=set(targets)
print('changed',len(changed),'untouched',set(targets)-set(changed),flush=True)
report=dict(hashes=hashes,stats=stats,changed=changed,originalStaticMatch=True,cp010StaticPixelMatch=True,order=bl,shared={k:share(k) for k in order},bodyCount=len(allbody),draftMAE=ImageStat.Stat(ImageChops.difference(flat(F),flat(D)),alpha(F)).mean)
def record():(out/'verification.json').write_text(json.dumps(report,indent=2))
record()
