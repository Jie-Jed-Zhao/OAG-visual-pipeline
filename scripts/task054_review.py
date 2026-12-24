from task054_base import *
rev=out/'review'
def cell(n,c,box,label=None):
 return (label or n+'   '+c,op(n+'-'+c).crop(box))
names54=['MF13','MF14','FF13','FF14']
headbox=(310,211,910,811);facebox=(444,389,756,701)
plate(rev/'A.png',[cell(n,c,headbox,n+'   '+lab) for c,lab in [('original','Original'),('A','052 r2')] for n in names54]+[cell('MF'+i,c,headbox,'MF'+i+'   '+lab) for i in ['13','14'] for c,lab in [('A','H23 clean'),('stubble','H23 B01'),('hair','H05 B01'),('gear','H23 B01 Archer')]],231,231,4)
for i,q in [('13','B'),('14','C')]:
 cells=[]
 for g in 'MF':
  for c,lab in zip('ABCDE',['052 r2','Position','Lids','Gaze','Combined']):
   cells.append(cell(g+'F'+i,c,facebox,g+'F'+i+'   '+c+'   '+lab))
 plate(rev/(q+'.png'),cells,268,268,5)
cs='AERX'
plate(rev/'D.png',[cell(n,c,(453,414,737,648),n+'   '+c+'   '+lab) for n in ['MF13','FF13','MF14','FF14'] for c,lab in zip(cs,['052 r2','Shared','Far only','Independent' if n[0]=='M' else 'Fixed A'])],276,228,4)
plate(rev/'E.png',[cell(job+i,c,(240,156,968,884),lab+i+'   '+c) for i in ['13','14'] for job,lab in [('Shield','H23 B01   M'),('Archer','H05 B00   M'),('Rogue','H03   F')] for c in cs],172,172,4)
cells=[]
for i in ['13','14']:
 for c in cs:
  d=read(rep/f'{i}-{c}.json');a=op('MF'+i+'-'+c).crop((628,462,722,556)).resize((246,246),Image.Resampling.NEAREST)
  draw=ImageDraw.Draw(a)
  for x,y in [m[1]['center'] for m in d['marks']]:
   x=(x-628+.5)*246/94;y=(y-462+.5)*246/94;draw.ellipse((x-4,y-4,x+4,y+4),outline='#00ffec',width=2)
  cells.append((f"{i} {c}   N {d['farNose']}   L {d['farEdge']}",a))
plate(rev/'F.png',cells,246,246,4)
note('review/A–F 六板完成，下一步逐张目检并运行 task054_check.py。')
