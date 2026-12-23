from task048_study import *
assert out.name=='r2'
pkg=out/'package';D={k:x['candidate'] for k,x in read(out/'build.json')['files'].items()};verify(pkg,D)
load(pkg);style(3)
cells=[];data={}
for i in (7,8,9):
 k=ids('M','B',i)[0]
 head=alpha(cached('S1:1796'));beard=alpha(cached(k))
 gaps=[]
 for y in range(555 if i!=8 else 570,652):
  x=max(x for x in range(570,735) if head.getpixel((x,y))>=128)
  r=next((x for x in range(647,746) if beard.getpixel((x,y))>=128),None)
  if r and r>x+1:gaps.append([y,r-x-1])
 data[i]=dict(gaps=gaps,lipOverlap={})
 for f in (1,4,7,9):
  mouth=alpha(cached(ids('M','F',f)[3]))
  data[i]['lipOverlap'][f]=sum(ImageChops.multiply(beard,mouth).crop((547,573,689,639)).histogram()[128:])
 panel=still('Shield',23,7,i)
 cells.append((f'B0{i}  F07  /  r2',panel.crop((574,475,760,693)),'#18d49b'))
 print(i,len(gaps),max([x[1] for x in gaps] or [0]),data[i]['lipOverlap'])
grid(cells,352,405,3,out/'contact.png')
dump(out/'contact.json',dict(candidate=D,checks=data,image=digest(out/'contact.png')))
