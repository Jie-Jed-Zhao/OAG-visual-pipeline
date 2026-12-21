"""Offline reassembly and regression against accepted frames. No runtime simulation."""
from task035_fast import *
package=out/'package'
build=read(out/'build.json')
log={'changed':[],'static':{},'q':{},'tint':{},'regression':[]}
combos=[('M',1,3,2),('M',12,5,4),('M',24,6,9),('M',29,2,9),('F',4,6,0),('F',15,8,0),('F',26,10,0),('F',32,2,0)]
looks=[((213,173,126),(60,177,180)),((83,67,87),(242,170,46)),((205,212,246),(142,193,76)),((152,76,53),(68,161,239))]
def config(j):
 colors.update(normal)
 if j>=0:
  h,e=looks[j%4];colors.update(hair=h+(255,),eye=e+(255,))
  if j in [2,5]:colors.update(base=(216,157,120,255),shade=(171,113,91,255))
def singles(prefix):
 for tag,i,ks in entries():
  g,t=tag;config(-1)
  a=show(*sample(g,t,i),box=(270,166,900,796))
  a.save(out/f'{prefix}{tag}{i}.png')
  if prefix=='new':
   log['static'][tag+str(i)]=ks
   assert diff(a,Image.open(out/f'old{tag}{i}.png'))
states=['Idle','Attack','Hit','Chanting']
fn=code[code.index('def battle('):code.index('# Verify the hair')].replace("assert state=='Idle'","assert state in states")
q=(here/'task030_poses.py').read_text('utf-8-sig')
exec(q[q.index('for key,slot'):q.index('ev={}')])
fn=fn.replace('  im,s,m=get(v)','  color=roles.get(k,color)\n  im,s,m=get(v)')
exec(fn)
fn2=(here/'task032_base.py').read_text('utf-8-sig')
fn2=fn2[fn2.index('def femaleBattle'):fn2.index('def palette')].replace('femaleBattle','girl')
fn2=fn2[:fn2.index(' items.extend((')]+' items.extend(faces[state])\n'+fn2[fn2.index(' items.sort'):]
exec(fn2.replace('  im,s,m=get(v)','  color=roles.get(k,color)\n  im,s,m=get(v)'))
roles=read(out/'roles.json')
defaultFaces=faces
@lru_cache(None)
def groups(i):
 if i==1:return defaultFaces
 alt={}
 for k,v in trees[rootid('F',i)]['renderers'].items():
  t=tr(o(k).read().m_GameObject.deref_parse_as_object())
  name=t.m_GameObject.deref_parse_as_object().m_Name if i==8 else t.m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name
  alt.setdefault(name,[]).append((k,v))
 assert set(alt)==set(states),(i,alt.keys())
 return alt
def combat(g,h,f,b,p='Idle'):
 global beard,pose,faces
 pose=p;faces=groups(f);beard=rootid('B',b) if b else None
 if g=='M':return trial(ref('H',h),poses[p])
 return girl(p,poses[p],ref('H',h))
if __name__=='__main__':
 verify(package,{n:v['candidate'] for n,v in build['files'].items()})
 male=colors.copy();palette();normal=colors.copy()
 singles('old')
 use(cp);layer.cache_clear()
 ks=set(build['targets'])|set(build['slots'])
 old={k:get(k)[0] for k in ks}
 for j,c in enumerate(combos):
  config(j);im,items=combat(*c)
  im.save(out/f'preQ{j}.png');log['q'][str(j)]=items
 use(package);layer.cache_clear()
 for k in sorted(ks):
  im=get(k)[0]
  if diff(old[k],im):log['changed'].append(k)
  if k in shifts:
   box=ImageChops.offset(Image.open(out/('paint-'+idfile(k))),*shifts[k])
   mask0=alpha(box).point(lambda v:255 if v>=40 else 0)
   mask1=alpha(im).point(lambda v:255 if v>=40 else 0)
   hit=ImageChops.multiply(mask0,mask1).histogram()[255]/max(1,mask0.histogram()[255])
   log.setdefault('shiftCoverage',{})[k]=hit
   assert hit>.87,(k,hit)
 print('unchanged',ks-set(log['changed']),flush=True)
 colors.update(male)
 assert not diff(portrait('S2:7509')[0],Image.open(out.parent/'task029/final/portrait.png'))
 for p in poses:
  im,_=combat('M',23,1,1,p)
  assert not diff(im,Image.open(out.parent/f'task030/pose-{p}.png')),p
  config(-1);im,_=combat('F',3,1,0,p)
  assert not diff(im,Image.open(out.parent/f'task032/{p}.png')),p
  colors.update(male)
 config(-1)
 for i,key in [(1,'1base'),(6,'6base')]:
  assert not diff(show('F',3,i,box=(0,0,1300,1300)),Image.open(cp.parent/(key+'.png')))
 log['regression']=['M23/1/1','F03/1','F03/6',*poses]
 print('CP012 matches',flush=True)
 singles('new');proofsheet('reload')
 for j,c in enumerate(combos):
  config(j)
  show(*c,box=(210,130,1050,1300)).save(out/f'full{j}.png')
  im,items=combat(*c);assert items==log['q'][str(j)]
  im.save(out/f'unit{j}.png')
  print(j,c,im.getbbox(),flush=True)
  if j in (0,1,2,5,6,7):
   for p in ('Attack','Hit','Casting1'):
    frame,items=combat(*c,p);frame.save(out/f'{p}{j}.png')
    log['q'][p+str(j)]=items
 for tag,i,ks in entries():
  g,t=tag;config(-1);args=sample(g,t,i)
  base=show(*args);v='eye' if t=='F' else 'hair'
  colors[v]=(140,52,22,255);changed=diff(base,show(*args))
  assert bool(changed)!=(tag=='FF' and i==8)
  log['tint'][tag+str(i)]=changed
  config(-1);assert not diff(base,show(*args))
 (out/'check.json').write_text(json.dumps(log,indent=2))
