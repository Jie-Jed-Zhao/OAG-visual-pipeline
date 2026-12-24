from task051_study import *
from task028_design import path
dxy=(-13,-10)
tiles=out/'tiles';tiles.mkdir(exist_ok=True)
def design(code):
 # Curves in source pixels relative to the anterior turn of the tip.
 scale=9
 w,h=source0()[0].size
 sh,ln=[Image.new('RGBA',(w*scale,h*scale)) for _ in range(2)]
 def draw(layer,color,*p):
  pts=path(p)
  ImageDraw.Draw(layer).polygon([((tip[0]-roi[0])*scale+x*3,(tip[1]-roi[1])*scale+y*3) for x,y in pts],color)
 if code=='B':
  draw(sh,(255,230,222,160),(-14,3),(-8,5,-5,2,0,0),(-2,4,-9,8,-14,3))
  draw(ln,'#593141',(-6,-14),(-6,-7,0,-4,0,0),(0,2,-4,4,-8,4),(-5,3,-2,1,-2,0),(-2,-2,-7,-6,-6,-14))
  draw(ln,'#9b5555',(-16,3),(-14,2,-12,3,-11,4),(-13,4,-14,3,-16,3))
 elif code=='C':
  draw(sh,(255,231,219,96),(-7,-21),(-4,-10,-3,-7,0,0),(-1,3,-5,6,-9,7),(-14,6,-18,4,-21,2),(-13,3,-8,1,-6,-2),(-4,-5,-8,-13,-7,-21))
  draw(sh,(255,219,219,211),(-20,2),(-15,1,-13,4,-9,3),(-5,2,-3,0,0,0),(-1,3,-6,7,-10,7),(-14,6,-16,4,-20,2))
  draw(ln,'#50293b',(-7,-19),(-7,-8,0,-5,0,0),(0,3,-6,5,-10,6),(-8,4,-2,2,-2,0),(-2,-3,-9,-8,-7,-19))
  draw(ln,'#87444a',(-19,3),(-18,1,-14,1,-12,4),(-15,3,-17,3,-19,3))
  draw(ln,(255,246,232,175),(-10,-2),(-9,-4,-6,-4,-5,-2),(-6,-1,-8,-1,-10,-2))
 else:raise ValueError(code)
 return [a.resize((w,h),Image.Resampling.LANCZOS) for a in (sh,ln)]
def pair(c):return [Image.open(tiles/(c+'-'+k+'.png')).convert('RGBA') for k in ('shade','line')]
if __name__=='__main__':
 load(pkg)
 for c in conds:
  p=source0() if c=='A0' else design(c[0]) if c[1]=='0' else shift(pair(c[0]+'0'),*dxy)
  for a,k in zip(p,['shade','line']):save(a,tiles/(c+'-'+k+'.png'))
  assert all(x.tobytes()==y.tobytes() for x,y in zip(pair(c),p))
  note('VERIFIED '+c+' tiles/ 两层，P0=(651,585)，P1=(638,575)。位移试验 -7,-6 偏小，-19,-14 在 FF01 偏高。核心 0/36。','若未满 12 张则 scripts/task051_design.py，否则检查 sketch.png 后做核心矩阵')
 cells=[]
 for i in [4,7]:
  a,render=setup(i)
  for c in conds:cells.append((f'FF{i:02}  {c}',render(pair(c)).crop((545,490,702,647)),'#44556b'))
 grid(cells,239,239,6,out/'sketch.png')
