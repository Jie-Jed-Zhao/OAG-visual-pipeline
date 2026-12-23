from task048_study import *
if '--r2' in sys.argv and __name__=='__main__':
 pass
audit=read(out/'audit.json');D=audit['candidate'];pkg=out/'package'
verify(pkg,D);verify(parent,P)
revision='048 r2' if '--r2' in sys.argv else '048 r1'
review=out/'review';review.mkdir(exist_ok=True)
bg='#354861';faces=names[:5];evidence={}
def plate(name,cells,w,h,cols):
 path=review/(name+'.png')
 grid(cells,w,h,cols,path)
 im=Image.open(path);im.thumbnail((1000,1100));im.save(out/(name+'.png'))
def sample(n):
 return ('Shield',23,int(n[2:]),0) if n[0]=='M' else ('Rogue',3,int(n[2:]),0)
def battleface(im):
 x,y,r,b=im.getbbox();cx=(x+r)//2
 return im.crop((cx-295,max(0,y-10),cx+295,y+480))
def seam(i):
 # Horizontal runs of open background between head and far beard, independent of clothing.
 a=alpha(cached('S1:1796'));beard=alpha(cached(mapping['MB0'+str(i)][0]))
 gaps=[]
 for y in range(566 if i==7 else 573,652):
  edge=max(x for x in range(590,725) if a.getpixel((x,y))>=128)
  start=next((x for x in range(647,746) if beard.getpixel((x,y))>=128),None)
  if start is not None:gaps.append(max(0,start-edge-1))
 return dict(rows=len(gaps),openRows=sum(x>0 for x in gaps),maxGap=max(gaps),area=sum(gaps))
refs={};beards={};tests={};combat={};styles={}
box=(426,370,761,705)
mix=[('Mage',44,9,0),('Rogue',21,9,0),('Shield',5,4,7),('Archer',2,7,8),('Rogue',35,7,0),('Mage',34,4,0),('Shield',9,7,0),('Archer',29,2,9)]
for label,path in [('Original',game),('047 v2',parent),(revision,pkg)]:
 load(path);style(-1)
 for n in faces:refs[label,n]=still(*sample(n)).crop(box)
 if path==game:continue
 evidence[label]={str(i):seam(i) for i in (7,8)}
 for i in (7,8):
  for j,(f,h,look) in enumerate([(7,23,-1),(4,5,1),(9,7,2),(1,23,3)]):
   style(look)
   beards[label,i,j]=still('Shield',h,f,i).crop((414,397,774,757) if j in (0,2) else (577,486,756,665))
 for j,c in enumerate(mix):
  style(j);tests[label,j]=still(*c)
  if path==pkg:assert bool(diff(tests['047 v2',j],tests[label,j]))==(2<=j<=6),j
 for j,n in enumerate(faces):
  c=sample(n);style(-1)
  for pose in ['Idle','Attack']:
   im,log=unit(*c,pose)
   sig=hashlib.sha256(im.tobytes()).hexdigest()
   if path==parent:combat[n+pose]=[sig,log]
   else:
    assert combat[n+pose]==[sig,log]
    styles[n,pose]=battleface(im)
  textures.clear()
 print(label,evidence[label],flush=True)
plate('A',[(n+'   /   '+l,refs[l,n],bg) for n in faces for l in ('Original','047 v2',revision)],365,365,3)
plate('B',sum([[(n+'   /   048 portrait',refs[revision,n],bg)]+[(n+'   /   '+p+' unchanged',styles[n,p],bg) for p in ('Idle','Attack')] for n in faces],[]),310,259,3)
plate('C',[(f'B0{i} F0{[7,4,9,1][j]}   /   {l}',beards[l,i,j],['#338479','#f6dba7','#233755','#7e375b'][j]) for i in (7,8) for j in range(4) for l in ('047 v2',revision)],328,328,4)
controls=[]
for f in (1,7):
 for b0 in (1,2,3,4,9):
  style(-1 if f==1 else 2)
  controls.append((f'F0{f}   /   prior B0{b0}',still('Shield',23,f,b0).crop((428,416,763,751)),'#349987'))
plate('D',controls,305,305,5)
plate('E',[(f'{c[0]} H{c[1]:02} F{c[2]:02} B{c[3]:02} / '+('control' if j in (0,1,7) else '048'),tests[revision,j].crop((0,0,1300,1300) if j in (0,2,3,5,7) else (256,100,956,800)),bg) for j,c in enumerate(mix)],370,370,4)
for n in names:
 style(-1);case=sample(n) if n[1]=='F' else ('Shield',23,1,int(n[2:]))
 im=still(*case);colors['eye' if n[1]=='F' else 'hair']=(65,38,26,255)
 assert diff(im,still(*case));style(-1);assert not diff(im,still(*case))
verify(pkg,D)
dump(out/'plates.json',dict(candidate=D,audit=digest(out/'audit.json'),build=digest(out/'build.json'),images={p.name:digest(p) for p in review.glob('*.png')},gaps=evidence,battle=combat,mixed=mix,tint=names))
resume('审阅图完成','A–E 来自回读包，见 review/ 和 plates.json。战斗十组对照通过。','检查图像及 18 项测试，复读安装与证据链')
