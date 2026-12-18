"""Read-only offline tint and shared references check using frozen base streams."""
from pathlib import Path
src=Path(__file__).with_name('task024_assemble.py')
code=src.read_text('utf-8-sig').split("results={};panels={}")[0]
code=code.replace("out=root/'artifacts/task024'","out=root/'artifacts/task026'")
code=code.replace("d=dict(roster(files))[636]", "d=read('artifacts/task024/evidence.json')['appearance']")
code=code.replace("paths=[streams", "for key in ['R','S2']:streams[key]=out/'installation/original'/streams[key].name\npaths=[streams")
exec(compile(code,str(src),'exec'))
expected=json.loads((out/'verification.json').read_text())
for k in ('R','S2'):
 streams[k]=out/'package'/streams[k].name
 assert digest(streams[k])==expected['streams'][k]['candidate']
shared={}
for _,x in roster(files):
 if not x['recruited']:continue
 for k in ['Hair','Beard','Face','CharacterClass','weapon']:
  if x[k]==d[k]:shared[k]=shared.get(k,0)+1
sample=Image.new('RGB',(1440,987),'#101d30')
t=ImageDraw.Draw(sample)
def label(x,y,s):t.text((x,y),s,font=ImageFont.load_default(size=23),fill='#fff4d6')
label(20,15,'Beard01   /   tint check     +     offline simulation')
normal=colors.copy()
for i,(title,haircolor) in enumerate([('White   /   saved',normal['hair']),('Dark   /   test',(65,57,72,255)),('Copper   /   test',(210,96,55,255))]):
 colors['hair']=haircolor
 label(24+i*475,71,title)
 views=render(d['Hair'])
 for j,((im,_),box) in enumerate(zip(views,[(425,400,755,730),(895,231,1235,571)])):
  if i==0:assert not diff(im,Image.open(out/(['portrait','battle'][j]+'-rgba.png')))
  tile=im.crop(box).resize((428,428),Image.Resampling.LANCZOS)
  sample.paste(tile,(23+475*i,110+j*440),tile)
sample.save(out/'tints.png')
colors.update(normal)
checks={}
for k in ['eye','hair','base','shade']:
 colors[k]=(78,90,126,255)
 checks[k]=[diff(im,Image.open(out/(n+'-rgba.png'))) for (im,_),n in zip(render(d['Hair']),['portrait','battle'])]
 assert all(checks[k])
 colors.update(normal)
(out/'tints.json').write_text(json.dumps(dict(recruitedIncludingTarget=shared,boxes=checks),indent=2))
print(shared,checks)
