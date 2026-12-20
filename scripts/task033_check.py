"""Read candidate from disk in a fresh process. Inspect changes to portrait slots and regression renders."""
from task033_base import *
manifest=read(out/'build.json')
bundle=out/'package'
verify(game,parent['originalSHA256']);verify(cp,parent['jointSHA256']);verify(source,hashes)
verify(bundle,{k:v['candidate'] for k,v in manifest['files'].items()})
maleColors=colors.copy()
palette()
use(source)
oldkeys={k for i in range(1,15) for k,c in layers(i) if k}
def snapshot():return {k:hashlib.sha256(get(k)[0].tobytes()).hexdigest() for k in oldkeys}
before=snapshot()
for i in [1,6]:
 im=static(layers(i));im.save(out/f'prev{i}.png')
 if i==1:assert not diff(im,Image.open(prev/'final.png'))
colors.update(maleColors)
use(bundle)
q=(here/'task032_check.py').read_text('utf-8-sig')
exec(q[q.index("hair=d['Hair']"):q.index('base=static')])
portrait(hair)[0].save(out/'male.png')
for pose,state in poses.items():
 assert not diff(femaleBattle(pose,state)[0],Image.open(prev/(pose+'.png'))),pose
after=snapshot()
changed=sorted(k for k in before if before[k]!=after[k])
assert set(changed)<=set(manifest['slots'])
assert all(k in changed for i in (1,6) for k in rows[fid(i)]['F'] if k)
print('changed',changed,flush=True)
result=dict(changed=changed,checked=len(before),male=['portrait',*poses],femaleFace01Q=list(poses),tints={},faces={},geminiNZD=0)
normal=colors.copy()
for i,key in [(1,'A1'),(6,'B2')]:
 seq=layers(i);base=static(seq);base.save(out/(key+'.png'))
 result['faces'][key]=seq
 for tag,change in [('iris',dict(eye=(255,176,47,255))),('hair',dict(hair=(123,68,49,255))),('skin',dict(base=(216,157,120,255),shade=(171,113,91,255)))]:
  colors.update(change);im=static(seq);im.save(out/(key+tag+'.png'))
  box=diff(im,base);assert box
  if tag=='iris':assert box[1]>480 and box[3]<570
  result['tints'][key+tag]=box;colors.update(normal)
 for h in ['S2:7487','S2:7490']:
  static(layers(i,h)).save(out/(key+h[-2:]+'.png'))
 assert not diff(base,static(seq))
 assert not diff(base,static(layers(i)))
assert diff(static(layers(1)),static(layers(6)))
assert not diff(static(layers(1)),Image.open(out/'A1.png'))
(out/'check.json').write_text(json.dumps(result,indent=2))
print(result['tints'])
