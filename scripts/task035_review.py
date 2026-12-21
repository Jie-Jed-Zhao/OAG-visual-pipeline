"""CP012 + trial from cached reloaded assets, no concepts."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
o=Path('artifacts/task035')
batch=json.loads((o/'build.json').read_text())['batch']
def load(n):return Image.open(o/(n+'.png')).convert('RGBA')
def text(x,y,label,size=21,color='#eff2ff'):
 ImageDraw.Draw(sheet).text((x,y),label,font=ImageFont.load_default(size=size),fill=color)
def board(w,h,title,note):
 global sheet
 sheet=Image.new('RGB',(w,h),'#111c30')
 text(22,13,'035    /    '+title,29)
 text(22,55,note,18,'#b8cee8')
def tile(x,y,w,h,a,label='',bg='#344861'):
 if label:text(x,y,label,19,'#ffda98')
 bg=Image.new('RGB',(w,h),bg);s=min(w/a.width,h/a.height)
 a=a.resize((round(a.width*s),round(a.height*s)),Image.Resampling.LANCZOS)
 bg.paste(a,((w-a.width)//2,(h-a.height)//2),a)
 sheet.paste(bg,(x,y+30))
def save(n):sheet.save(o/(n+'.png'))
names={'MH':'Male hair','FH':'Female hair','MB':'Beards','MF':'Male faces','FF':'Female faces'}
for tag,nums in batch.items():
 n=len(nums);w=393 if n==4 else 465
 board((w+12)*n+32,196+w*2,names[tag],'Top   /   original game assets          Bottom   /   native slot on the new base          Same colors and framing')
 for j,i in enumerate(nums):
  for row,key in enumerate(['old','new']):
   a=load(key+tag+str(i))
   if tag[1]=='F':a=a.crop((137,192,507,562))
   if tag[1]=='B':a=a.crop((140,225,538,623))
   tile(22+j*(w+12),91+row*(w+42),w,w,a,tag[1]+str(i).zfill(2)+'    /    '+('Original' if not row else 'Task035'))
 save('compare-'+tag)
cases=['M   H01  F03  B02','M   H12  F05  B04','M   H24  F06  B09','M   H29  F02  B09','F   H04  F06','F   H15  F08','F   H26  F10','F   H32  F02']
def q(n):
 a=load(n);return a.crop(a.getbbox())
for group in range(2):
 board(1700,952,['Shield bearers','Rogues'][group],'Independent combinations   /   portrait and combat   /   serialized rest transforms   /   prefab daggers for Rogue')
 for j in range(4):
  i=j+group*4
  tile(20+j*418,90,407,567,load('full'+str(i)),cases[i])
  tile(20+j*418,681,407,220,q('unit'+str(i)))
 save(['partyM','partyF'][group])
board(1540,1310,'Roster    /    17 new slots','H   Hair     F   Face     B   Beard      /      CP012 reference marked      /      all portraits from reloaded files')
for g,tags in enumerate([['MH','MF','MB'],['FH','FF']]):
 cells=[('../task029/final/portrait' if not g else '../task034/1base','CP012')]+[('new'+tag+str(i),tag[1]+str(i).zfill(2)) for tag in tags for i in batch[tag]]
 if not g:carry=cells.pop()
 else:cells=[carry]+cells+[('../task034/6base','CP012   F06')]
 for j,(key,label) in enumerate(cells):
  a=load(key)
  if key.startswith('..'):a=a.crop((270,166,900,796))
  tile(20+j%5*302,91+g*601+j//5*300,291,263,a, ('M    ' if not g or j==0 else 'F    ')+label)
save('roster')
board(1540,810,'Field scale   /   approx. 140 px','Each pair shows CP012 then Task035. Same loadout, colors and pose. No animation or game UI.')
for i,c in enumerate(cases):
 x=20+i%4*378;y=90+i//4*350
 for j,n in enumerate(['preQ','unit']):
  tile(x+j*182,y,177,140,q(n+str(i)),c if not j else '')
  a=load(n+str(i));box=a.getbbox();cx=(box[0]+box[2])//2
  tile(x+j*182,y+145,177,158,a.crop((cx-285,box[1]-15,cx+285,box[1]+494)))
save('combat')
board(1692,1160,'Expression and action probes','Idle   /   attack   /   hit   /   casting. Each branch fitted separately, no timeline playback.')
for j,i in enumerate([0,1,2,5,6,7]):
 for k,n in enumerate(['unit','Attack','Hit','Casting1']):
  tile(18+j*278,92+k*262,266,225,q(n+str(i)),cases[i] if not k else '')
save('states')

if (o/'v1MB2.png').exists() and (o/'v1MB4.png').exists():
 board(1120,775,'Beard placement','First reload on the left, revised placement on the right. Compare chin coverage and lip line.')
 for i,(num,y) in enumerate([(2,378),(4,343)]):
  for j,prefix in enumerate(['v1','new']):
   tile(20+j*546,92+i*335,530,289,load(prefix+'MB'+str(num)).crop((187,y,474,y+157)),('First reload' if j==0 else 'Revised')+'    B0'+str(num))
 save('fit')
