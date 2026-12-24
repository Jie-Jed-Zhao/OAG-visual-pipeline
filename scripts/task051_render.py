from task051_design import *
review=out/'review';review.mkdir(exist_ok=True)
bg='#475870'
def sheet(name,cells,size,cols):
 path=review/(name+'.png')
 temp=out/('draft-'+name+'.png')
 grid(cells,*size,cols,temp)
 im=Image.open(temp);save(im,path)
 im.thumbnail((1150,1080),Image.Resampling.LANCZOS);save(im,out/(name+'.png'))
def group(tag,i,cs,h=3,job='Rogue',look=-1):
 folder=out/tag;folder.mkdir(exist_ok=True)
 case=f'FF{i:02}'
 path=folder/(case+'.json')
 if path.exists():
  d=read(path);assert d['conditions']==cs and d['setup']==[job,h,look]
  assert all(digest(folder/n)==v for n,v in d['images'].items())
  return
 note('IN PROGRESS '+tag+' '+case+' '+str(cs)+'，以 '+tag+'/*.json 为已验证组。','运行 scripts/task051_render.py '+tag)
 a,render=setup(i,h,job,look);files0={};changes={}
 for c in cs:
  b=render(pair(c))
  box=ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()
  assert (box is None)==(c=='A0')
  if box:assert roi[0]<=box[0]<box[2]<=roi[2] and roi[1]<=box[1]<box[3]<=roi[3]
  assert alpha(a).tobytes()==alpha(b).tobytes()
  changes[c]=box
  p=folder/(case+'-'+c+'.png');save(b,p)
  assert Image.open(p).tobytes()==b.tobytes()
  files0[p.name]=digest(p)
 dump(path,dict(setup=[job,h,look],colors=colors.copy(),conditions=cs,images=files0,changes=changes))
 done=sorted(p.stem for p in folder.glob('*.json'))
 note('VERIFIED '+tag+' '+str(done)+' × '+str(cs)+f'，{tag}/{case}.json 记录装配和差分。余 '+str([x for x in (core if tag=='core' else range(1,15)) if f'FF{x:02}' not in done]),'运行 scripts/task051_render.py '+tag+' 跳过已验证组并拼图')
def panel(tag,i,c,box,label=''):
 title=f'FF{i:02}   {c}'+label
 with Image.open(out/tag/f'FF{i:02}-{c}.png') as im:return (title,im.crop(box),bg)
if __name__=='__main__':
 load(pkg)
 for s in 'ABC':
  for x,y in zip(shift(pair(s+'0'),*dxy),pair(s+'1')):assert x.tobytes()==y.tobytes()
 if sys.argv[1]=='core':
  for i in core:group('core',i,conds)
  sheet('A',[panel('core',i,c,(510,470,710,650)) for i in (4,7) for c in conds],(391,352),3)
  sheet('B',[panel('core',i,c,(421,386,743,708)) for i in core for c in conds],(312,312),6)
  sheet('C',[panel('core',i,c,(271,169,923,821)) for i in core for c in conds],(192,192),6)
  note('COMPLETE 核心 36/36，review/A、B、C。NOT STARTED 泛化及报告。','检查 A.png B.png C.png 选泛化条件')
 if sys.argv[1]=='mix':
  cs=['A0','B1','C1'];cells=[]
  for i,h in enumerate([44,7,35,34,2,21,3,44,21,35,7,34,2,3],1):
   job='Mage' if i%2 else 'Rogue';look=[1,0,2,4,3,1,2,3,0,1,2,3,4,1][i-1]
   group('mix',i,cs,h,job,look)
   for c in cs:cells.append(panel('mix',i,c,(365,312,801,748),f'   H{h:02} {job}'))
  sheet('D',cells,(238,238),6)
  sheet('E',[panel('mix',i,c,(80,45,1150,1115)) for i in [3,6,11,14] for c in cs],(300,300),3)
  note('COMPLETE 泛化 14×3，review/D.png、E.png，A0、B1、C1。','目检 D/E，运行 scripts/task051_check.py 后写报告')
