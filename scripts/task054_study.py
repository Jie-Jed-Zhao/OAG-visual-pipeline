from task054_base import *
from task028_design import empty,line,fill,ellipse,cut
# Reuse only Task050 vector definitions, never its writer or entry point.
q=src('050_art');q=q[q.index('ink='):q.index('  print(k,')]
q=q.replace('def drawface(n):','def render54(n,P,G,I,isolated=False):\n result={}')
q=q.replace('  L=(x-a', '''  if isolated and not far:f=empty()
  x+=P[far][0];y+=P[far][1];oldh=h
  a+=G[far][0];h+=G[far][1];s+=G[far][2]
  L=(x-a''').replace('ry=(h*.91','ry=(oldh*.91')
q=q.replace('  iris=empty()', '  xx+=I[far][0];yy+=I[far][1]\n  if len(I[far])>2:rho+=I[far][2]\n  iris=empty()')
q=q.replace('  fill(f,ink,L,top','  thick+=G[far][3]\n  fill(f,ink,L,top')
q=q.replace('u-6*d','u-(6+G[far][4])*d').replace('u-7*d','u-(7+G[far][4])*d')
exec(q+'  result[k]=dest\n return result')
P0=[[0,0]]*2;G0=[[0]*5]*2
def params(i,c):
 p=[[5,-3],[3,-2]];g=[[0,0,-1,-1,-1],[-4,-1,1,-1,-2]] if i==13 else [[0,-1,0,0,-1],[-4,-2,0,0,-2]]
 gaze=[[1,-1],[2,-1]] if i==13 else [[2,0],[2,0]]
 if c=='L':p=[[8,-5],[6,-4]]
 if c=='U':p=[[0,-5],[0,-5]]
 return [p if c in 'BLU' else P0,g if c=='C' else G0,gaze if c=='D' else P0]
def pix(im):return hashlib.sha256(im.tobytes()).hexdigest()
def diff(a,b):return ImageChops.difference(a,b).getbbox(alpha_only=False)
def compose(g,i,tiles,h=None,b=0,job=None):
 j,h0=config(g);seq=parts(g,h or h0,i,b)
 if job=='Archer':
  c=rows['S1:44426']['M'];seq=seq[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+seq[2:]
 im=Image.new('RGBA',(1300,1300))
 for k,c in seq:
  if k:im.alpha_composite(tint(tiles[k] if k in tiles else cached(k),c))
 return im
def pts(im,box):
 x,y,r,b=box;a=alpha(im.crop(box));return [(x+u,y+v) for u in range(r-x) for v in range(b-y) if a.getpixel((u,v))>=128]
def gap(a,b):
 return round(math.sqrt(min((x-u)**2+(y-v)**2 for x,y in a for u,v in b)),2)
def study(i,conditions,ps=params):
 n='MF'+str(i);ks=mapping[n];w,r,f=ks
 orig=render54(n,P0,G0,P0)
 for k in ks:assert pix(orig[k])==pix(Image.open(root/'artifacts/task050/paint'/idfile(k)))
 def scale(im):return im.resize((1300,1300),Image.Resampling.LANCZOS)
 def zone(im):return alpha(scale(im)).point(lambda v:255 if v>10 else 0).filter(ImageFilter.MaxFilter(5))
 iso=zone(render54(n,P0,G0,P0,True)[f])
 brow=ImageChops.subtract(alpha(cached(f)),iso)
 br=pts(Image.merge('RGBA',[brow]*4),(510,440,705,500))
 head=cached('S1:2423');nose=pts(head,(645,505,678,546));edge=pts(head,(685,470,710,547))
 for c in conditions:
  file=rep/f'{i}-{c}.json';pars=ps(i,c)
  if file.exists():
   old=read(file);assert old['params']==pars and all(digest(out/p)==v for p,v in old['files'].items());continue
  note(f'进行中 {i}-{c} {pars}；完成以 reports/task054/{i}-{c}.json 为准。重跑当前脚本跳过已核实组。')
  painted=render54(n,*pars);tiles={};files54={}
  for k in ks:
   # Only substitute samples whose design changed relative to the exact pre-BC3 source.
   d=ImageChops.difference(painted[k],orig[k]);mask54=Image.new('L',d.size)
   for ch in d.split():mask54=ImageChops.lighter(mask54,ch)
   mask54=mask54.point(lambda v:255 if v else 0)
   native=Image.composite(painted[k],get(k)[0],mask54)
   path=out/f'{i}-{c}-{idfile(k)}';save54(native,path);files54[path.name]=digest(path)
   tiles[k]=scale(native)
  if c=='D':assert not diff(tiles[w],cached(w))
  if c=='A':assert all(not diff(tiles[k],cached(k)) for k in ks)
  eye=tiles[w].copy();ink54=tiles[f].copy();ink54.putalpha(ImageChops.multiply(alpha(ink54),ImageChops.lighter(iso,zone(render54(n,*pars,True)[f]))));eye.alpha_composite(ink54)
  near,far=[pts(eye,bx) for bx in boxes]
  m=marks(tiles[w],tiles[r]);changes={}
  for gender in 'MF':
   name=gender+n[1:];a=op(name+'-A');z=compose(gender,i,{} if c=='X' and gender=='F' else tiles)
   box=diff(a,z);changes[name]=box
   assert (box is None)==(c=='A' or c=='X' and gender=='F')
   if box:assert 505<=box[0]<box[2]<=714 and 463<=box[1]<box[3]<=550,box
   path=out/f'{name}-{c}.png';save54(z,path);files54[path.name]=digest(path)
  data=dict(params=pars,marks=m,farNose=gap(far,nose),farEdge=gap(far,edge),brow=[gap(x,br) for x in [near,far]],changes=changes,files=files54)
  put(file,data);print(i,c,data['farNose'],data['farEdge'],data['brow'],flush=True)
  note(f'完成 MF{i}/FF{i} {c}。参数、样本哈希及间距 {file.name}。下一步继续 {conditions} 后目检。')
def comparison(i,cs):
 return [(g+'F'+str(i)+'   '+c,op(g+'F'+str(i)+'-'+c).crop((468,412,740,632))) for g in 'MF' for c in cs]
if __name__=='__main__':
 load(pkg);look()
 for i in (13,14):
  study(i,'ABLUCD')
  plate(out/f'trial{i}.png',comparison(i,'ABLUCD'),225,182,6)
 note('A/B/C/D 与 L/U 试位完成。下一步选 E 和独立 X。')

