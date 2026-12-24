from task052_base import *
D=read(out/'recovery.json')['candidate'];verify(dest,D)
rev52='052 r2' if '--r2' in sys.argv else '052 r1';bg='#42526b';frames={};metrics={};refs={};male={}
controls=[('Shield',23,7,9),('Archer',2,14,9),('Shield',5,13,3),('Archer',7,8,4)]
for stage,path0 in [('050',pkg),('052',dest)]:
 load(path0)
 for i in [1,10,14]:
  for n in tones:
   a=full(i,n,pair('C1') if stage=='050' else None)
   label='051 C1' if stage=='050' else rev52
   frames[i,n,label]=a
   patch=a.convert('L')
   skin=patch.getpixel((612,570))
   metrics[f'{i}-{n}-{label}']=dict(skin=skin,peakAboveSkin=patch.crop((624,569,635,576)).getextrema()[1]-skin)
   if stage=='052':
    assert a.tobytes()==still('Rogue',3,i,0).tobytes()
    err=ImageChops.difference(a.convert('RGB'),full(i,n,corrected()).convert('RGB'))
    metrics[f'{i}-{n}-{label}']['encodingPeak']=max(x[1] for x in err.getextrema())
 if stage=='052':
  for sheet,box,width in [('A',(550,493,702,645),239),('C',(280,173,924,817),188)]:
   plate(sheet,[(f'FF{i:02} {n} {lab}',frames[i,n,lab].crop(box),bg) for i in [1,10,14] for n in tones for lab in ['051 C1',rev52]],width,width,6)
  record(out/'tones.json',dict(candidate=D,metrics=metrics,tones=tones))
  log('COMPLETE A、C 三肤色近景和常规比例，tones.json。','未完成时运行 scripts/task052_review.py')
 style(-1)
 for i in range(1,15):
  a=still('Rogue',3,i,0)
  refs[stage,i]=a.crop((424,378,752,706))
  if stage=='052':
   assert a.tobytes()==full(i,'Light').tobytes()
   x,y,r,b=ImageChops.difference(refs['050',i],refs[stage,i]).getbbox(alpha_only=False)
   assert x+424>=598 and y+378>=546 and r+424<=666 and b+378<=599
 for j,c in enumerate(controls):
  style(j);a=still(*c);male[stage,j]=a
  if stage=='052':assert male['050',j].tobytes()==a.tobytes()
 print(stage,flush=True)
plate('B',[(f'FF{i:02}  /  {stage}',refs[stage,i],bg) for i in range(1,15) for stage in ['050','052']],258,258,4)
plate('E',[(stage+' '+('%s H%02d F%02d B%02d'%c),male[stage,j].crop((330,240,880,790)),bg) for j,c in enumerate(controls) for stage in ['050','052']],274,274,4)
mix=[('Rogue',35,4,0),('Mage',44,7,0),('Rogue',2,8,0),('Mage',21,9,0),('Mage',7,11,0),('Rogue',34,12,0),('Mage',2,13,0),('Rogue',3,14,0)]
cells=[]
for j,c in enumerate(mix):
 style(j);tone(list(tones)[j%3])
 a=still(*c)
 cells.append((f'052 {c[0]} H{c[1]:02} FF{c[2]:02}',a.crop((85,50,1155,1120)),bg))
 colors['eye']=(31,60,109,255)
 assert bool(diff(a,still(*c)))==(c[2]!=8)
 style(j);tone(list(tones)[j%3]);assert still(*c).tobytes()==a.tobytes()
plate('D',cells,330,330,4)
record(out/'plates.json',dict(candidate=D,build=digest(out/'build.json'),tones=digest(out/'tones.json'),mixed=mix,male=controls,images={p.name:digest(p) for p in (out/'review').glob('*.png')}))
log('COMPLETE A–E，14 脸仅鼻部变化，四个男性对照相同，混搭眼色切换及复原通过。','目检图版，核对 audit.json、tests.log 后运行 scripts/task052_summary.py')
