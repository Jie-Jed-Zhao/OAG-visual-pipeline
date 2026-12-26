from task058_plan import *
def refine(image,bc,w,h,valid):
 # BC3 color is a four-entry palette, independent of the eight alpha bytes.
 approx=decode0(bc,w,h)
 err=ImageChops.difference(approx.convert('RGB'),image.convert('RGB'))
 r,g,b=err.split()
 bad=ImageChops.multiply(ImageChops.lighter(r,ImageChops.lighter(g,b)),alpha(image)).point(lambda v:255 if v>32 else 0).resize((w//4,h//4),Image.Resampling.BOX)
 result=bytearray(bc);changed=0
 def pack(p):return (round(p[0]*31/255)<<11)|(round(p[1]*63/255)<<5)|round(p[2]*31/255)
 def rgb(v):
  r,g,b=v>>11,(v>>5)&63,v&31
  return (r*8+(r>>2),g*4+(g>>4),b*8+(b>>2))
 def mse(p,q):return (p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2
 for i,flag in enumerate(bad.tobytes()):
  if not flag or not valid[i]:continue
  x=i%(w//4)*4;y=i//(w//4)*4;box=x,y,x+4,y+4
  pts=image.crop(box).get_flattened_data();vis=[p for p in pts if p[3]>=24]
  if not vis:continue
  hi,lo=map(pack,(max(vis,key=lambda p:sum(p[:3])),min(vis,key=lambda p:sum(p[:3]))))
  hi,lo=max(hi,lo),min(hi,lo)
  a0,b0=rgb(hi),rgb(lo)
  pal=[a0,b0,tuple((x*2+y)//3 for x,y in zip(a0,b0)),tuple((x+y*2)//3 for x,y in zip(a0,b0))]
  cost=bits=0
  for j,p in enumerate(pts):
   loss,k=min((mse(p,c),u) for u,c in enumerate(pal))
   cost+=p[3]*loss;bits|=k<<(2*j)
  if cost<sum(p[3]*mse(p,q) for p,q in zip(pts,approx.crop(box).get_flattened_data())):
   struct.pack_into('<HHI',result,i*16+8,hi,lo,bits);changed+=1
 return bytes(result),changed
def decode0(raw,w,h):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(raw,w,h),'raw','BGRA')
if __name__=='__main__':
 assert out==work/'r3'
 out.mkdir(exist_ok=True);r2=work/'r2';allow=read(r2/'allow.json')
 for k,h in allow['design'].items():
  p=out/idfile(k)
  if not p.exists():shutil.copyfile(r2/p.name,p)
  assert digest(p)==h
 allow['colorCorrection']=digest(Path(__file__))
 bind(out/'allow.json',allow)
 log('r2 放大发现结构层边缘色偏。r3 保留画稿、几何和透明边距，BC3 高误差块仅在加权误差降低时替换颜色半块。后续 --r3 build audit plates。')
