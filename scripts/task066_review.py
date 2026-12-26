from task066_base import *
rawdir=clean/'full'
fp=read('artifacts/task065/audit.json')['fingerprints']
neutral='#52647b';mint='#21dfa4'
swatch=dict(N=(166,108,73),W=(236,242,255),K=(52,40,59),R=(183,56,71),B=(63,134,210),G=(249,202,128),S=(171,174,194))
skins=[((253,228,221),(241,178,158)),((141,81,61),(99,48,44)),((205,147,106),(145,83,69))]
def case(g,h,f,b=0,col='N',sk=0,job=None):
 return (g,h,f,b,col,sk,job or ('Shield' if g=='M' else 'Rogue'))
def face(g,i):return case(g,23 if g=='M' else 3,i)
def by(n,col='N',sk=0):
 g,t=n[:2];i=int(n[2:])
 return case(g,i if t=='H' else (23 if g=='M' else 3),i if t=='F' else 7,i if t=='B' else 0,col,sk)
def mixed(s):
 return [case('M' if j in 'SA' else 'F',int(h),int(f),int(b),c,int(k),dict(S='Shield',A='Archer',R='Rogue',M='Mage')[j]) for j,h,f,b,c,k in (v.split() for v in s.split(','))]
frames=dict(face=(370,310,810,750),hair=(144,48,1024,928),beard=(370,392,870,892),body=(0,0,1300,1300),head=(220,120,980,880))
def plan():
 d={}
 def add(n,title,cases,frame,cols=4,w=340,bg=neutral):d[n]=(title,cases,frames[frame],cols,w,bg)
 for g,n in zip('MF',['01','02']):
  add(n,'五官  /  '+g,[face(g,i) for i in range(1,15)],'face',5,310)
  for code,col,sk,name in [('03' if g=='M' else '04','N',0,'发型'),('06','W',0,'冷白'),('07','W',1,'接合')]:
   ns=slots[g+'H']
   for i in range(2):
    sub=ns[:15] if not i else ns[15:]
    add(code+g+str(i+1),name+'  /  '+g,[by(x,col,sk) for x in sub],'hair',5,344,mint if sk else neutral)
 add('02B','五官  /  F · FH05',[case('F',5,i) for i in range(1,15)],'face',5,310)
 for num,col,sk,bg in [('05','N',0,neutral),('07B','W',1,mint)]:
  add(num,'胡须  /  MH23 · MF07',[by(mb(i),col,sk) for i in range(15)],'beard',5,310,bg)
 add('08','材质与线条',[by(n,'S') for n in 'MH23 MH12 MH07 MH04 MH19 FH03 FH15 FH07 FH29 FH30 MB01 MB04 MB08 MB09 MB13'.split()],'head',5,328)
 add('09A','肤色与五官',[case(g,23 if g=='M' else 3,f,0,'K',1) for g in 'MF' for f in [1,7,8,13,14]],'face',5,310)
 add('09B','组合  /  M',mixed('S 39 7 9 W 1,A 6 7 7 K 0,S 4 13 3 S 2,A 19 14 4 R 1,S 31 7 8 G 1,A 33 11 12 B 0,S 47 9 10 K 2,A 3 7 13 W 0,S 8 14 11 N 0,A 45 1 14 S 1,S 37 8 6 K 0,A 46 13 5 G 2'),'hair')
 add('09C','组合  /  F',mixed('R 21 7 0 K 0,M 13 14 0 W 1,R 32 13 0 B 2,M 30 7 0 K 0,R 8 9 0 W 1,M 41 11 0 R 0,R 42 13 0 G 0,M 43 8 0 S 1,R 5 14 0 W 2,M 6 1 0 B 0,R 27 4 0 K 1,M 17 7 0 G 2'),'hair')
 add('10A','人物  /  I',mixed('S 23 7 11 G 0,R 21 4 0 N 2,A 19 13 12 W 1,M 36 7 0 S 0,S 6 9 8 K 2,R 13 14 0 R 0,A 39 11 0 N 0,M 32 1 0 B 1,S 4 1 14 S 1,R 44 5 0 W 0'),'body',5,380)
 add('10B','人物  /  II',mixed('A 2 7 9 N 2,M 30 13 0 K 0,S 46 14 2 B 0,R 7 8 0 G 1,A 18 4 5 K 0,M 27 12 0 W 2,S 33 10 0 R 1,R 41 3 0 S 0,A 29 12 10 G 0,M 3 9 0 N 1'),'body',5,380)
 add('12','同姿态  /  065',mixed('R 36 7 0 W 0,M 36 7 0 W 0,R 36 7 0 K 1,M 36 7 0 K 1,R 13 7 0 W 0,M 13 7 0 W 0,S 4 7 0 W 0,A 4 7 0 K 1'),'hair',4,400)
 return dict(sorted(d.items()))
def layers(c):
 g,h,f,b,col,sk,j=c;n=g+'H%02d'%h;z=keys(n)
 assert (g=='M')==(j in ('Shield','Archer')) and (not b or g=='M')
 assert inventory[n]['static']==ids(g,'H',h)
 seq=parts(g,h,f,b);seq[0]=(z['R'],'hair');seq[-1]=(z['H'],None)
 if j in ('Archer','Mage'):
  k=rows['S1:44426' if j=='Archer' else 'S1:44428'][g]
  seq=seq[:1]+[(k[2],'base'),(k[3],'shade'),(k[0],None)]+seq[2 if g=='M' else 4:]
 seq.insert(-8,(z['M'],'hair'))
 seq=[(k,t) for k,t in seq if k];refs={}
 for t,i in [('H',h),('F',f),('B',b)]:
  if not i:continue
  name=g+t+'%02d'%i;assert name in slots[g+t]
  ks=list(filter(None,ids(g,t,i)));row=ref(t,i);data=o(row).get_raw_data()
  for k in ks:
   assert struct.pack('<iq',6 if k.startswith('S1') else 0,int(k[3:])) in data,(name,k)
   assert sum(x==k for x,y in seq)==1,(name,k)
  refs[name]=dict(row=row,sprites=ks)
 color=dict(base=skins[sk][0],shade=skins[sk][1],eye=(70,185,195),hair=swatch[col])
 colors.update({k:v+(255,) for k,v in color.items()})
 return dict(slots=refs,layers=seq,tints=color,equipment=j,parameters=c)
@lru_cache(96)
def piece(k):
 im=cached(k);assert pixels[k]==fp[k][0],k
 bb=im.getbbox();assert bb,k
 return bb,im.crop(bb)
def portrait66(c):
 rec=layers(c);im=Image.new('RGBA',(1300,1300))
 for k,t in rec['layers']:
  bb,tile=piece(k);im.alpha_composite(tint(tile,t),bb[:2])
 return im,rec
def label(c):
 g,h,f,b,col,sk,j=c
 return '%sH%02d %sF%02d'%(g,h,g,f)+(' MB%02d'%b if g=='M' else '')
def savepage(n,title,cells,cols,w,bg):
 plate=Image.new('RGB',(48+cols*(w+10),88+math.ceil(len(cells)/cols)*(w+36)),'#142037');d=ImageDraw.Draw(plate)
 def txt(x,y,s,size,color):d.text((x,y),s,color,ImageFont.truetype('msyh.ttc',size))
 txt(24,14,'066    /    '+n+'      '+title,26,'#ffdfac')
 txt(plate.width-246,21,'TASK 065    ·    OFFLINE',16,'#9fbed0')
 for a0,(tag,im,rec) in enumerate(cells):
  x=24+a0%cols*(w+10);y=64+a0//cols*(w+36)
  txt(x,y,tag,15,'#d2e5ef');y+=25
  tile=Image.new('RGB',im.size,bg);tile.paste(im,mask=alpha(im))
  plate.paste(tile.resize((w,w),Image.Resampling.LANCZOS),(x,y))
  rec.update(page=n+'.png',location=[x,y,w,w],background=bg)
 p=clean/(n+'.png');plate.save(p)
 put(report/(n+'.json'),dict(identity=identity,pageHash=digest(p),cases=[z for _,_,z in cells]))
 print(n,len(cells),now())
 progress()
def progress():
 pages=[*plan(),'11A','11B'];done=[];covered=set()
 for n in pages:
  path=report/(n+'.json')
  if not path.exists():continue
  r=read(path);assert r['identity']==identity and r['pageHash']==digest(clean/(n+'.png'))
  done.append(n)
  for v in r['cases']:covered.update(v['slots'])
 put(report/'resume.json',dict(identity=identity,completed=done,covered=sorted(covered),remaining=[n for n in pages if n not in done],paths='artifacts/task066/clean and full/',next='From root .venv/Scripts/python.exe -B scripts/task066_review.py then task066_battle.py and task066_finish.py. Validate existing hashes before reuse.',findings='see findings.json when complete; human pending'))
def existing(n):
 path=report/(n+'.json')
 if not path.exists():return False
 r=read(path);assert r['identity']==identity and digest(clean/(n+'.png'))==r['pageHash']
 for v in r['cases']:assert digest(clean/v['full'])==v['sha256']
 return True
if __name__=='__main__':
 load();rawdir.mkdir(exist_ok=True);progress()
 for n,(title,cases,crop,cols,w,bg) in plan().items():
  if existing(n):continue
  cells=[]
  for j,c in enumerate(cases,1):
   code=f'{n}-{j:02d}';im,v=portrait66(c)
   p=rawdir/(code+'.png');im.save(p,compress_level=2)
   v.update(id=code,crop=crop,full='full/'+p.name,sha256=digest(p))
   cells.append((code+'   '+label(c),im.crop(crop),v))
  savepage(n,title,cells,cols,w,bg)
