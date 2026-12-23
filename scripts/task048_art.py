from task048_study import *
from task028_design import empty,fill,line,cut,ellipse
q=src('047_art');exec(q[q.index('pairs='):q.index('def expression')])
def expression(g,i,b,f):
 m=g=='M';ink='#261929';rust='#844049'
 def brow(*pts):
  fill(b,'#888295',*pts);line(f,ink,1.6,*pts,pts[0])
 if i==7:
  y=145 if m else 166
  x=190 if m else 174
  brow((x,y),(x+31,y+1,x+74,y+25,x+96,y+46),(x+93,y+49),(x+62,y+24,x+29,y+11,x,y+7))
  r=360 if m else 349
  brow((r,y+13),(r-12,y+16,r-32,y+36,r-45,y+46),(r-42,y+50),(r-26,y+38,r-12,y+24,r,y+20))
  cx,cy=(289,299) if m else (278,310)
  def p(x,y):return (cx+x*(1 if m else .9),cy+y*(1 if m else .94))
  def curve(*args):return sum([p(*args[t:t+2]) for t in (0,2,4)],())
  border=[p(-51,-16),curve(-22,-7,21,-6,42,-13),curve(34,10,21,24,0,24),curve(-27,22,-42,9,-51,-16)]
  fill(f,'#fff9e8',*border)
  fill(f,'#d6c3c6',*border[:2],p(39,-7),curve(20,-2,-27,-3,-48,-10))
  line(f,ink,2.7,*border,border[0])
  teeth=[(-45,-6),(-35,1),(-29,-2),(-20,7),(-14,1),(-4,6),(4,2),(12,8),(19,1),(25,4),(31,-3),(37,-2)]
  if not m:teeth=[(-46,-7),(-36,0),(-31,-3),(-22,9),(-16,1),(-6,5),(1,1),(10,6),(17,0),(23,8),(30,-4),(37,-3)]
  line(f,'#492439',2,*[p(*v) for v in teeth])
  line(f,rust,1.6,p(-55,-16),p(-50,-19),p(-46,-19))
  line(f,rust,1.4,p(-11,29),p(4,30))
  line(f,rust,1.3,(263 if m else 246,y+42),(278 if m else 264,y+51))
 else:other(g,i,b,f,brow)
q=src('036_face')
s=q[q.index('def face'):q.index(" if g=='M':")]+" expression(g,i,b,f)\n"+q[q.index(' for side,'):]
s=s.replace('  eye=empty()',"""  if i==7:
   radius*=.77 if g=='M' else .83
   yy-=1
  eye=empty()""").replace('thick=5 if g==\'M\' else 8','thick=8 if g=="M" else 10')
exec(s)
def render(n,tiles):
 g=n[0];i=int(n[2:])
 return static(parts(g,23 if g=='M' else 3,i),tiles).crop((439,392,751,704))
def painted(n):
 return {k:a for k,a in zip(ids(n[0],'F',int(n[2:])),face(n[0],int(n[2:]))) if k}
if __name__=='__main__':
 load(parent);style(-1)
 cells=[]
 for n in ['MF07','FF07']:
  tiles=painted(n)
  for k,img in tiles.items():img.save(out/('first-'+idfile(k)))
  for label,p,t in [('Original',game,{}),('047',parent,{}),('048 trial',parent,tiles)]:
   load(p);cells.append((n+' '+label,render(n,t),'#455267'))
 grid(cells,344,344,3,out/'first.png')
 resume('首件已绘制','两款 F07 待看 first.png。须 07/08 三版 alpha 相同，CP014 远颊有缝，见 seam.png。其余三脸未画。','看首件后制作余项')
