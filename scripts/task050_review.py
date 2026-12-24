from task050_beard import *
pkg=out/'package';review=out/'review';review.mkdir(exist_ok=True)
D={n:x['candidate'] for n,x in read(out/'build.json')['files'].items()}
def plate(n,c,w,h,cols):
 p=review/(n+'.png');grid(c,w,h,cols,p)
 a=Image.open(p);a.thumbnail((960,990));a.save(out/(n+'.png'))
bg='#42526b'
if __name__=='__main__':
 verify(pkg,D);verify(parent,P)
 refs={};wing={};mixed={};logs={}
 combos=[('Shield',23,7,9),('Archer',5,1,9),('Shield',7,10,9),('Archer',2,12,9)]
 mix=[('Shield',23,4,7),('Archer',2,7,8),('Rogue',21,9,0),('Mage',44,9,0),('Shield',5,11,3),('Archer',7,8,4),('Rogue',35,12,0),('Mage',34,5,0)]
 for stage,path in [('Original',game),('CP015',parent),('050',pkg)]:
  load(path);style(-1)
  if path!=parent:
   for n in faces:refs[stage,n]=still(*sample(n)).crop((429,371,766,708))
  if path==game:continue
  gaps=contact();print(stage,len(gaps),flush=True)
  logs[stage]=dict(gaps=gaps,overlap={})
  for f in [1,4,7,8,10,11,12,13,14]:
   mouth=alpha(cached(ids('M','F',f)[3]))
   logs[stage]['overlap'][f]=sum(ImageChops.multiply(alpha(cached('S2:1855')),mouth).crop((547,573,689,639)).histogram()[128:])
  for j,c in enumerate(combos):
   style([3,1,0,2][j]);wing[stage,j]=still(*c)
  for j,c in enumerate(mix):
   style(j);mixed[stage,j]=still(*c)
   if path==pkg:assert bool(diff(mixed['CP015',j],mixed[stage,j]))==(j>=4)
 assert not gaps
 plate('A',[(n,refs['050',n],bg) for n in faces],242,242,4)
 for g in 'MF':
  plate('B'+g,[(n+'   /   '+label,refs[label,n],bg) for n in faces if n[0]==g for label in ['Original','050']],342,342,4)
 plate('D',[(f'F{combos[j][2]:02} B09   /   '+stage,wing[stage,j].crop(box),['#20d790','#ffe0ac','#203348','#9e4861'][j]) for box in [(553,478,771,696),(326,213,880,767)] for j in range(4) for stage in ['CP015','050']],306,306,4)
 plate('E',[(label(c)+('  control' if j<4 else ''),mixed['050',j].crop((0,0,1300,1300) if j<4 else (263,130,953,820)),bg) for j,c in enumerate(mix)],363,363,4)
 for n in names:
  style(-1);case=sample(n) if n!='MB09' else combos[0]
  im=still(*case);colors['hair' if n=='MB09' else 'eye']=(65,38,26,255)
  assert bool(diff(im,still(*case)))==(n!='MF08'),n
  style(-1);assert not diff(im,still(*case))
 dump(out/'static.json',dict(candidate=D,checks=logs,mixed=mix,MB09=combos,tint=names,exceptEye='MF08',images={p.name:digest(p) for p in review.glob('*.png') if p.stem!='C'}))
 resume('静态回读','A、BM、BF、D、E，见 review 和 static.json，18 项回归通过。','运行 scripts/task050_battle.py，复核图像和安装')
