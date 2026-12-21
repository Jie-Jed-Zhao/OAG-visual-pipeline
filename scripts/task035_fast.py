from task035_base import *
from functools import lru_cache
@lru_cache(None)
def layer(k):
 im=get(k)[0]
 return im if im.width==1300 else im.resize((1300,1300),Image.Resampling.LANCZOS)
@lru_cache(14)
def colored(file,k,c):
 im=get(k)[0];im=ImageChops.multiply(im,Image.new('RGBA',im.size,c))
 return im.resize((1300,1300),Image.Resampling.LANCZOS)
def show(g,h,f,b=0,box=(306,194,854,742)):
 im=Image.new('RGBA',(box[2]-box[0],box[3]-box[1]))
 for k,c in parts(g,h,f,b):
  if not k:continue
  if c and colors[c]!=(255,255,255,255) and layer.__name__=='layer':
   im.alpha_composite(colored(str(streams[k[:2] if k.startswith('S') else 'R']),k,colors[c]).crop(box))
  else:im.alpha_composite(tint(layer(k).crop(box),c))
 return im
def sample(g,t,i):
 return (g,i if t=='H' else (23 if g=='M' else 3),i if t=='F' else 1,i if t=='B' else 0)
def proofsheet(label):
 for g in 'MF':
  grid=Image.new('RGB',(4*242,242*(3 if g=='M' else 2)),'#37485e')
  for j,(tag,i,ks) in enumerate(x for x in entries() if x[0].startswith(g)):
   a=flat(show(*sample(*tag,i))).resize((242,242))
   ImageDraw.Draw(a).text((3,3),tag+str(i),'#ffda80',ImageFont.load_default(size=15))
   grid.paste(a,(j%4*242,j//4*242))
  grid.save(out/(label+g+'.png'))
if __name__=='__main__':
 use(cp);palette();proofsheet('initial')
