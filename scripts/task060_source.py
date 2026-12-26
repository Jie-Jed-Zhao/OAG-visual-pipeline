from task059_art import *
import os
src59=dest
F=read('reports/task059/summary.json')['candidate']
out=root/'artifacts/task060';rep=root/'reports/task060';review=out/'review';cache=out/'layers'
A=['FH13','MH19','FH30','FH32','FH36']
B=['FH13','MH06','MH39','FH08','FH41']
C0=['FH13','FH17','MH14','MH19','FH36']
focus=list(dict.fromkeys(A+B+C0+['MH37','MH46']))
dark=(54,43,66);silver=(235,235,255);white=(255,255,255);red=(183,53,75);brown=(169,95,57)
box=(210,110,930,830)
def put(path,data):
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8');tmp.replace(path)
def record(label,paths,next0):
 data=dict(time=now(),source=F,completed=label,files={str(p.relative_to(root)):digest(p) for p in paths},next=next0,validation='offline previews only; verify task060_source.py check first')
 with (rep/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(data),file=f)
def verify60():
 assert len(F)==5 and F['sharedassets2.assets.resS']=='9b75dd916ec184bf70f683053585993a20386db14bea5f14d8abc3c5139db51d'
 verify(src59,F)
 s=read('reports/task059/summary.json')['SHA256']
 for p in ['artifacts/task059/audit.json','artifacts/task059/build.json','reports/task059/map.json','scripts/task059_art.py']:assert digest(root/p)==s[p]
 assert F==read(src59.parent/'audit.json')['candidate']=={n:v['candidate'] for n,v in read(src59.parent/'build.json')['files'].items()}
def plate(num,title,caption,cells,cols,w,h):
 pic=Image.new('RGB',(44+cols*(w+8),92+math.ceil(len(cells)/cols)*(h+32)),'#122036')
 d=ImageDraw.Draw(pic)
 def txt(x,y,t,size,col):d.text((x,y),t,col,ImageFont.truetype('msyh.ttc',size))
 txt(22,9,'060   /   '+num+'     '+title,24,'#fff2d9');txt(23,47,caption,16,'#bfd2ea')
 txt(pic.width-228,15,'059  ·  离线装配与实验预览',15,'#93dad2')
 for j,(label,im) in enumerate(cells):
  x=22+j%cols*(w+8);y=78+j//cols*(h+32)
  txt(x,y,label,15,'#ffd28e' if '★' in label else '#d6e4f5')
  bg=Image.new('RGB',im.size,'#485e78');bg.paste(im,mask=alpha(im))
  pic.paste(bg.resize((w,h),Image.Resampling.LANCZOS),(x,y+23))
 pic.save(review/(num+'.png'))
def keys(n):
 ks=inventory[n]['static'];nf,nb=rows[ref('H',int(n[2:]))]['frontBack'][0 if n[0]=='M' else 2:][:2]
 return dict(S=ks[0],F=ks[1],H=ks[2] if nf==3 else None,M=ks[nf],R=ks[-1] if nb else None)
def prep(n):
 seq=parts(n[0],int(n[2:]),7);d=keys(n)
 seq[0]=(d['R'],'hair');seq[-1]=(d['H'],None);seq.insert(-8,(d['M'],'hair'))
 return [(next((s for s,v in d.items() if v==k),k),t,cached(k).crop(box)) for k,t in seq if k]
def render(seq,rgb0=dark,skin=0):
 colors.update(base=[(253,228,221,255),(141,81,61,255)][skin],shade=[(241,178,158,255),(99,48,44,255)][skin],eye=(70,185,195,255),hair=rgb0+(255,))
 im=Image.new('RGBA',(720,720))
 for s,t,tile in seq:im.alpha_composite(tint(tile,t))
 return im
def collect():
 init(src59);db={};samples={};seen=collections.defaultdict(list)
 for n in inventory:
  for k in keys(n).values():
   if k:seen[k].append(n)
 for n in focus+sorted(set(inventory)-set(focus)):
  seq=prep(n);d=keys(n)
  samples[n]=[render(seq,rgb0,skin).resize((204,204),Image.Resampling.LANCZOS) for skin,rgb0 in enumerate((dark,silver))]
  if n in focus:
   for s,t,im in seq:
    p=cache/((n+'_'+s if len(s)==1 else s.replace(':','_'))+'.png')
    if not p.exists():im.save(p)
   put(cache/(n+'.json'),[(s,t) for s,t,_ in seq])
   if n==focus[-1]:record('focus layers',list(cache.iterdir()),'task060_study.py; complete screening with task060_source.py')
  k=d['H'];info={}
  if k:
   tile=get(k)[0];a=alpha(tile);stat=ImageStat.Stat(tile.convert('RGB'),a)
   info=dict(sprite=k,consumers=seen[k],name=records[k]['name'],texture=records[k]['texture'],atlas=records[k]['atlas'],alphaMax=a.getextrema()[1],pixels=sum(a.histogram()[1:]),opaque=sum(a.histogram()[240:]),meanRGB=stat.mean,box=tile.getbbox())
  db[n]=dict(layers=d,independent=info,front=records[d['F']]['name'])
  if len(db)%10==0:print(len(db),flush=True)
 put(rep/'highlights.json',dict(source=F,inventory=db,order='R, body, head, S, line, M, face, F, H; H untinted in offline renderer'))
 for i in range(2):
  ns=sorted(inventory, key=lambda n:(n[0]=='F',n))[i*28:i*28+28]
  plate('04'+('ab'[i]),'接合筛查   /   '+str(i+1),'每款左深发浅肤，右银发深肤。均为 059 当前版，固定 F07。',[(n if j==0 else '·',im) for n in ns for j,im in enumerate(samples[n])],8,204,204)
 record('56 screens and highlight inventory',[rep/'highlights.json',*review.glob('04*.png')],'task060_study.py then task060_finish.py')
if __name__=='__main__':
 verify60()
 if 'check' in sys.argv:
  for line in (rep/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
  print('verified');sys.exit()
 for p in (out,rep,review,cache):p.mkdir(exist_ok=True)
 (out/'.gitignore').write_text('*\n')
 bind(rep/'source.json',dict(candidate=F,summary=digest(root/'reports/task059/summary.json'),human='engineering accepted only'))
 record('source verified',[rep/'source.json'],'task060_source.py')
 collect()
