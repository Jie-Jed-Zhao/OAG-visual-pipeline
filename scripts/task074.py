"""Task074, project Python -B. A-F are separate invocations."""
import task073 as t
from task073 import *
from PIL import ImageOps
import math
W=Path('artifacts/task074');R=Path('reports/task074');P=W/'package';Q=W/'qualification'
parent=t.package;t.review=W/'review';t.reports=R
B=j('reports/task073/build.json')['files']
pin='47e48c73eecf617fd81bfa4b737ed9ef07c99476a71e5d8fa7b5b3af2cd22556'
saint,base,shade=K=['R:3656','R:2718','R:2948']
samples=['R:3474','R:3576','R:3670']
def baseline():
 t.check()
 assert identity(B)==pin and j('reports/task073/audit.json')['candidate']==pin
 assert all(digest(parent/n)==h for n,h in B.items())
 for path,h in j('reports/task073/resume.json')['files'].items():
  if not path.endswith(('.assets','.resS')):assert digest(path)==h
def done(step,paths,**kw):
 d=j(R/'resume.json') if (R/'resume.json').exists() else dict(task='074',cp017=identity(F),parent=pin,stages={},externalRequests=0,USD=0)
 d['stages'][step]=dict(files=inputHashes(paths),**kw)
 d['remaining']='ABCDEF'.split(step)[1];d['next']=r'.venv\Scripts\python.exe -B scripts\task074.py '+d['remaining'][0] if d['remaining'] else 'Human review'
 put('resume',d);print(step,'OK',flush=True)
def mesh(k):
 x=o(k);s=x.read();mh=MeshHandler(s.m_RD,x.version);mh.process()
 vs=[(vx*s.m_PixelsToUnits+s.m_Rect.width*s.m_Pivot.x,vy*s.m_PixelsToUnits+s.m_Rect.height*s.m_Pivot.y) for vx,vy,_ in mh.m_Vertices]
 mask=Image.new('L',(round(s.m_Rect.width),round(s.m_Rect.height)));d=ImageDraw.Draw(mask)
 for g in mh.get_triangles():
  for tri in g:d.polygon([vs[i] for i in tri],255)
 return ImageOps.flip(mask)
def garment(i,art=None,helmet=False,hair=True):
 k=samples[i]
 if i==1:
  seq0=t.seq(2);seq0[1:4]=[('R:3105','base'),('R:3385','shade'),(k,None)]
 else:
  H=rows['S2:7510']['M'];face=rows['S2:7468']['M']
  seq0=[(H[-1],'hair'),(k,None),('S1:1796','base'),('S1:1862','shade'),(H[0],'shade'),('S1:2423',None),*zip(face,[None,None,'eye',None,None]),('S2:1422','hair'),(H[1],'hair'),(H[2],None)]
  if not hair:seq0=[v for v in seq0 if v[0] not in H]
  if helmet:seq0.append(('R:2789',None))
 im=Image.new('RGBA',(1300,1300));colors=dict(hair=(113,78,67),base=(253,228,221),shade=(241,178,158),eye=(70,185,195))
 for u,c in seq0:
  if not u:continue
  a=(art if u==k and art is not None else tile(u)).resize(im.size,Image.Resampling.LANCZOS)
  if c:a=ImageChops.multiply(a,Image.new('RGBA',im.size,colors[c]+(255,)))
  im.alpha_composite(a)
 return im
def stageA():
 baseline();load(parent)
 info={};r=data['S1:44492']
 assert r['F']==[saint,None,base,shade] and r['roots'][1]=='S1:9157'
 assert [pointer('S1:44492',r['offset']+12*i) for i in range(13)]==r['roots']+[None]+r['M']+r['F']+r['icons']
 layers=[]
 for k in K:
  im=tile(k);m=cons['sprites'][k];tid=m['texture'];tx=o(tid).read()
  direct={u:v for u,v in cons['alignedCandidates'].items() if any(s==k for p,s in v[2])}
  assert set(direct)=={'S1:44492'} and tx.m_TextureFormat==12 and tx.m_StreamData.path==res
  assert sha(im.tobytes())==j('reports/task073/audit.json')['afterRGBA_alpha'][k][0]
  neighbors=[s for s,v in cons['sprites'].items() if v['texture']==tid and s!=k]+cons['neighbors'].get(tid,[])
  info[k]=dict(consumer=direct,meta=t.records[k],vertices=m['verticesCP'],pixels=sha(im.tobytes()),texture=tid,neighbors=neighbors,mesh=mesh(k).getbbox())
  print(k,t.records[k],len(neighbors))
  layer=Image.new('RGB',im.size,'#1c2638');layer.paste('#556477',(0,0,*im.size),mesh(k));layer.paste(im,mask=channel(im))
  layers.append(layer.crop((560,580,970,1130)))
 put('plan',dict(commit=j('reports/task073/plan.json')['commit'],baseline=F,original=A,parent=B,targets=info,root=r['roots'][1],allow=K,rule='mips 0-4 changed BC3 blocks within target meshes only. No adjacent mesh intersections.',inputs=inputHashes(['scripts/task073.py','scripts/task073_art.py','scripts/task024_assemble.py','scripts/task026.py','reports/task072/consumers.json','reports/task073/resume.json'])))
 im=Image.new('RGB',(1640,550))
 for i,img in enumerate(layers+[flat(dress(2)).crop((560,580,970,1130))]):im.paste(img,(410*i,0))
 im.save(W/'layers.png')
 im=Image.new('RGB',(1560,520))
 for i,k in enumerate(samples):
  print(k,tile(k).size,tile(k).getbbox())
  im.paste(flat(garment(i,helmet=i==2)).resize((520,520)),(520*i,0))
 im.save(Q/'source.jpg',quality=96)
 done('A',[R/'plan.json',W/'layers.png',Q/'source.jpg'],validation='CP017, 073, original, backups, class and layers')
if __name__=='__main__':
 for d0 in (W,Q,t.review,R):d0.mkdir(exist_ok=True)
 if sys.argv[1]=='A':
  (W/'.gitignore').write_text('*\n');stageA()
 else:
  assert digest(Path('scripts/task073.py'))==j(R/'plan.json')['inputs']['scripts/task073.py']
  load(parent)

from task073_art import Brush
from task028_design import fill,line,ellipse,S
def polygon(canvas,pts,c=255):ImageDraw.Draw(canvas).polygon(pts,c)
def correction(scale):
 # Retain articulated fingers, compress palms independently of sleeve, relax to original at forearm.
 rect=(705,642,914,992);x0,y0,x1,y1=rect
 a,b,c=[tile(k).copy() for k in K]
 size=a.size;region=Image.new('L',size)
 polygon(region,[(727,642),(914,642),(914,972),(784,972),(706,972),(706,842),(717,796),(722,746)])
 old=ImageChops.multiply(region,channel(b))
 # Include just the dark finger ink and padded contour, no gold from the back crescent.
 rim=old.filter(ImageFilter.MaxFilter(7))
 hand=a.copy();mask=ImageChops.multiply(rim,channel(a))
 ink=hand.convert('L').point(lambda q:255 if q<90 else 0)
 hand.putalpha(ImageChops.multiply(mask,ink))
 def warp(im):
  pieces=[]
  for y in range(642,973):
   def coord(yy):
    mix=max(0,min(1,(yy-846)/123));mix=mix*mix*(3-2*mix)
    sx=scale+(1-scale)*mix
    sy=scale+(1-scale)*max(0,min(1,(yy-879)/88))
    return (795+(705-795)/sx,884+(yy-884)/sy,795+(914-795)/sx)
   l,u,r=coord(y);ll,v,rr=coord(y+1)
   pieces.append(((705,y,914,y+1),(l,u,ll,v,rr,v,r,u)))
  return im.transform(size,Image.Transform.MESH,pieces,Image.Resampling.BICUBIC)
 bh=warp(old);sh=warp(ImageChops.multiply(channel(c),old))
 bb=ImageChops.lighter(ImageChops.subtract(channel(b),region),bh)
 cc=ImageChops.lighter(ImageChops.subtract(channel(c),region),sh)
 # Keep the skin completely tintable. Finger creases outside the tight shade mesh
 # receive a translucent warm ink wash on the line layer.
 valid=mesh(shade).filter(ImageFilter.MinFilter(3))
 lost=ImageChops.subtract(sh,valid)
 cc=ImageChops.subtract(cc,lost)
 bk=Image.new('RGBA',size)
 # Restore the exposed bevel and the shoulder lining behind the smaller hand.
 d=ImageDraw.Draw(bk)
 d.polygon([(842,640),(901,640),(908,738),(904,803),(873,935),(860,972),(813,972),(794,830)],'#382237')
 d.polygon([(848,640),(899,640),(905,742),(897,803),(864,934),(826,954),(814,789)],'#9e492e')
 d.polygon([(845,640),(872,640),(863,742),(824,859),(812,779)],'#ffdc85')
 d.polygon([(705,720),(776,739),(749,889),(705,885)],'#4b1c35')
 d.polygon([(705,731),(754,747),(722,869),(705,856)],'#b62f47')
 d.polygon([(705,852),(730,824),(745,901),(824,884),(849,972),(705,972)],'#321932')
 # Keep the untouched side edges and fill all vacated skin under the new cuff.
 affected=ImageChops.multiply(region,old.filter(ImageFilter.MaxFilter(9)))
 a.paste(bk,mask=affected)
 # Continue the original crescent facet behind the newly exposed fingertips.
 dd=ImageDraw.Draw(a)
 dd.polygon([(839,674),(865,579),(887,604),(900,661),(903,744),(890,823),(871,893),(842,921),(828,847),(827,720)],'#9d4a2c')
 dd.polygon([(833,692),(853,610),(866,521),(881,609),(866,700),(835,779),(813,758)],'#ffda83')
 dd.line([(864,517),(859,580),(846,641),(831,693),(819,730)],'#362135',3)
 dd.line([(866,536),(862,583),(848,645),(836,691)],'#fff0be',3)
 dd.line([(886,583),(875,660),(859,719)],'#713736',2)
 dd.polygon([(705,731),(728,731),(758,741),(717,857),(706,870)],'#4d1530')
 dd.polygon([(705,735),(751,745),(716,834),(706,823)],'#af2844')
 dd.line([(700,731),(751,742)],'#361629',3)
 dd.line([(706,746),(737,752),(711,814)],'#edac5d',3)
 dd.line([(885,574),(875,660),(859,719)],'#713736',2)
 # Clean up tiny vacated fringes in open sky, retain the parent outside the hand.
 dd.polygon([(818,666),(838,666),(824,711),(816,704)],(0,0,0,0))
 dd.polygon([(721,711),(750,712),(746,738),(721,733)],(0,0,0,0))
 dd.polygon([(711,724),(754,734),(756,744),(708,731)],(0,0,0,0))
 dd.line([(698,727),(753,740)],'#341328',3)
 dd.line([(875,656),(852,745)],'#824034',2)
 a.paste((0,0,0,0),mask=bh)
 wash=Image.new('RGBA',size,(119,44,46));wash.putalpha(lost.point(lambda v:round(v*.335)))
 a.alpha_composite(wash);a.alpha_composite(warp(hand))
 result={saint:a}
 for k,img,alpha in [(base,b,bb),(shade,c,cc)]:
  white=Image.new('RGBA',size,'white');white.putalpha(alpha)
  img.paste(white,mask=region);result[k]=img
 for k,img in result.items():img.putalpha(ImageChops.multiply(channel(img),mesh(k)))
 return result
def assemble(art=None,sk=0,h=13,f=2):
 im=Image.new('RGBA',(1300,1300))
 colors=dict(hair=(119,69,57),base=[(253,228,221),(141,81,61)][sk],shade=[(241,178,158),(99,48,44)][sk],eye=(70,185,195))
 for k,c in seq(2,h,f):
  if not k:continue
  x=(art or {}).get(k) or tile(k)
  if x.size!=im.size:x=x.resize(im.size,Image.Resampling.LANCZOS)
  if c:x=ImageChops.multiply(x,Image.new('RGBA',im.size,colors[c]+(255,)))
  im.alpha_composite(x)
 return im
def stageB():
 comp=Image.new('RGB',(1470,440))
 for i,s in enumerate([1,.86,.77]):
  a=correction(s) if s!=1 else None
  im=flat(assemble(a));comp.paste(im.crop((445,580,935,1020)),(490*i,0))
 comp.save(W/'hands.png')
 for k,v in a.items():v.save(W/(k[2:]+'-fit.png'))
 done('B',[W/'hands.png',*W.glob('*-fit.png')],ratios=[.86,.77],choice=.77)
if __name__=='__main__' and sys.argv[1]=='B':stageB()
from task073_art import ink,bronze,gold,lit,ivory
claret='#52132f';wine='#811638';red='#bb2745';light='#f0545c';silk='#fff4da';pearl='#dddbee';bluegrey='#9697bd';plum='#30182f'
def leaf(p,x,y,dx,dy,w,c):
 a=math.hypot(dx,dy);u=-dy*w/a;v=dx*w/a
 p.f(c,(x,y),(x+u,y+v,x+.75*dx+u*.5,y+.75*dy+v*.5,x+dx,y+dy),(x+.75*dx-u*.7,y+.75*dy-v*.7,x-u,y-v,x,y))
def lily(p,x,y,r,ang=0):
 def vec(a,z):return (z*math.sin(a),-z*math.cos(a))
 for i in [-1,1]:
  u,v=vec(ang+i*.92,r*.93)
  leaf(p,x,y,u,v,.23*r,gold)
  p.l(lit,.82,(x,y),(x+.77*u,y+.77*v))
 u,v=vec(ang,r*1.38);leaf(p,x,y,u,v,.235*r,lit)
 p.l(bronze,.65,(x,y),(x+.68*u,y+.68*v))
 p.bead(x,y,1.1)
def robe(a,grand):
 # New fabric covers the bodice, leaving head and clasped hands alone.
 p=Brush(a);f,l,c=p.f,p.l,p.cord
 # Back underlayer and far arm lining
 f(plum,(312,418),(331,373),(336,520),(308,520))
 f(wine,(318,416),(330,389),(331,520),(313,520))
 l(red,3,(326,412),(326,520))
 c(1.4,(312,419),(330,378),(334,451),(335,520))
 # Gathered satin. Broad shoulder-to-elbow folds.
 f('#66628c',(178,472),(194,446),(216,460),(234,520),(162,520))
 f(pearl,(182,478),(191,454),(212,477),(207,520),(170,520))
 f('#fff8ec',(189,480),(194,467),(195,519),(177,520))
 f('#777297',(161,395),(179,377),(229,383),(242,406),(264,365),(270,520),(209,520))
 f(pearl,(165,404),(198,382),(234,401),(211,449),(246,397),(259,453),(230,520),(215,520),(217,481,179,462,165,404))
 f('#fff9ee',(169,406),(198,388),(228,404),(214,417,211,444,211,462),(197,445,200,411,169,406))
 f('#aaa9cc',(169,410),(190,430,185,445,211,476),(195,470,174,436,169,410))
 f('#fffdf4',(215,464),(224,423,251,399,265,386),(243,416,248,444,215,464))
 f('#fff5e9',(228,471),(245,456),(236,484),(219,508))
 f('#9e97bd',(242,453),(264,427),(258,495),(229,519))
 l(plum,1.5,(230,395),(215,421,212,436,214,459))
 # Rich woven fall of the near sleeve, shaped to the lifted wrist.
 f(plum,(227,421),(241,389),(275,353),(291,331),(280,391),(303,368),(310,520),(221,520),(240,484,250,435,227,421))
 if grand:
  f(wine,(230,419),(246,390),(285,347),(278,404),(281,520),(227,520),(246,489,254,444,230,419))
  f(red,(233,418),(250,396),(281,359),(270,410),(269,520),(236,520),(256,486,261,437,233,418))
  f(light,(249,398),(279,362),(265,402),(261,443),(259,412,246,410,249,398))
  f('#490c2c',(245,516),(262,478,261,439,253,424),(264,433,265,486,258,516))
  # Turnback, double ogee on the outer edge. Repeated seed-and-lily embroidery.
  c(2.3,(228,420),(239,403,266,378,288,340),(280,388,277,412,282,520))
  c(1.6,(230,419),(257,444,251,483,225,520))
  c(1,(239,420),(268,444,253,489,234,520))
  f('#41152d',(264,415),(275,383),(278,520),(258,520),(268,488,268,452,264,415))
  c(1.1,(275,385),(266,420),(271,471,265,501,261,520))
  for y,x in [(424,272),(449,273),(474,273),(499,271)]:
   lily(p,x,y,5.8);p.loz(x,y+7,2,4,gold)
  lily(p,254,407,9,.52)
  p.star(249,416,3,ivory)
 else:
  f(ivory,(229,420),(251,385),(286,347),(274,398),(277,520),(225,520),(251,454))
  f(pearl,(230,519),(253,479),(258,416),(269,381),(260,495),(250,519))
  f('#9696b6',(227,515),(243,469),(257,425),(249,471))
  c(2,(229,417),(286,346),(276,407),(279,520))
  c(1.2,(239,412),(253,431,256,459,242,494))
 # Cascading inner lining
 f('#2b152e',(282,423),(304,367),(312,520),(283,520))
 f('#72203a',(287,441),(303,386),(301,520),(284,520))
 f('#b33647',(288,442),(296,419),(292,520),(285,520))
 f('#901e3d',(318,458),(329,404),(328,520),(314,520))
 f(red,(318,479),(326,420),(322,506))
 c(1.2,(307,431),(319,409),(325,404))
 c(1.4,(309,420),(320,405),(330,382))
 c(1.4,(282,422),(305,365),(311,480),(313,520))
 c(1,(299,396),(302,520))
 for y in [446,479,512]:p.loz(293,y,4,13,gold);p.loz(293,y,3,10,claret);p.star(293,y,5,lit)
 # Velvet wimple / separate high collar and a shaped breast inset.
 f(claret,(198,281),(213,288,240,291,247,278),(267,296),(258,333),(209,316))
 f(red,(202,286),(224,295,249,289,249,283),(262,294),(256,312),(209,306))
 l('#f78067',1.8,(206,291),(223,298,240,295,249,290))
 c(1.6,(199,281),(208,288,241,293,247,279))
 f('#f8e6c6',(206,313),(256,330),(267,302),(284,336),(242,387),(217,357))
 f('#c69a8c',(209,317),(259,337),(268,308),(273,327),(253,350))
 f(wine,(213,323),(258,343),(270,319),(281,338),(244,382))
 f(red,(222,334),(259,351),(272,332),(273,343),(243,377))
 c(1.6,(207,315),(256,333),(267,303))
 c(1.25,(216,327),(258,346),(271,323))
 c(1.3,(232,368),(253,377),(280,343))
 if grand:
  # Layered fan pauldron, embossed velvet under a short ivory choir mantle.
  f(plum,(119,443),(125,325),(146,302),(178,294),(240,397),(181,388),(146,435))
  f(wine,(122,439),(125,331),(144,306),(178,304),(236,394),(178,378),(153,421))
  f(red,(126,420),(132,318),(173,331),(214,382),(169,368),(150,403))
  f(light,(127,381),(131,343),(149,324),(162,366),(142,356))
  f('#730f32',(133,415),(142,375),(156,355),(152,380))
  # Silk fan panels converge at the shoulder clasp
  f(plum,(124,352),(131,311,145,300,191,281),(224,362),(181,361),(138,390))
  f(silk,(126,350),(133,309,149,304,190,283),(215,353),(178,356),(138,386))
  f('#bdaaba',(128,350),(138,323,150,316,167,312),(141,336,136,365,138,382),(132,365))
  f('#e3ccd0',(144,376),(147,348,159,318,179,311),(166,330,163,346,167,360))
  f('#957785',(156,366),(163,343,168,330,185,313),(174,338),(175,357))
  f('#fbdeb3',(180,307),(196,319),(207,344),(185,333))
  c(2,(126,350),(137,386),(175,357),(205,355))
  l('#b98047',1,(140,374),(140,348,149,322,172,310))
  c(2.7,(120,441),(159,423,156,384,177,371),(207,383),(237,396))
  c(1.15,(125,428),(143,409,153,380,170,371))
  for x,y,ang in [(141,408,.50),(152,390,.72),(196,371,-.44),(213,378,-.37)]:lily(p,x,y,7,ang)
  for j in range(13):
   v=j/12;p.bead(133+40*v,368+27*math.sin(v*math.pi)-5*v,1.55)
 else:
  # A continuous bias-cut velvet cape, with a wide pearl silk lining
  f(claret,(120,443),(125,337,128,315,161,297),(190,284),(237,398),(179,377),(138,439))
  f(red,(124,414),(121,317,157,299,188,289),(213,346),(165,343,139,381,124,414))
  f('#e95c63',(129,354),(140,313,166,308,185,300),(146,341,150,311,129,354))
  f(silk,(121,440),(157,372,180,349,213,359),(232,393),(175,372),(148,428))
  f('#bdaec4',(126,435),(167,364),(190,363),(167,377))
  c(1.6,(121,439),(141,400,174,343,214,359))
  c(2,(121,442),(155,402),(178,375),(233,396))
  lily(p,156,345,13,.42)
 # Framing bands, crested central setting, linked breast chain
 f(plum,(163,295),(191,277),(238,395),(218,382))
 f(wine,(166,295),(190,281),(229,389),(215,379))
 f(red,(170,295),(187,286),(213,361))
 c(2,(163,295),(192,318,204,376,237,396))
 c(2.4,(192,279),(209,326,223,374,237,396))
 c(1.15,(187,284),(205,344),(224,385))
 f(claret,(250,279),(283,293),(293,314),(283,343),(272,307))
 c(2,(250,279),(268,292,278,309,284,341))
 c(1,(263,286),(282,306),(289,321))
 for x,y,ang in [(187,307,-.52),(201,338,-.49),(216,367,-.5),(275,306,-.5)]:lily(p,x,y,7,ang)
 for x,y,r in [(209,300,2.5),(220,304,3.4),(231,307,4)]:p.bead(x,y,r)
 p.loz(245,307,16,23,plum);p.loz(245,307,14,20,gold);p.loz(245,307,12,18,lit)
 p.jewel(245,307,8,12)
 c(1,(206,326),(221,356,245,373,275,344))
 p.loz(245,359,5,11,bronze);p.loz(245,359,4,8,lit);p.loz(245,359,2.5,5,red)
 # Tailored joins along the two cuffs and the surplice
 c(1.3,(281,418),(304,373),(306,390))
 l(plum,1.35,(292,382),(303,360),(307,357))
 
 l('#6c1933',1.4,(285,316),(280,338))
 f(plum,(310,413),(311,380),(313,366),(314,399))
 c(1.25,(311,417),(318,404),(329,388))
 l(plum,1.5,(236,389),(227,382),(219,395))
 if grand:
  f('#bfa9b5',(178,381),(208,397),(215,415),(198,402))
  f('#fff4e2',(174,389),(192,394),(203,412))
  c(1.2,(169,394),(178,384),(211,397),(216,405))
  c(.85,(172,398),(181,390),(209,402))
  l(bluegrey,1,(172,413),(185,421,186,447,207,463))
  for j in range(10):
   u=j/10*math.tau
   leaf(p,174,359,19*math.sin(u),23*math.cos(u),5,bronze)
   leaf(p,174,359,17*math.sin(u),21*math.cos(u),3.6,lit)
  p.jewel(174,359,8,10)
 else:p.jewel(179,371,6,7)
 # Only dress the chest within the already assembled silhouette.
 layer=p.t.resize(a.size,Image.Resampling.LANCZOS)
 allowed=ImageChops.lighter(channel(a),ImageChops.multiply(channel(tile(base)),mesh(saint)).crop((0,0,1300,1300)))
 allowed.paste(channel(a).crop((704,0,1300,1300)),(704,0))
 result=a.copy();result.alpha_composite(layer);result.putalpha(ImageChops.darker(allowed,channel(result)))
 return result
def fit():return {k:Image.open(W/(k[2:]+'-fit.png')).convert('RGBA') for k in K}
def stageC():
 a=fit();cells=[]
 for label,flag in [('A',False),('B',True)]:
  a[saint]=robe(fit()[saint],flag);a[saint].save(W/('robe-'+label+'.png'))
  cells.append((label,assemble(a).crop((25,405,945,1300))))
 plate('02-design','圣者  /  两种礼服结构','同一修正手势，均为未压缩设计合成。左为斜裁披风，右为分层礼肩与翻袖。',cells,2,550,535)
 done('C',[W/'robe-A.png',W/'robe-B.png',t.review/'02-design.png'],recommend='B',alternative='A')
if __name__=='__main__' and sys.argv[1]=='C':stageC()
def selected():
 a=fit();a[saint]=Image.open(W/'robe-B.png').convert('RGBA');return a
def white(im):return im.point(lambda x:255 if x else 0)
def atlas():
 # Reuse the mesh mask and direct atlas slot enumeration, without the old color-only encoder.
 q=src('026');q=q[q.index('groups=collections.defaultdict(list)'):q.index("package=out/'package'")]
 for k in K:tile(k)
 ns=dict(vars(t),targets=K);exec(q.replace("for a in ('R','S2'):","for a in ('R',):"),ns)
 for (_,i),keys in ns['groups'].items():
  k,=keys;ta=o('R:'+str(i)).read();size=(ta.m_Width,ta.m_Height)
  assert set(ns['neighbours']['R',i])==set(j(R/'plan.json')['targets'][k]['neighbors'])
  foreign=Image.new('L',size)
  for v in ns['neighbours']['R',i]:foreign=ImageChops.lighter(foreign,ns['meshmask'](v,size))
  yield k,ta,size,foreign
def decode(data,size):return Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(data,*size),'raw','BGRA')
def diffmask(x,y):
 d=ImageChops.difference(x,y);r=Image.new('L',x.size)
 for v in d.split():r=ImageChops.lighter(r,v)
 return white(r)
def stageD():
 assert all(digest(parent/n)==h for n,h in B.items())
 assert all(digest(f)==h for stage in 'ABC' for f,h in j(R/'resume.json')['stages'][stage]['files'].items())
 arts=selected();buf=bytearray((parent/res).read_bytes());undo=bytearray();stats={}
 for k,ta,size,foreign in atlas():
  pos=ta.m_StreamData.offset;w,h=size;original=decode(bytes(buf[pos:pos+w*h]),size);canvas=original.copy()
  xy=t.records[k]['translation'];art=arts[k];old=tile(k)
  assert not ImageChops.subtract(channel(art),mesh(k)).getbbox()
  change=diffmask(art,old);alpha=diffmask(channel(art),channel(old))
  mask=Image.new('L',size);mask.paste(ImageOps.flip(change),xy)
  ac=Image.new('L',size);ac.paste(ImageOps.flip(alpha),xy)
  canvas.paste(ImageOps.flip(art),xy,ImageOps.flip(change))
  stats[k]=[]
  for m in range(5):
   dims=(w>>m,h>>m);mw,mh=dims;blocks=(mw//4,mh//4)
   def coarse(q):return white(q.resize(blocks,Image.Resampling.BOX)).tobytes()
   guard=coarse(white(foreign.resize(dims,Image.Resampling.BOX)).filter(ImageFilter.MaxFilter(3)))
   use=coarse(mask);opa=coarse(ac);n=0;na=0;skip=0
   small=canvas.resize(dims,Image.Resampling.BOX)
   coded=etcpak.compress_bc3(small.tobytes(),*dims)
   for i,on in enumerate(use):
    if not on:continue
    if guard[i]:skip+=1;continue
    offset=pos+16*i;prior=bytes(buf[offset:offset+16]);new=coded[i*16:i*16+16]
    if not opa[i]:new=prior[:8]+new[8:]
    if k!=saint and not opa[i]:continue
    if new==prior:continue
    undo.extend(struct.pack('<Q16s',offset,prior));buf[offset:offset+16]=new;n+=1;na+=prior[:8]!=new[:8]
   stats[k].append([m,n,na,skip]);pos+=mw*mh
  print(k,stats[k],flush=True)
 delta=W/'undo.zlib';delta.write_bytes(zlib.compress(undo,9))
 P.mkdir(exist_ok=True)
 for n,h in B.items():
  path=P/n
  if path.exists():assert digest(path)==(sha(buf) if n==res else h)
  elif n==res:path.write_bytes(buf)
  else:shutil.copyfile(parent/n,path)
 result={n:digest(P/n) for n in B}
 assert result[res]==sha(buf) and [k for k in B if result[k]!=B[k]]==[res]
 put('build',dict(files=result,identity=identity(result),mip_block_alpha_skipped=stats,undo=digest(delta),count=len(undo)//24))
 done('D',[R/'build.json',delta,*P.iterdir()],validation='six files, pending independent reload')
if __name__=='__main__' and sys.argv[1]=='D':stageD()
@functools.lru_cache(65536)
def material(i,r,g,b):
 if max(r,g,b)<28:return (r+12,g+9,b+17)
 if i==0 and r-b<48 and r>=b and r-g<30:
  return tuple(min(255,round(q)) for q in (r*.94,g*1.17,b*1.56+8))
 if i==1:
  if g>r+20 and g>b+10:return (max(20,r-24),g-10,min(255,b+5))
  if r>120 and b<118 and r>g>95:return (r-10,int(g*.77),int(b*.73))
 if i==2:
  if r>g*1.9:return (int(r*.83),min(255,g+9),min(255,b+20))
  if max(r,g,b)-min(r,g,b)<8:return (int(.78*r),int(.86*g),min(255,round(b*1.1+9)))
 return (r,g,b)
def qualify(i):
 im=tile(samples[i]).copy();q=im.load()
 for y in range(im.height):
  for x in range(im.width):
   r,g,b,a=q[x,y]
   if a:q[x,y]=(*material(i,r,g,b),a)
 p=Brush(im);l,f=p.l,p.f
 if i==0:
  # Cold tempered plate with bevels on the convex surfaces
  f('#cccfe1',(49,348),(60,308,82,286,116,283),(94,293,72,306,62,342))
  f('#f5f5f7',(61,317),(76,298,94,290,107,288),(84,302),(76,312))
  f('#444866',(137,293),(153,306,162,338,145,360),(125,365),(145,331,143,319,137,293))
  l('#efd2a2',2,(54,369),(86,353,111,364,118,362),(143,351))
  l('#e1deeb',1.8,(59,389),(81,381,101,388,116,387))
  for x,y in [(67,361),(112,356),(140,346),(344,363)]:
   p.e(ink,x,y,3,3);p.e('#c18c65',x,y,2,2);p.e(ivory,x-1,y-1,1,1)
  f('#565a79',(177,343),(203,393),(233,457),(258,493),(174,452),(152,406))
  f('#cdd7ed',(184,337),(204,354),(260,477),(228,428))
  f('#e6ecf7',(218,357),(279,389),(320,354),(275,409))
  f('#a3aac8',(279,391),(314,361),(294,428),(264,482))
  l('#f7f5ee',2.1,(197,346),(279,389),(322,354))
  l('#c1c5dc',2,(279,398),(260,486));l(ink,1.3,(275,409),(258,486))
  l('#c7976d',2,(150,448),(257,488),(295,460))
  l('#ebae8d',1.4,(184,285),(229,310,252,315,274,306))
  f('#a44341',(172,278),(190,306,249,347,280,324),(260,330,216,323,172,278))
  l('#fff5d9',1.6,(430,284),(430,396));l(lit,1.6,(299,483),(383,460,451,468,515,470))
 elif i==1:
  # Ranger. Waxed leather, articulated edge, field stitching, padded bracer
  f('#f1debd',(118,343),(126,322,143,316,158,319),(139,328,128,340,126,359))
  f('#7c5750',(164,323),(190,333,197,375,169,392),(144,396),(185,378,177,343,164,323))
  l('#735045',2.5,(120,336),(135,305,176,307,189,342))
  l('#fcd99d',1.4,(123,335),(137,311,170,310,187,344))
  l('#7f5340',1.5,(120,375),(135,401,163,400,180,382))
  for j in range(9):
   a=j*.22+3.6;x=154+33*math.cos(a);y=356+37*math.sin(a)
   l('#fff1c5',1,(x,y),(x-2.8*math.sin(a),y+2.8*math.cos(a)))
  f('#4b2f2b',(240,397),(273,395),(310,420),(271,471),(257,472),(267,440))
  f('#a36345',(244,400),(273,398),(305,419),(272,443),(265,442))
  f('#db9061',(251,401),(273,400),(295,415),(264,410))
  l('#e5b583',1.4,(246,402),(261,431),(261,464),(267,470),(303,423))
  for x,y in [(262,409),(271,429),(270,449)]:p.e('#e6bd84',x,y,2,2)
  f('#25524e',(164,434),(187,469,223,447,256,429),(244,454,213,465,179,465))
  f('#a5bf9b',(184,424),(211,424),(242,413),(209,434))
  l('#d99856',1.6,(181,289),(201,307,250,314,274,301))
  l('#693d2f',2,(170,297),(205,300,221,334,256,324))
  for j in range(8):l('#f0bc81',1.3,(184+j*6,314+j),(187+j*6,315+j))
  leaf(p,272,370,13,-11,4,'#e6e6c4')
 else:
  # Dragon Knight. Overlapping wing plates with a hot bevel and dark scale cores.
  for side in [0,1]:
   def pt(x,y):return (x,y) if side==0 else (370+(150-x)*.72,255+(y-263)*.74)
   for n in range(4):
    x=53+n*9;y=264+n*33
    f('#161a31',pt(x-8,y),pt(x+39,y+3),pt(x+57,y+28),pt(x+31,y+51),pt(x-45,y+74),pt(x-56,y+51))
    f('#5e6686',pt(x-8,y+2),pt(x+36,y+5),pt(x+49,y+25),pt(x+15,y+47),pt(x-41,y+65),pt(x-51,y+52))
    f('#383954',pt(x+35,y+6),pt(x+49,y+25),pt(x+14,y+45),pt(x-38,y+65),pt(x+13,y+32))
    l('#b5bdd2',2,pt(x-48,y+50),pt(x-8,y+3),pt(x+36,y+6))
    l('#c05251',2,pt(x-37,y+64),pt(x+14,y+45),pt(x+44,y+27))
  f('#fc6657',(53,219),(112,230,146,261,164,306),(128,260,76,251,50,250))
  f('#74122c',(60,248),(137,258,132,303,141,343),(155,321),(169,316),(122,268))
  l('#ffb284',2,(51,241),(61,219),(123,230,156,268,170,312))
  l('#ff9a72',2,(325,312),(334,269,354,233,409,208))
  for x,y in [(132,383),(347,361)]:
   p.loz(x,y,10,21,plum);p.loz(x,y,8,18,'#fa6047');p.loz(x,y,4,13,'#561133');l(lit,1,(x-4,y),(x,y-14))
  for n in range(3):
   for sign in [-1,1]:
    x=255+sign*(30+n*13);y=389+n*36
    f('#444864',(x,y-14),(x+sign*28,y-39),(x+sign*24,y-6),(x,y+15),(x-sign*12,y+4))
    l('#a6acc9',1.7,(x-sign*11,y+1),(x,y+14),(x+sign*22,y-4))
  f('#b88962',(247,324),(259,384),(267,445),(245,418),(234,381))
  f('#ffe4ae',(249,329),(257,380),(261,422),(244,379))
  l('#f7ddab',2,(254,337),(281,383),(271,438))
 return p.end()
def stageE():
 cells=[];labels=['骑士   /   冷锻板甲','游侠   /   熟革护臂','龙骑士   /   叠鳞肩甲']
 for i,k in enumerate(samples):
  x=qualify(i);assert not diff(channel(x),channel(tile(k)))
  x.save(Q/(k[2:]+'.png'))
  for label,art in [('原装',None),('试稿',x)]:cells.append((labels[i]+'   '+label,garment(i,art,helmet=i==2,hair=i!=2)))
 plate('07-studies','跨职业工艺验证    /    仅离线合成','上排原装，下排试稿。龙骑士手动隐藏头发，头盔显示规则未经实机核实。三项均未入包。',cells[::2]+cells[1::2],3,450,450)
 plate('08-helmet','龙骑士    /    遮挡诊断','同一服装试稿。中间为强制叠加，右侧隐藏头发，均不代表运行时开关。',[(label,garment(2,x,helm,hair).crop((200,120,1000,920))) for label,helm,hair in [('无盔',False,True),('带发与头盔',True,True),('去发与头盔',True,False)]],3,340,340)
 done('E',[*Q.glob('*.png'),*t.review.glob('0[78]*.png')],samples=samples,inPackage=False)
if __name__=='__main__' and sys.argv[1]=='E':stageE()
def verify_result():
 baseline()
 build=j(R/'build.json');assert build['identity']==identity(build['files'])
 assert set(x.name for x in P.iterdir())==set(B)
 assert {n:digest(P/n) for n in B}==build['files']
 assert [n for n in B if build['files'][n]!=B[n]]==[res]
 plan=j(R/'plan.json')['targets'];protected=set(j('reports/task073/audit.json')['afterRGBA_alpha'])|set(samples)|{'R:2789'}
 for k in K:protected.update(plan[k]['neighbors'])
 protected-=set(K)
 def fingerprints(folder):
  load(folder);d={}
  for k in sorted(protected|set(K),key=lambda s:cons['sprites'].get(s,{}).get('texture',s)):
   v=tile(k);d[k]=[sha(v.tobytes()),sha(channel(v).tobytes())]
  return d
 old=fingerprints(parent)
 load(parent);bounds=[];info={};arts=selected()
 for k,ta,size,foreign in atlas():
  xy=t.records[k]['translation'];pos=ta.m_StreamData.offset
  changed=Image.new('L',size);changed.paste(ImageOps.flip(diffmask(arts[k],tile(k))),xy)
  al=Image.new('L',size);al.paste(ImageOps.flip(diffmask(channel(arts[k]),channel(tile(k)))),xy)
  info[k]=[]
  with (P/res).open('rb') as f,(parent/res).open('rb') as g:
   f.seek(pos);g.seek(pos)
   for m in range(5):
    w,h=[v>>m for v in size];n=w*h
    a=decode(f.read(n),(w,h));b=decode(g.read(n),(w,h))
    guard=white(foreign.resize((w,h),Image.Resampling.BOX)).filter(ImageFilter.MaxFilter(3))
    assert not ImageChops.multiply(diffmask(a,b),guard).getbbox()
    info[k].append([0,0]);bounds.append((pos,pos+n,k,m,w,changed,al,foreign))
    pos+=n
 buf=bytearray((P/res).read_bytes());delta=W/'undo.zlib'
 assert digest(delta)==build['undo'];seen=set()
 for off,prior in struct.iter_unpack('<Q16s',zlib.decompress(delta.read_bytes())):
  assert off not in seen and buf[off:off+16]!=prior
  seen.add(off)
  pos,end,k,m,w,changed,al,foreign=next(row for row in bounds if row[0]<=off<row[1])
  i,r=divmod(off-pos,16);assert r==0
  y,x=divmod(i,w//4);s=4<<m;box=(x*s,y*s,(x+1)*s,(y+1)*s)
  assert changed.crop(box).getbbox() and not foreign.crop(box).getbbox(),(k,m,box)
  info[k][m][0]+=1
  if prior[:8]!=buf[off:off+8]:
   assert al.crop(box).getbbox()
   info[k][m][1]+=1
  buf[off:off+16]=prior
 assert len(seen)==build['count'] and sha(buf)==B[res]
 del buf
 after=fingerprints(P);assert {k for k,v in old.items() if after[k]!=v}==set(K)
 detail={}
 for k in K:
  assert info[k]==[row[1:3] for row in build['mip_block_alpha_skipped'][k]]
  assert json.loads(json.dumps(t.records[k]))['translation']==plan[k]['meta']['translation']
  assert old[k][0]==plan[k]['pixels']
  err=ImageChops.difference(channel(tile(k)),channel(arts[k]))
  assert err.getextrema()[1]<72
  detail[k]=dict(maxAlphaError=err.getextrema()[1],meshLeak=ImageChops.subtract(channel(tile(k)),mesh(k)).getbbox(),alphaChanged=old[k][1]!=after[k][1])
  assert not detail[k]['meshLeak'] and detail[k]['alphaChanged']
 checkskin=[]
 for h,f in [(13,2),(36,7)]:
  x=assemble(h=h,f=f);y=assemble(sk=1,h=h,f=f)
  assert not diff(channel(x),channel(y))
  crop=(755,719,876,873)
  mask=diffmask(x.crop(crop),y.crop(crop));pixels=mask.histogram()[255]
  assert pixels>10000
  checkskin.append([h,f,pixels])
 put('audit',dict(status='OFFLINE_VERIFIED',runtime='RUNTIME_NOT_TESTED',art='PENDING_HUMAN',candidate=build['identity'],targets=detail,before=old,after=after,protected=len(protected),unexpected=[],restored=identity(B),mipBlocksAlpha=info,skinResponses=checkskin,unchangedFiles=sorted(set(B)-{res}),rechecked=['CP017','073','installation A','029/069']))
 print('verified',len(protected),detail,checkskin)
if __name__=='__main__' and sys.argv[1]=='verify':verify_result()
def views():
 assert j(R/'audit.json')['candidate']==j(R/'build.json')['identity']
 assert all(digest(P/n)==h for n,h in j(R/'build.json')['files'].items())
 hand=[];light=[]
 for folder,label in [(cp,'CP017'),(parent,'Task073'),(P,'Task074')]:
  load(folder)
  for sk in [0,1]:
   im=assemble(sk=sk)
   hand.append((label+['  浅肤','  深肤'][sk],im.crop((522,558,947,1068))))
   if not sk:light.append(im)
 plate('01-hands','祈祷手势    /    三套资源独立回读','上排浅肤，下排深肤。统一 FH13、F02 和观察尺度，检查指节、两腕与袖口。',hand[::2]+hand[1::2],3,400,480)
 plate('03-saint','圣者    /    造型与比例','前两列为历史回读，右列为 074 B 候选回读。背饰保留。',[(n,x.crop((20,245,1000,1300))) for n,x in zip(['CP017','Task073','Task074   /   B'],light)],3,445,479)
 trio=[dress(i) for i in range(3)]
 assert trio[2].tobytes()==light[2].tobytes()
 plate('04-tiers','三阶    /    同人完整立绘','候选回读。统一 FH13、F02、发色、肤色与镜头。牧师、主教沿用 073。',[(n,im) for n,im in zip(names,trio)],3,495,495)
 # Mask the back ornament only for the clothing comparison. Exclude head layers in all three.
 robes=[]
 for i,r in enumerate(ids):
  img=Image.new('RGBA',(1300,1300))
  for k,col in zip([data[r]['F'][x] for x in [2,3,0]],[(253,228,221),(241,178,158),None]):
   a=tile(k)
   if col:a=ImageChops.multiply(a,Image.new('RGBA',a.size,col+(255,)))
   img.alpha_composite(a)
  if i==2:
   d=ImageDraw.Draw(img)
   for pts in [[(0,0),(151,0),(151,301),(129,319),(124,344),(119,444),(166,435),(178,456),(182,474),(166,520),(0,520)],[(300,0),(300,276),(355,310),(340,361),(333,380),(338,454),(520,454),(520,0)]]:
    d.polygon([(round(x*2.5),round(y*2.5)) for x,y in pts],(0,0,0,0))
  robes.append((names[i],img.crop((155,687,985,1300))))
 plate('05-garments','仅服装诊断    /    非生产画面','隐藏通用头发与头脸，保留服装自带的手和武器，手工遮去圣者背饰。遮罩边界仅供比较。',robes,3,455,336)
 page=[]
 for w,h in [(337,491),(169,246)]:
  for n,img in zip(names,trio):
   q=img.crop((182,80,1012,1290)).resize((w,h),Image.Resampling.LANCZOS)
   if w==169:
    bg=Image.new('RGBA',(337,491));bg.alpha_composite(q,((337-w)//2,0));q=bg
   page.append((n+f'   {w} × {h}',q))
 plate('06-ui','界面近似    /    两种尺寸','候选回读，采用 044 裁框。请按原像素观察。',page,3,337,491)
 path=t.review/'06-ui.png';im=Image.open(path);im.crop((0,0,im.width,925)).save(path)
 cells=[]
 for h,f in [(13,2),(36,7),(27,9)]:
  for sk in [0,1]:
   cells.append((f'FH{h}  F{f:02}  '+['浅肤','深肤'][sk],assemble(sk=sk,h=h,f=f).crop((165,245,985,1120))))
 plate('09-fit','接合检查    /    074 回读','短发、长辫与蓬发各一组。重点看脸侧、垂发、礼肩、合掌和袖缘。',cells[::2]+cells[1::2],3,370,395)
 cells=[('基础   /   牧师',trio[0]),('进阶   /   主教',trio[1]),('卓越   /   圣者',trio[2])]
 for i,k in enumerate(samples):cells.append((['进阶   /   骑士','进阶   /   游侠','卓越   /   龙骑士'][i],garment(i,Image.open(Q/(k[2:]+'.png')),i==2,i!=2)))
 plate('10-style','工艺参考    /    按职业表达位阶','上排为包内回读，下排为材质试稿。宗教礼服、板甲、猎装与鳞甲各有不同的身份标志。',[(n,im.crop((100,170,1200,1270))) for n,im in cells],3,360,360)
 u=j('reports/task072/production-units.json')['clothing']
 assert len(u)==54
 battle=[k for k,v in u.items() if v['points']]
 portraits=[k for k in battle if k not in [data[r]['roots'][1] for r in ids]]
 assert (len(portraits),len(battle))==(47,50)
 put('remaining',dict(condition='if 073 Priest/Bishop and 074 Saint retained',static=portraits,battle=battle,units={k:[u[k]['classID'],data[u[k]['classID']]['name'],u[k]['sex'],u[k]['pattern'],u[k]['attachment']] for k in battle}))
if __name__=='__main__' and sys.argv[1]=='views':views()
if __name__=='__main__' and sys.argv[1]=='finish':
 state=j(R/'resume.json')
 for st in 'ABCDE':
  for p,h in state['stages'][st]['files'].items():assert digest(p)==h,p
 for p,h in j(R/'plan.json')['inputs'].items():assert digest(p)==h,p
 audit0=j(R/'audit.json')
 assert audit0['candidate']==j(R/'build.json')['identity'] and audit0['restored']==pin
 plates0=sorted(t.review.glob('*.png'));assert len(plates0)==10
 for p in plates0:Image.open(p).verify()
 done('F',[R/'audit.json',R/'remaining.json',Path('scripts/task074.py'),Path('docs/task074.md'),Path('docs/class-art-production-guide.md'),*plates0],validation=audit0['status'],readiness='READY WITH LIMITATIONS',runtime='RUNTIME_NOT_TESTED',art='PENDING_HUMAN',commands='Run .venv/Scripts/python.exe -B scripts/task074.py with A B C D E verify views finish as separate commands in that order. For completed F repeat verify only.')
