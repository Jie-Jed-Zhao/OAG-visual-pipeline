from PIL import Image,ImageDraw
from pathlib import Path
import json,hashlib
base=Path('artifacts/task066');rep=Path('reports/task066')
rows=[];log={}
for n in ['04F1-06','06F1-06','07F1-06','09C-10','07M1-06','07F1-08','07F1-11','07M2-09']:
 p=base/'clean/full'/(n+'.png');im=Image.open(p);roi=(393,397,531,535)
 a=im.crop(roi).getchannel('A')
 d=a.point(lambda v:255 if v<128 else 0);box=d.getbbox()
 groups=[]
 while box:
  y=box[1];x=next(i for i in range(138) if d.getpixel((i,y)))
  ImageDraw.floodfill(d,(x,y),128)
  region=d.point(lambda v:255 if v==128 else 0);bb=region.getbbox()
  size=region.histogram()[255]
  if size>=3:groups.append(dict(box=[q+roi[i%2] for i,q in enumerate(bb)],pixels=size,closed=0 not in bb and 138 not in bb,minAlpha=a.crop(bb).getextrema()[0]))
  d.paste(0,mask=region);box=d.getbbox()
 log[n]=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),regions=groups)
 print(n,groups[:5])
 tile=im.crop(roi);bg=Image.new('RGB',tile.size,'#21dfa4');bg.paste(tile,mask=tile.getchannel('A'));rows.append((n,bg))
out=Image.new('RGB',(1160,624),'#142037');d=ImageDraw.Draw(out)
for j,(n,im) in enumerate(rows):
 x=j%4*290+7;y=j//4*310+4;d.text((x,y),n,'white',font_size=18);out.paste(im.resize((276,276),Image.Resampling.NEAREST),(x,y+25))
out.save(base/'diagnostics/ear.png')
(rep/'ear.json').write_text(json.dumps(dict(roi=roi,threshold=128,cases=log),indent=1))
