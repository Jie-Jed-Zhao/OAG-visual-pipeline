from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
import json
root=Path(__file__).resolve().parents[1];out=root/'artifacts/task026'
def card(w,h,title,subtitle):
 im=Image.new('RGB',(w,h),'#101d30')
 text(im,24,18,title,32);text(im,24,67,subtitle,21,'#afc6dd')
 return im
def text(im,x,y,s,n=24,col='#f4f8fa'):ImageDraw.Draw(im).text((x,y),s,font=ImageFont.load_default(size=n),fill=col)
def tile(pic,box,w):
 q=pic.crop(box);res=Image.new('RGB',q.size,'#394863');res.paste(q,mask=q.getchannel('A'));return res.resize((w,round(q.height*w/q.width)),Image.Resampling.LANCZOS)
detail=card(1824,1590,'BEARD 01    /    Before and after','Matching Hair23, Face01, PALE and white hair    /    Offline pose')
for j,(mode,box,close) in enumerate([('portrait',(102,200,1202,1300),(431,395,741,705)),('battle',(596,159,1520,1391),(910,243,1220,553))]):
 pics=[Image.open(root/f'artifacts/task024/save_{mode}_A.png')]+[Image.open(root/f'artifacts/task0{i}/{mode}-rgba.png') for i in [25,26]]
 sheet=card((box[2]-box[0])*2+72,box[3]-box[1]+183,'SHIELDBEARER   /   '+mode.upper(),'111    +    Hair23    +    Beard01     /     Offline '+('idle pose' if j else 'portrait'))
 for i,(im,name) in enumerate(zip(pics,['Original','Task025','Task026    /    Reloaded'])):
  x=24+600*i;y=122+730*j
  text(detail,x,y,name,25,'#ffd491' if i==2 else '#eff4ff')
  detail.paste(tile(im,close,576),(x,y+44))
  if i!=1:
   w=box[2]-box[0];x=24+(w+24)*(i//2)
   text(sheet,x,115,name,26,'#ffd491' if i==2 else '#eff4ff')
   sheet.paste(tile(im,box,w),(x,157))
 print(mode,ImageChops.difference(*pics[1:]).getbbox(alpha_only=False))
 sheet.save(out/(mode+'-AB.png'))
detail.save(out/'beard.png')
