"""Pose assemblies at serialized transforms only, without Unity animation curves."""
from pathlib import Path
exec(Path('scripts/task030.py').read_text('utf-8-sig').split('B,bl=battle(hair)')[0])
package=out/'package'
report=read('artifacts/task030/verification.json')
for a,path in orig.items():
 streams[a]=package/path.name
 if a!='R':
  q=streams[a].with_suffix('')
  assert digest(q)==proof['retainedCandidateSHA256'][q.name]
  files[a]=UnityPy.load(q.read_bytes()).file
 assert digest(streams[a])==(report['hashes'][a]['candidate'] if a!='S1' else proof['retainedCandidateSHA256'][path.name])
for key,slot in body['renderers'].items():
 if '/WeaponSlot' in body['paths'][key]:
  weapons[key]={'S1:1899':'S2:1484','S1:2236':'S2:1774','S1:2020':'S2:1390'}[slot]
fn=fn.replace('def battle(h,state=', 'def trial(h,state=').replace("'/Armor_05_Idle/'","('/Armor_05_'+pose+'/')").replace(",'S2:2769'",",beard").replace('for g in (rows[h][\'roots\'][0],beard):','for g in filter(None,(rows[h][\'roots\'][0],beard)):')
fn=fn[:fn.index(' items.extend((')]+' items.extend(faces[state])\n'+fn[fn.index(' items.sort'):]
exec(fn)
faces={s:[('S2:'+str(x['renderer']),'S2:'+str(x['sprite'])) for x in read('reports/task021/mapping.json')['states'][s]] for s in states}
beard='S2:2769'
poses={'Idle':'Idle','Attack':'Attack','Hit':'Hit','Casting1':'Chanting','Hostile_Casting':'Chanting'}
ev={}
for pose,state in poses.items():
 im,log=trial(hair,state)
 assert set(weapons.values())<=set(x[1] for x in log)
 im.save(out/('pose-'+pose+'.png'));ev[pose]=log;print(pose,im.getbbox(),flush=True)
 if pose=='Idle':assert not diff(im,Image.open(out/'final.png'))
pose='Idle'
def test(tag,h=hair):
 im,log=trial(h,'Idle')
 flat(im.crop((811,159,1281,629))).save(out/(tag+'.png'))
 return im
b=test('default')
colors0=colors.copy()
pr={}
ref={st:trial(hair,st)[0] for st in states}
for c in colors0:
 colors[c]=(70,54,105,255)
 pr[c]=[]
 for st in states:
  a=trial(hair,st)[0];z=ref[st]
  box=diff(a,z);assert bool(box)==(c!='eye' or st in ['Idle','Attack'])
  pr[c].append(box);colors[c]=(70,54,105,255)
 colors.update(colors0)
colors.update(hair=(68,43,64,255),base=(175,123,76,255),shade=(120,74,48,255),eye=(79,175,235,255))
test('dark');colors.update(colors0)
colors.update(eye=(198,50,30,255),base=(214,158,112,255),shade=(168,103,63,255))
test('red');colors.update(colors0)
beard=None;test('nobeard');test('hair01','S2:7487')
# Face02 uses the same root layout. Obtain state IDs from the GameObjects, not list order.
alt={}
for k,v in trees['S2:3691']['renderers'].items():
 t=tr(o(k).read().m_GameObject.deref_parse_as_object());parent=t.m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name
 alt.setdefault(parent,[]).append((k,v))
assert set(alt)==set(states)
face01=faces;faces=alt
for st in states:flat(trial(hair,st)[0].crop((811,159,1281,629))).save(out/('alt'+st+'.png'))
test('pair','S2:7487')
faces=face01;beard='S2:2769'
for label,src in [('orig',orig),('prev',{a:prior/'package'/q.name if a!='S1' else q for a,q in orig.items()})]:
 streams.update(src);textures.clear()
 for a in ('S1','S2'):files[a]=UnityPy.load((game/orig[a].name).with_suffix('').read_bytes()).file
 for pose,state in poses.items():
  im,log=trial(hair,state)
  assert log==ev[pose];im.save(out/(label+'-'+pose+'.png'))
  if pose=='Idle':assert not diff(im,Image.open(out/('original.png' if label=='orig' else 'cp009.png')))
  if pose=='Attack':
   box=(1040,912,1140,1002)
   print(label,im.crop(box).getbbox(),Image.open(out/'pose-Attack.png').crop(box).getbbox())
 print(label,'all renderer logs matched',flush=True)
(out/'poses.json').write_text(json.dumps(dict(layers=ev,skin=skinlog,tints=pr,face02=alt),indent=2))
