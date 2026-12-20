"""Review boards and accounting from cached images only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
import json,hashlib
out=Path(__file__).resolve().parents[1]/'artifacts/task027'
def im(n):return Image.open(out/(n+'.png')).convert('RGB')
def sha(n):return hashlib.sha256((out/(n+'.png')).read_bytes()).hexdigest()
fees={};digests={}
for n in ['test1','test2','test3','portrait1','portrait2','head1','head2','battle1','combat']:
 j=json.loads((out/(n+'.json')).read_text())
 assert j['reference']['sha256']==sha('A2') and j['image']['sha256']==sha(n)
 if 'layout' in j['reference']:
  r=j['reference']['layout'];assert sha(r['name'][:-4])==r['sha256']
 u=j['usage'];extra=u['candidates_token_count']-sum(t['token_count'] for t in u['candidates_tokens_details'])
 fees[n]=j['estimated_cost_usd']['amount']+extra*1.5e-6
 digests[n]=sha(n)
def delta(a,b):
 d=ImageChops.difference(im(a),im(b));return [round(i,2) for i in ImageStat.Stat(d).mean]
summary={'USD':fees,'NZD_at_2':sum(fees.values())*2,'sha256':digests,'repeat_RGB_MAE':{a:delta(a,b) for a,b in [('test1','test2'),('test3','test1'),('portrait1','portrait2'),('head1','head2')]}}
print(summary['NZD_at_2'],summary['repeat_RGB_MAE'])
(out/'experiment.json').write_text(json.dumps(summary,indent=2))
navy='#101b2c';white='#f4f6ff';gold='#ffd191';blue='#b2c9e2'
def text(sheet,x,y,s,n=23,c=white):ImageDraw.Draw(sheet).text((x,y),s,font=ImageFont.load_default(size=n),fill=c)
def card(w,h,title,sub):
 a=Image.new('RGB',(w,h),navy)
 text(a,26,19,title,32);text(a,26,68,sub,20,blue)
 return a
def block(sheet,x,y,pic,w,h):
 q=im(pic) if isinstance(pic,str) else pic
 scale=min(w/q.width,h/q.height)
 q=q.resize((round(q.width*scale),round(q.height*scale)),Image.Resampling.LANCZOS)
 sheet.paste(q,(x+(w-q.width)//2,y+(h-q.height)//2))
def grid(name,title,desc,rows,size):
 w=size+20;a=card(w*len(rows[0])+28,len(rows)*(size+69)+126,title,desc)
 for j,row in enumerate(rows):
  for i,(label,img) in enumerate(row):
   x=24+w*i;y=120+(size+69)*j
   text(a,x,y,label,21,gold if i==len(row)-1 else white)
   block(a,x,y+36,img,size,size)
 a.save(out/(name+'.png'))
grid('experiments','A2    /    Transfer tests','A2-only repeats and gaze variation, then repeated two-image inputs. Outputs shown uncropped.',[
 [('A2   /   target','A2'),('01   /   same prompt','test1'),('02   /   same prompt','test2'),('03   /   gaze request','test3')],
 [('CP009   /   layout','portrait-layout'),('04   /   full portrait','portrait1'),('05   /   repeat','portrait2'),('06   /   head crop','head1')],
 [('07   /   head repeat','head2'),('CP009   /   layout','battle-layout'),('08   /   full body','battle1'),('09   /   head crop','combat')]],440)
grid('transfer','Branock    /    From reference to native layers','Top: full portraits. Bottom: the face at each processing stage. A and B use the same native sprite meshes.',[
 [('CP009','portrait-layout'),('A2   /   target','A2'),('Gemini   /   04','portrait1'),('Task027   /   reload','final-portrait')],
 [('Gemini   /   06','head1'),('A   /   color only','A-face'),('B   /   opacity edits','draft-face'),('B   /   BC3 reload','final-face')]],470)
grid('checks','Appearance    /    Compatibility','Changes of hair, eye and skin colors are offline tests. No save edits.',[
 [('CP009','head-layout'),('Task027','final-face'),('Beard removed','shaved'),('Hair_01 + Face02','other')],
 [('Dark skin   /   first pass','dark-v1'),('Dark skin   /   revised','dark'),('Green   /   test','green'),('Green   /   idle','green-idle')]],400)
for m in ('portrait','battle'):
 w,h=im('final-'+m).size
 a=card(2*w+70,h+186,'Branock    /    '+m.upper(),'CP009 and Task027    /    same configuration, offline reconstruction')
 for i,n in enumerate([m+'-layout','final-'+m]):
  x=24+(w+22)*i;text(a,x,116,['CP009','Task027    +    A2'][i],26,[white,gold][i])
  a.paste(im(n),(x,157))
 a.save(out/(m+'-AB.png'))
a=card(1300,610,'Display scale    /    offline approximation','Portrait viewport 204 x 310 px    /    idle viewport 168 x 224 px    /    inspect at 100%')
for i,(n,m) in enumerate([('portrait-layout','battle-layout'),('final-portrait','final-battle')]):
 x=50+i*634;text(a,x,146,['CP009','Task027'][i],26,[white,gold][i])
 block(a,x,214,im(n).crop((152,0,876,1100)),204,310);block(a,x+285,260,m,168,224)
a.save(out/'scale.png')
grid('actions','Expressions and body layers    /    separate checks','Top: Face01 with a fixed head mount. Bottom: individual body resources with no weapons. No animation playback.',[
 [(x,'state-'+x) for x in ('Idle','Attack','Hit','Chanting')],[(x,'body-'+x) for x in ('Hit','Attack','Hostile_Casting','Casting1')]],350)
