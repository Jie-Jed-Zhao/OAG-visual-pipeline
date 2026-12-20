from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path('artifacts/task029')
def load(n):return Image.open(p/(n+'.png')).convert('RGBA')
def matte(src):
 im=Image.new('RGB',src.size,'#35465e');im.paste(src,mask=src.getchannel('A'));return im
def txt(s,x,y,t,n=21,c='#f3f6ff'):ImageDraw.Draw(s).text((x,y),t,font=ImageFont.load_default(size=n),fill=c)
def grid(name,title,sub,items,cols,w,h):
 s=Image.new('RGB',(20+cols*(w+18),100+((len(items)+cols-1)//cols)*(h+60)),'#101b2c')
 txt(s,20,11,title,28);txt(s,20,53,sub,17,'#b2c8dd')
 for i,(im,t) in enumerate(items):
  x=20+i%cols*(w+18);y=92+i//cols*(h+60)
  txt(s,x,y,t,18,'#ffd191')
  s.paste(matte(im.resize((w,h),Image.Resampling.LANCZOS)),(x,y+32))
 s.save(p/(name+'.png'))
src=[('original','Original'),('../task026/portrait-rgba','CP009'),('../task028/portrait','Task028'),('final/portrait','Task029')]
def crop(items,b):return [(load(n).crop(b),t) for n,t in items]
grid('hair','Hair23    /    silhouette and neckline','From the original swept spikes to the refitted CP009 locks. Same crop. Last panel uses the reloaded files.',crop(src,(320,200,820,760)),4,460,515)
grid('portrait','Branock    /    same armor and framing','Offline assembly. Task029 uses the five-file candidate reloaded from disk.',crop(src[1:],(140,150,1164,1300)),3,515,578)
grid('scale','Display size    /    offline estimate','204 x 310 px. View at 100%.',crop(src,(174,166,959,1359)),4,204,310)
grid('proportions','Three fit tests    /    before compression','Combined size, angle and position adjustments. B chosen for the binary build. Original Task028 face paint retained.',crop([('A','A   94.5%    +2 deg'),('B','B   90.5%    +4 deg'),('C','C   86.5%    +5 deg')],(140,150,1164,1300)),3,412,463)
grid('checks','Native layer swaps    /    offline reload','Face01 and Face02 fitted. Other hairstyles and long beard are legacy samples. Bottom row shows the scalp correction and tint test.',[(load(n),t) for n,t in [('final/reloaded','Face01   /   Hair23'),('final/otherface','Face02   /   Hair23'),('final/shaved','Beard off'),('final/otherhair','Face01   /   Hair01'),('final/pair','Face02   /   Hair01'),('final/goatee','Beard02'),('crown-first','Hair04   /   initial gap'),('final/unadapted','Hair04   /   corrected scalp'),('final/tint','Skin, shadow, hair and eyes')]],3,400,420)
grid('neck','Jaw and collar    /    enlarged','CP009, Task028, Task029. The collar remains stationary.',crop(src[1:],(416,507,756,751)),3,500,359)
