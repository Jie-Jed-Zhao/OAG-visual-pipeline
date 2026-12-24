from task051_base import *
roi=(598,546,666,599);tip=(651,585)
def source():
 result=[]
 for k in [shadow,ink]:
  a=cached(k).crop(roi);print(k,a.getbbox(),extent(a,(0,0,*a.size)))
  assert all(20<x<64 for x in a.getbbox()[::2]) and a.getbbox()[1]>20 and a.getbbox()[3]<53
  result.append(a)
 return result
def shift(pair,dx,dy):
 result=[]
 for a in pair:
  b=Image.new('RGBA',a.size);b.paste(a,(dx,dy))
  assert alpha(b).histogram()==alpha(a).histogram()
  result.append(b)
 return result
def setup(i,h=3,job='Rogue',look=-1):
 style(look)
 seq=parts('F',h,i)
 if job=='Mage':
  c=rows['S1:44428']['F'];seq=seq[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+seq[4:]
 control=still(job,h,i,0)
 tiles=[(k,c,cached(k).crop(roi)) for k,c in seq if k]
 def render(pair):
  a=Image.new('RGBA',pair[0].size)
  for k,c,t in tiles:a.alpha_composite(tint(pair[0] if k==shadow else pair[1] if k==ink else t,c))
  b=control.copy();b.paste(a,roi);return b
 assert render(source0()).tobytes()==control.tobytes()
 return control,render
@lru_cache(None)
def source0():return source()
if __name__=='__main__':
 load(pkg);cells=[];trials=[(0,0),(-7,-6),(-13,-10),(-19,-14)]
 for i in [1,7,14]:
  a,render=setup(i)
  for d in trials:cells.append((f'FF{i:02}    {d}',render(shift(source0(),*d)).crop((460,422,732,694)),'#384561'))
 grid(cells,275,275,4,out/'trial.png')
 note('VERIFIED 共享头 S1:2101 + 2303，试位 trial.png FF01/07/14，原位装配逐像素相等。核心 0/36。','检查 trial.png 后选 P1，编写 scripts/task051_design.py')
