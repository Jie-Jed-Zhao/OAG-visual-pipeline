from task039_base import *
def binary(im):return alpha(im).point(lambda a:255 if a>=128 else 0)
def extent(im,box):
 x,y=box[:2];a=binary(im).crop(box).getbbox()
 if a:return [a[0]+x,a[1]+y,a[2]+x,a[3]+y]
def metric(g,i,changes=None):
 ks=faceids(g,i);mid=630
 def get0(j):
  k=ks[j];return changes[k] if changes and k in changes else layer(k)
 y=555 if g=='M' else 580
 result={}
 for j,name in [(1,'opening'),(2,'iris'),(3,'browLidInk')]:
  result[name]=[extent(get0(j),box) for box in [(425,370,mid,y),(mid,370,760,y)]]
 a,b=result['iris'];result['dy']=(b[1]+b[3]-a[1]-a[3])/2
 result['lipInk']=extent(get0(3),(505,y,705,647))
 return result
def move(im,rect,dx,dy):
 if not (dx or dy):return
 tile=im.crop(rect);im.paste((0,0,0,0),rect)
 im.alpha_composite(tile,(rect[0]+dx,rect[1]+dy))
def adjust(g,i,level=1,mouth=0,nose=0,raw=False):
 # Translate all linked eye layers in lockstep. Separate mouth strokes before translation.
 gap=metric(g,i)['dy'];d=round(gap*[0,.35,.6][level])
 near=d//2;far=near-d
 result={};y=555 if g=='M' else 580
 for k in faceids(g,i):
  if not k:continue
  im=Image.open(parentdir/('paint-'+idfile(k))).convert('RGBA') if raw else layer(k).copy()
  if raw:assert im.width==1300
  move(im,(420,370,630,y),0,near);move(im,(630,370,760,y),0,far)
  if mouth:move(im,(500,y+4,720,655),mouth,0)
  result[k]=im
 if nose:
  for k in rows['S2:11439'][g][1:3]:
   im=layer(k).copy()
   move(im,(625,488,681,584) if g=='M' else (625,566,662,600),-nose,0)
   result[k]=im
 return result
def beard(i,x,y):
 k=beardid(i);tile=get(k)[0];return {k:ImageChops.offset(tile,x,y).resize((1300,1300),Image.Resampling.LANCZOS)}
def overlay(i,b,ch):
 ks=faceids('M',i);k=beardid(b)
 mouth=binary(ch.get(ks[3],layer(ks[3]))).crop((480,565,715,646))
 m=binary(ch.get(k,layer(k))).crop((480,565,715,646))
 return round(100*ImageChops.multiply(mouth,m).histogram()[255]/max(1,mouth.histogram()[255]),1)
if __name__=='__main__':
 metrics={}
 for name,group in [('eyes',faceset),('references',frozen)]:
  cells=[]
  for l in range(3):
   for g,i in group:
    ch=adjust(g,i,l)
    data=metric(g,i,ch);key=g+str(i)+'  A'+str(l);metrics[key]=data
    cells.append((key+'   dy '+str(data['dy']),view(g,i,changes=ch,box=(434,380,728,681))))
  sheet(name,'Eye register   /   A0 reload    A1 -35%    A2 -60%   /   layer studies',len(group),cells,278,290)
 for g,ff in [('M',[1,3,5,6]),('F',[1,2,6,10])]:
  cells=[]
  for dx,nose in [(0,0),(6,0),(0,4),(0,8)]:
   for i in ff:
    ch=adjust(g,i,(1 if g=='M' and i in (3,5) else 2) if (g,i) in faceset else 0,dx,nose)
    cells.append((g+str(i)+'    lip +'+str(dx)+'    nose -'+str(nose),view(g,i,changes=ch,box=(465,432,726,690))))
  sheet('axis'+g,'Lower face   /   mouth vs shared nose   /   layer studies',4,cells,260,258)
 style(1);cells=[]
 for x,y in [(0,0),(-12,-15),(-15,-19),(-18,-21)]:
  for i in (1,3,5,6):
   ch=beard(3,x,y)
   cells.append((f'F0{i}    {x}, {y}    {overlay(i,3,ch)}%',view('M',i,31,3,ch,(486,423,745,672))))
 sheet('locate','H31   B03   /   native sprite offsets and lip ink overlap   /   layer studies',4,cells,265,255)
 (out/'study.json').write_text(json.dumps(metrics,indent=2))
