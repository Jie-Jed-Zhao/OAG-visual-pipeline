from task047_plan import *
from functools import lru_cache
pkg=out/'package'
D={n:v['candidate'] for n,v in read(out/'build.json')['files'].items()}
verify(pkg,D)
q=src('043_render')
exec("def draw(items,mount,am,ab,images=None):\n"+q[q.index(' items.sort'):q.index(' return panel,log')]+' return panel,log')
q=src('030_poses');exec(q[q.index('for key,slot'):q.index('fn=fn.replace')])
native={'S2:2364':'eye','S2:968':'eye','S2:2331':'shade','S2:2505':'shade','S2:2469':'hair','S2:1077':'hair','S2:1098':'hair','S2:1067':'hair','S2:1007':'shade','S2:2344':'hair','S2:2406':'hair'}
def unit(job,h,f,b,p):
 rid={'Shield':'S1:3876','Rogue':'S1:8059','Archer':rows['S1:44426']['roots'][0],'Mage':rows['S1:44428']['roots'][1]}[job]
 tree=trees[rid];mgr=inv['managers'][rid]
 m=world(tr(o(mgr['hair']).read()));assert m==world(tr(o(mgr['face']).read()))
 state={'Casting1':'Chanting','Strike':'Attack'}.get(p,p)
 if f==9 and state=='Chanting':state='Casting'
 path={'Shield':'/Armor_05_'+p+'/','Rogue':'/Armor_04_'+p+'/','Mage':'/Armor_03_'+p+'/','Archer':'/Archer_Armor_01_Male'+('' if p=='Idle' else '_'+p)+'/'}[job]
 items=[]
 for u,v in tree['renderers'].items():
  if not v or not ('/Head_Template/' in tree['paths'][u] or path in tree['paths'][u]):continue
  if job=='Archer':v={'R:2971':'S2:1609','R:2884':'S2:1542'}.get(v,v)
  if job=='Shield':v=weapons.get(u,v)
  items.append((u,v))
 assert len(items)>4,(job,p,items)
 for t,i in [('H',h),('B',b),('F',f)]:
  if not i:continue
  group=[]
  for u,v in dynamic(t,i).items():
   if not v:continue
   r=o(u).read();assert r.m_Sprite.m_PathID==int(v[3:])
   if t=='F' and tr(r.m_GameObject.deref_parse_as_object()).m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name!=state:continue
   if v in native:roles[u]=native[v]
   group.append((u,v))
  assert group,(t,i,state)
  items.extend(group)
 return draw(items,m,mgr,tree)
@lru_cache(38)
def cached(k):
 if len(textures)>5:textures.clear()
 return get(k)[0].resize((1300,1300),Image.Resampling.LANCZOS)
def still(job,h,f,b):
 g='M' if job in ('Shield','Archer') else 'F'
 seq=parts(g,h,f,b)
 if job in ('Archer','Mage'):
  c=rows['S1:44426' if g=='M' else 'S1:44428'][g]
  seq=seq[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+seq[2 if g=='M' else 4:]
 im=Image.new('RGBA',(1300,1300))
 for k,c in seq:
  if k:im.alpha_composite(tint(cached(k),c))
 return im
palette();normal=colors.copy()
looks=[((251,224,171),(86,174,184)),((98,74,106),(232,155,71)),((175,90,58),(121,220,157)),((221,231,255),(90,154,233))]
def style(j):
 colors.update(normal)
 if j<0:return
 h,e=looks[j%4];colors.update(hair=h+(255,),eye=e+(255,))
 if j%3==1:colors.update(base=(170,111,84,255),shade=(117,69,62,255))
cases=[('Shield',5,4,7),('Archer',2,7,8),('Shield',7,9,0),('Archer',23,9,7),
 ('Rogue',2,4,0),('Mage',7,7,0),('Rogue',21,9,0),('Mage',34,4,0),('Rogue',35,7,0),('Mage',44,9,0),
 ('Shield',5,1,8),('Mage',34,6,0),('Shield',9,7,0),('Rogue',21,12,0),
 ('Shield',23,1,1),('Rogue',3,1,0),('Archer',29,2,9),('Mage',4,10,0)]
def label(c):return '%s  H%02d F%02d B%02d'%c
if __name__=='__main__':
 logs={};frames=out/'frames';frames.mkdir(exist_ok=True)
 for stage,path in [('A',cp),('B',pkg)]:
  if stage=='A' and shifts:
   original=read(study/'assembly.json')
   assert original['cases']==list(map(list,cases))
   assert digest(study/'assembly.json')==read(study/'plates.json')['inputs']['assembly.json']
   logs=original['items']
   for n,h in original['frames'].items():
    if n.startswith('A'):
     shutil.copyfile(study/'frames'/n,frames/n)
     assert digest(frames/n)==h
   continue
  switch(path);cached.cache_clear()
  for tag,i,ks in entries():
   g,t=tag;style(-1)
   c=('Shield' if g=='M' else 'Rogue',i if t=='H' else (23 if g=='M' else 3),i if t=='F' else 1,i if t=='B' else 0)
   a=still(*c);name=tag+str(i)
   a.save(frames/(stage+name+'.png'))
   if stage=='B':
    assert diff(a,Image.open(frames/('A'+name+'.png')))
    colors['eye' if t=='F' else 'hair']=(132,50,19,255)
    assert diff(a,still(*c))
    style(-1);assert not diff(a,still(*c))
  for j,c in enumerate(cases):
   style(j);print(stage,j,flush=True)
   def saveframe(p,im):
    file=str(j)+p+'.png';im.save(frames/(stage+file))
    if stage=='B':
     delta=diff(im,Image.open(frames/('A'+file)))
     assert bool(delta)==(j<14 and not (j==12 and p=="Hit")),(j,p,delta)
   saveframe('still',still(*c))
   for p in ['Idle','Strike' if c[0]=='Mage' else 'Attack','Hit','Casting1']:
    if c[2]==12 and p=="Casting1":continue
    im,items=unit(*c,p);saveframe(p,im)
    key=str(j)+p
    if stage=='A':logs[key]=items
    else:assert logs[key]==items
   textures.clear()
 verify(pkg,D)
 dump(out/'assembly.json',dict(candidate=D,cases=cases,items=logs,frames={p.name:digest(p) for p in frames.glob('*.png')}))


