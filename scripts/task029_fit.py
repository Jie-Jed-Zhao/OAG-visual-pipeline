from PIL import Image,ImageChops,ImageOps,ImageDraw,ImageFilter
from pathlib import Path
import json,math
p=Path('artifacts/task029');base=p.parent/'task028'
pl,colors=json.loads((p/'layers.json').read_text())
keys=[k for k,c in pl if k!='R:3709']
def cache(k):return Image.open(p/(k.replace(':','_')+'.png')).convert('RGBA')
def norm(im):return im.resize((1300,1300),Image.Resampling.LANCZOS)
def flat(im):
 a=Image.new('RGB',im.size,'#32425c');a.paste(im,mask=im.getchannel('A'));return a
def around(im,s,angle,x,y,cx=575,cy=640):
 f=im.width/1300;cx*=f;cy*=f;x*=f;y*=f
 a=math.cos(math.radians(angle))/s;b=math.sin(math.radians(angle))/s
 return im.transform(im.size,Image.Transform.AFFINE,(a,-b,cx-a*(cx+x)+b*(cy+y),b,a,cy-b*(cx+x)-a*(cy+y)),Image.Resampling.BICUBIC)
def cp(k):
 im=cache(k)
 # Match the new ear and hairline in full portrait coordinates.
 srcx=[0,440,490,550,665,710,745,1300];dstx=[0,446,510,575,681,726,766,1300]
 srcy=[0,240,375,420,470,525,625,1300];dsty=[0,245,358,390,458,535,625,1300]
 mesh=[]
 for i in range(len(srcx)-1):
  for j in range(len(srcy)-1):
   l,r=srcx[i:i+2];u,d=srcy[j:j+2]
   mesh.append(((dstx[i],dsty[j],dstx[i+1],dsty[j+1]),(l,u,l,d,r,d,r,u)))
 im=im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
 if k in ['S2:2184','S2:1929']:
  v=im.convert('L');t=ImageOps.colorize(v,'#161428','#fffdf9',mid='#8c90af',blackpoint=24,midpoint=144,whitepoint=247)
  t.putalpha(im.getchannel('A'));im=t
 return im
def compose(layers):
 a=Image.new('RGBA',(1300,1300))
 for k,c in pl:
  im=layers.get(k) if k in layers else cache(k)
  if c:im=ImageChops.multiply(im,Image.new('RGBA',im.size,tuple(colors[c])))
  a.alpha_composite(norm(im))
 return a
def fit(tag,s,rot,x,y):
 parts={}
 for i,k in enumerate(keys):
  im=cp(k) if i in [0,3,10,11] else Image.open(base/f'clean{i}.png')
  parts[k]=around(im,s,rot,x,y)
 # Narrow the scalp under old fringe cutouts. Stop before brows.
 for k in ['S1:1796','S1:2423']:
  im=parts[k];grid=[]
  xs=[0,440,470,485,510,540,570,600,630,660,690,720,1300]
  dy=[0,0,29,53,47,38,35,34,32,26,0,0,0]
  for j,(a,b) in enumerate(zip(xs,xs[1:])):
   grid.append(((a,300,b,460),(a,300-dy[j]*1.5,a,460,b,460,b,300-dy[j+1]*1.5)))
  im.paste(im.transform(im.size,Image.Transform.MESH,grid,Image.Resampling.BICUBIC).crop((0,300,1300,460)),(0,300))
  ys=[350,380,395,410,425,440,450,460,470,489]
  dx=[0,0,28,32,29,24,19,13,7,0]
  grid=[((420,a,535,b),(420-dx[j]*1.6,a,420-dx[j+1]*1.6,b,535,b,535,a)) for j,(a,b) in enumerate(zip(ys,ys[1:]))]
  im.paste(im.transform(im.size,Image.Transform.MESH,grid,Image.Resampling.BICUBIC).crop((420,350,535,489)),(420,350))
 # Fit alternate expression to the new eye and lip anchors.
 for k in ['S2:2001','S2:1204','S2:2152','S2:1442']:
  im=cache(k);mapped=Image.new('RGBA',im.size)
  for b,w,h,u,v in [((482,450,651,570),145,105,535,432),((651,450,736,570),75,101,677,442),((490,570,745,657),255,87,486,556)]:
   mapped.alpha_composite(im.crop(b).resize((w,h),Image.Resampling.LANCZOS),(u,v))
  parts[k]=around(mapped,s,rot,x,y)
 im=compose(parts);im.save(p/(tag+'.png'));flat(im.crop((320,200,820,735))).save(p/(tag+'-head.png'))
 if tag=='B':
  for k,im in parts.items():im.save(p/('fit-'+k.replace(':','_')+'.png'))
  alt=parts.copy()
  for i,key in zip([0,3,10,11],['S2:2029','S2:1364','S2:1306','S2:1486']):alt[keys[i]]=cache(key)
  flat(compose(alt).crop((320,200,820,735))).save(p/'long.png')
  for i,k in zip([6,7,8,9],['S2:2001','S2:1204','S2:2152','S2:1442']):parts[pl[i][0]]=parts[k]
  flat(compose(parts).crop((320,200,820,735))).save(p/'face.png')
fit('B',.905,4,-13,-5)
if __name__=='__main__':
 fit('A',.945,2,-8,-5)
 fit('C',.865,5,-10,-8)
