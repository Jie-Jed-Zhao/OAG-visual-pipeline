from task040_study import *
ink='S1:2423'
def bridge(refine=False):
 # 8x local, tapered curved ink. Preserve the tip, nostril, chin and nose shadow.
 im=Image.open(out.parent/'task029/fit-S1_2423.png').convert('RGBA')
 box=(636,488,681,548);a=Image.new('L',(45*8,60*8))
 d=ImageDraw.Draw(a)
 for j in range(501):
  t=j/500
  x=652-3*t+25*t*t;y=511+35*t
  if refine:x=652+15*t+7*t*t;y=513+33*t
  r=(.22+.71*min(1,t*6,(1-t)*10))*8
  x=(x-636)*8;y=(y-488)*8
  d.ellipse((x-r,y-r,x+r,y+r),255)
 tile=Image.new('RGBA',(45,60),(48,31,40,0));tile.putalpha(a.resize(tile.size,Image.Resampling.LANCZOS))
 im.paste(tile,box)
 return im
def wing(b):
 # Slight roll on near wing and reduce the lower contour near the smile.
 k=beardid(b);im=get(k)[0];assert im.width==1024
 # use the unclipped original painting at the current sprite position for B04
 if b==4:
  x,y=meta['shifts'][k];im=ImageChops.offset(Image.open(parentdir/('paint-'+idfile(k))).convert('RGBA'),x-2,y-3)
 print(b,im.getbbox(),get(k)[0].getbbox(),records[k]['translation'])
 result=im.copy()
 for x in range(425,545):
  col=im.crop((x,434,x+1,480))
  u=max(0,min(1,(506-x)/42))
  dy=(3.5 if b==4 else 2.8)*u*u*(3-2*u)
  col=col.transform(col.size,Image.Transform.AFFINE,(1,0,0,0,1,dy),Image.Resampling.BICUBIC)
  result.paste(col,(x,434))
 result.putalpha(ImageChops.multiply(alpha(result),mask(k)))
 return result
if __name__=='__main__':
 t=bridge()
 for b in [3,4]:
  w=wing(b);ch={beardid(b):w.resize((1300,1300),Image.Resampling.LANCZOS)}
  cells=[]
  for l,a in [('A',{}),('D',{ink:t}),('W',{ink:t,**ch})]:
   for i in M:
    cells.append((l+f'   F{i:02}   {overlay(i,b,a)}%',view('M',i,23,b,a,face)))
  sheet('shape'+str(b),f'B0{b}    A 039    D tapered bridge    W D + raised near wing   /   trials',5,cells,275,280)
 print(records[ink])
