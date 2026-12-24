from task054_probe import *
from PIL import ImageChops
def save54(im,p):
 if p.exists():assert Image.open(p).tobytes()==im.tobytes()
 else:im.save(p)
def op(name):return Image.open(out/(name+'.png')).convert('RGBA')
def title(n,tag):return n+'-'+tag
def extent54(im,box):
 x,y,r,b=box;mask=alpha(im.crop(box)).point(lambda v:255 if v>=128 else 0)
 if not mask.getbbox():return None
 u,v,w,h=mask.getbbox()
 pts=[(a+x,c+y) for a in range(u,w) for c in range(v,h) if mask.getpixel((a,c))]
 return dict(box=[x+u,y+v,x+w,y+h],center=[round(sum(a)/len(a),2) for a in zip(*pts)],area=len(pts))
boxes=[(485,447,624,569),(624,447,745,569)]
def marks(w,r):
 return [[extent54(im,b) for b in boxes] for im in (w,r)]
def config(g):return ('Shield',23) if g=='M' else ('Rogue',7)
def core(g,i):return still(*config(g),i,0)
if __name__=='__main__':
 look();cells=[];metrics={}
 for tag,path0 in [('original',game),('A',pkg)]:
  load(path0)
  for g in 'MF':
   for i in [13,14,11,12]:
    n=g+'F'+str(i);name=title(n,tag)
    if i<13 and tag!='A':continue
    im=core(g,i);save54(im,out/(name+'.png'))
    w,r=ids(g,'F',i)[1:3];metrics[name]=marks(cached(w),cached(r))
    cells.append((name,im.crop((438,397,766,687))))
  note(tag+' 13/14 双性装配完成。下一步运行 task054_base.py 生成定位证据。')
 for i in [13,14]:
  for tag,(job,h,b) in dict(stubble=('Shield',23,1),hair=('Shield',5,1),gear=('Archer',23,1)).items():
   save54(still(job,h,i,b),out/f'MF{i}-{tag}.png')
 for g,k in [('M','S1:2423'),('F','S1:2303')]:
  im=cached(k);cells.append((k,im.crop((438,397,766,687))))
  metrics[g]=extent54(im,(591,476,672,601))
  save54(im.crop((438,397,766,687)),out/f'{g}head.png')
 put(rep/'landmarks.json',metrics)
 plate(out/'land.png',cells,288,255,4)
 note('原版、052 r2 A 四项及 H23/B01、H05、Archer，landmarks.json 完成。下一步目检 land.png，写实验脚本。')
