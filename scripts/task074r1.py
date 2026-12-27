"""Local mantle study. Invoke each phase in a fresh process."""
import task074 as u
from task074 import *
parent=u.P
W=Path('artifacts/task074-r1');P=W/'package';R=Path('reports/task074-r1')
t.review=W/'review';t.reports=R
pin='0233c48e07509868ba56f613e55847e122de87d06e19b1f96710e4cbb9bc5d50'
B=j(u.R/'build.json')['files']
def baseline():
 assert identity(B)==pin==j('reports/task074/audit.json')['candidate']
 assert {p.name:digest(p) for p in parent.iterdir()}==B
def survey():
 baseline()
 t.review.mkdir(parents=True,exist_ok=True);R.mkdir(parents=True,exist_ok=True)
 load(parent);im=tile(saint);m=mesh(saint)
 bg=Image.composite(Image.new('RGB',im.size,'#408383'),Image.new('RGB',im.size,'#191c26'),m)
 bg.paste(im,mask=channel(im));d=ImageDraw.Draw(bg)
 for x in range(60,380,20):
  for y in range(260,501,20):
   d.text((x*2.5,y*2.5),str(x) if y==260 else str(y) if x==60 else '+','lime')
 bg.crop((145,640,965,1260)).save(W/'space.png')
 print(pin,t.records[saint])
if sys.argv[1]=='survey':survey()
def paint(mode):
 old=tile(saint);p=Brush(old);f,l,c=p.f,p.l,p.cord
 # Near shoulder. Bias-cut bell, deepest folds behind the brooch.
 x,y={'B':(106,439),'C':(80,406),'D':(87,415)}[mode]
 end={'B':455,'C':477,'D':474}[mode]
 hem=[(x,y),(x+24,y+17,142,end+1,179,end),(162,430,172,404,182,376)]
 top=[(178,356),(155,304),(129,316,x+28,326,x+21,356),(x+16,379,x+10,y-15,x,y)]
 f(plum,*hem,*top)
 f('#571637',(x+2,y),(114,445,147,end-3,175,end-2),(160,434,165,396,180,371),(148,320),(x+22,357))
 edge=[(x+1,y),(x+25,y+18,136,end-5,164,end-4),(148,429,169,390,181,370)]
 f(wine,*edge,*top)
 f(red,(x+6,y),(x+26,371,x+14,334,149,312),(166,365),(140,387,131,421,137,end-24))
 f('#e54450',(x+10,y-7),(x+26,381,x+21,337,146,320),(120,364,129,392,x+10,y-7))
 f('#ff8a77',(x+26,371),(x+30,345,134,326,143,323),(131,335,x+29,361,x+26,371))
 f('#8e1538',(125,433),(139,387,144,378,166,361),(142,401,139,414,145,450))
 f(claret,(151,end-10),(139,422,157,398,172,382),(151,422,158,431,151,end-10))
 f('#4b1630',*edge,(154,399,144,end-39,140,end-21),(119,end-39,x+17,y-4,x+5,y-13))
 c(4,*edge);c(1.3,(x+7,y-13),(x+26,y+4,135,end-23,150,end-21),(148,414,164,390,180,369))
 l(plum,2,*top[1:]);l(plum,1.4,*hem)
 if mode=='D':
  seam=[(107,370),(116,387,133,398,148,398),(153,388,166,373,176,365)]
  f('#64132c',(105,378),(115,396,139,408,146,408),(176,365),(143,343))
 else:
  seam=[(x+19,364),(x+29,373,144,374,173,359)]
 if mode=='C':
  seam=[(94,377),(110,396,130,402,146,403),(150,395,165,376,175,362)]
 if mode=='B':seam=[(124,362),(132,375,142,381,149,382),(175,360)]
 a,b=seam[0]
 cap=[(185,355),(163,295),(134,307,max(113,a+9),320,a,b)]
 f(silk,*seam,*cap)
 f('#ad91a4',(a,b),(a+10,318,138,307,158,300),(121,328,132,355,a,b))
 f('#dbc1c0',(a+13,b+6),(134,351,126,324,166,302),(143,329,145,351,a+13,b+6))
 f('#fffdf3',(a+15,b+5),(143,354,143,317,166,305),(149,334,150,362,a+15,b+5))
 f('#c69484',(141,b+7),(150,355,150,339,170,319),(160,346),(154,368),(145,b+7))
 l(plum,2,*cap[1:]);c(2.6,*seam)
 l('#c48048',1,(a+3,b-6),(a+13,b+5,135,seam[1][-1]-6,146,seam[1][-1]-6))
 if mode=='D':
  f('#ffedd0',(93,412),(107,425,127,436,148,441),(148,425,152,409,158,393),(142,407,110,389,102,382))
  f('#b69aaf',(103,384),(119,400),(104,419),(94,412))
  f('#d7b3b7',(121,402),(139,407),(130,433),(118,427))
  c(1.4,(102,382),(118,398,140,406,158,393))
  c(2,(93,412),(107,425,127,436,148,441),(148,425,152,409,158,393))
 if mode=='C':
  f('#d33a4f',(92,392),(106,406,121,412,134,410),(127,414,108,415,92,392))
  l('#fa966b',1.4,(100,406),(120,419,134,422,140,421))
  l('#ffc798',1,(101,365),(112,336,120,323,140,312))
 if mode=='D':
  l(plum,1.8,(102,382),(93,412))
  f('#fff9e9',(109,420),(125,410),(119,427))
 for i in range(11):
  v=i/10;p.bead(a+8+(163-a-8)*v,b+6+(373-b-6)*v+(23 if mode=='C' else 17)*math.sin(v*math.pi),1.45)
 # Narrow foreshortened return of the ivory cape at the far side.
 f('#c19ba3',(280,292),(304,298),(293,333),(289,319))
 f(silk,(281,292),(302,298),(296,313),(290,300))
 c(1.6,(282,292),(301,298),(291,329))
 if mode!='B':
  f(plum,(329,369),(335,356),(336,417),(331,end-11),(328,426))
  f(red,(331,371),(335,363),(336,414),(332,end-17))
  f('#e7c6bc',(332,371),(334,364),(336,399),(332,411))
  c(1.6,(330,411),(336,400),(336,417),(332,end-15))
 layer=p.t.resize(old.size,Image.Resampling.LANCZOS)
 # Keep existing sunburst clasp, stole, and hands in front.
 mask=Image.new('L',old.size)
 for pts in [[(163,294),(167,294),(203,336),(202,382),(181,380),(177,373),(164,376),(156,364),(155,351),(168,347),(174,335),(181,343),(197,343)],[(279,279),(292,314),(285,345),(329,345),(329,350),(350,350),(355,277),(303,277),(301,314),(291,306)]]:
  polygon(mask,[(round(a*2.5),round(b*2.5)) for a,b in pts])
 mask.paste(255,(752,670,970,879))
 mask.paste(255,(715,818,820,1040))
 layer.putalpha(ImageChops.subtract(channel(layer),mask))
 out=old.copy();out.alpha_composite(layer)
 print(mode,ImageChops.subtract(channel(out),mesh(saint)).getbbox())
 return out
def study():
 load(parent)
 for mode in 'ABCD':
  im=tile(saint) if mode=='A' else paint(mode)
  im.save(W/(mode+'.png'))
  flat(assemble({saint:im})).crop((50,620,950,1230)).save(W/(mode+'-detail.png'))
if sys.argv[1]=='study':study()
if sys.argv[1]=='bounds':
 load(parent);m=mesh(saint)
 for y in range(290,481,5):
  b=m.crop((0,int(y*2.5),1300,int(y*2.5)+1)).getbbox()
  print(y,b[0]/2.5,b[2]/2.5, next((i for i in range(165,70,-1) if not m.getpixel((int(i*2.5),int(y*2.5)))),0))
 for x in range(110,171,5):print(x,m.crop((int(x*2.5),680,int(x*2.5)+1,950)).getbbox()[1]/2.5+272)
def selected():return {saint:Image.open(W/'C.png').convert('RGBA')}
def record(step,paths,**kw):
 d=j(R/'resume.json') if (R/'resume.json').exists() else dict(task='074-R1',stages={},parent=pin)
 d['stages'][step]=dict(files=inputHashes(paths),**kw)
 put('resume',d)
def configure():
 u.W,u.P,u.R,u.parent,u.B,u.pin=W,P,R,parent,B,pin
 u.K=[saint];u.selected=selected;u.done=record;u.baseline=baseline
 u.samples=list(set(j('reports/task074/audit.json')['after'])-{saint})
def build():
 baseline();study()
 plan=j('reports/task074/plan.json')['targets'][saint]
 assert sha(tile(saint).tobytes())==j('reports/task074/audit.json')['after'][saint][0]
 plan['pixels']=sha(tile(saint).tobytes())
 m=mesh(saint)
 for name in 'BCD':
  im=Image.open(W/(name+'.png'))
  assert not ImageChops.subtract(channel(im),m).getbbox()
 put('plan',dict(parent=B,identity=pin,allow=[saint],targets={saint:plan},chosen='C',meshHash=sha(m.tobytes()),mips=list(range(5))))
 record('A',[W/'space.png',R/'plan.json']);record('B',[W/(n+'.png') for n in 'ABCD']);record('C',[W/'C.png'])
 u.stageD()
def verify():
 u.verify_result()
 audit=j(R/'audit.json');audit['rechecked']=['074 B','R:3656 mesh','074 protected sprites']
 assert audit['restored']==pin
 hands=[]
 for folder in (parent,P):
  load(folder);hands.append([])
  for sk in (0,1):
   im=assemble(sk=sk)
   hands[-1].append([sha(im.crop(box).tobytes()) for box in [(755,703,903,875),(746,874,816,960)]])
  assert sha(mesh(saint).tobytes())==j(R/'plan.json')['meshHash']
 assert hands[0]==hands[1]
 audit.update(handWristHashes=hands,actual=[saint])
 put('audit',audit);record('verify',[R/'audit.json'])
if sys.argv[1] in ('build','verify'):
 configure()
 if sys.argv[1]=='build':build()
 else:verify()
def reviews():
 buildinfo=j(R/'build.json')
 assert {p.name:digest(p) for p in P.iterdir()}==buildinfo['files']
 assert j(R/'audit.json')['handWristHashes']
 load(P);final=tile(saint);bishop=dress(1)
 hair=[(f'FH{h}   /   F{f:02}',assemble(sk=sk,h=h,f=f).crop((75,215,985,1215))) for h,f,sk in [(13,2,0),(36,7,1)]]
 plate('03-joins','C   /   短发与长辫     ·     候选回读','左浅肤，右深肤。另见 04 放大检查肩扣、领口、袖缘、背饰与腕部。',hair,2,455,500)
 plate('04-detail','C   /   双肩接合     ·     候选回读','近肩与背饰   /   领口和袖缘   /   远肩与祈祷手势',[(n,assemble().crop((x,645,x+350,1195))) for n,x in [('近肩',75),('肩扣与领口',395),('远肩',625)]],3,350,550)
 load(parent)
 choices=[tile(saint),Image.open(W/'B.png'),final,Image.open(W/'D.png')]
 labels=['主教','A   原版 074 B','B   适度放宽','C   大礼披肩 · 回读','D   双层披肩']
 allimgs=[bishop]+[assemble({saint:v}) for v in choices]
 cells=[]
 for w,h in [(337,491),(169,246)]:
  for name,img in zip(labels,allimgs):
   q=img.crop((182,80,1012,1290)).resize((w,h),Image.Resampling.LANCZOS)
   mat=Image.new('RGBA',(337,491));mat.alpha_composite(q,((337-w)//2,0))
   cells.append((name+f'    {w} × {h}',mat))
 plate('01-ui','位阶与披肩    /    界面近似与半尺寸','统一 FH13、F02 和裁框。A 为父包，C 为候选回读，B 和 D 为未压缩试稿。按原像素查看。',cells,5,337,491)
 path=t.review/'01-ui.png';im=Image.open(path);im.crop((0,0,im.width,921)).save(path)
 def body(i,main):
  im=Image.new('RGBA',(1300,1300))
  for slot,color in [(2,(253,228,221)),(3,(241,178,158))]:
   im.alpha_composite(ImageChops.multiply(tile(data[ids[i]]['F'][slot]),Image.new('RGBA',im.size,color+(255,))))
  im.alpha_composite(main);return im
 robes=[body(1,tile('R:2761'))]
 for idx,v in enumerate(choices):
  im=body(2,v);mask=Image.new('L',im.size)
  edge=[[(148,302),(130,317),(123,347),(119,444)],[(148,302),(127,325),(106,439),(136,452),(179,455)],[(148,302),(119,318),(105,340),(94,377),(80,406),(109,433),(142,466),(179,477)],[(148,302),(122,318),(107,370),(87,415),(135,456),(179,474)]][idx]
  for pts in [[(0,0),(151,0),*edge,(176,457),(182,474),(166,520),(0,520)],[(300,0),(300,276),(355,310),(340,361),(337,380),(338,454),(520,454),(520,0)]]:
   polygon(mask,[(round(x*2.5),round(y*2.5)) for x,y in pts])
  im.putalpha(ImageChops.subtract(channel(im),mask));robes.append(im)
 plate('02-mantles','披肩体量   /   完整接合与服装诊断','上排保留背饰，下排隐藏通用头脸并手工遮去大背饰。遮罩边缘仅作诊断，未写入候选。',[(n,im.crop((100,650,1000,1300))) for group in [allimgs,robes] for n,im in zip(labels,group)],5,369,266)
 record('review',sorted(t.review.glob('*.png'))+[Path(__file__).relative_to(Path.cwd())],next='Human')
if sys.argv[1]=='views':reviews()
