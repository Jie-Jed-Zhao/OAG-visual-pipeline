"""Task033 local curve assets. Use 032's 700-unit head design space."""
from task032_design import empty,tile,fill,line,ellipse,cut,S,Image,ImageChops,Path,json
p=Path('artifacts/task033')
W='#ffffff';dark='#221d2c';ink='#36212a';warm='#965854'
def head():
 # Recover scalp and ear paths at drawing resolution, before the old nose.
 s=Path('scripts/task032_design.py').read_text('utf-8-sig')
 ctx=globals().copy()
 s=s[s.index('def draw():'):s.index(' fill(ink,B,(319,216)')]
 s='\n'.join(row for row in s.split('\n') if '#f8d5ce' not in row).replace("line(ink,I,1.9","line(ink,'#301f2b',1.48")
 exec(s+' return head,shadow,ink\n',ctx)
 skin,shade,outline=ctx['draw']()
 fill(shade,'#ffe2d3',(314,235),(319,234),(325,232),(320,238))
 fill(outline,ink,(321,225),(322,228),(325,232),(319,237),(323.4,232))
 line(outline,'#82483f',.64,(319,237),(318,237.5))
 return skin,shade,outline
def eyes(b):
 brow,white,iris,face,light=[empty() for _ in range(5)]
 if not b:
  near=[(247,183),(258,169,282,171,289,190),(289,206,278,215,258,207),(252,204,249,195,247,183)]
  far=[(325,212),(325,196,336,182,352,187),(351,196,345,210,337,215),(331,216,326,214,325,212)]
  data=[(near,265,191,14.4,18.9),(far,334,202,8.1,15.6)]
 else:
  near=[(247,182),(260,182,282,188,289,199),(282,213,265,211,256,205),(250,197,248,190,247,182)]
  far=[(325,208),(329,199,342,193,351,195),(348,204,342,215,335,215),(329,215,326,213,325,208)]
  data=[(near,265,193,12.6,16.5),(far,335,203,8.1,13.2)]
 for i,(shape,x,y,w,h) in enumerate(data):
  mask=empty()
  fill(mask,W,*shape);fill(white,'#fffdfd',*shape)
  band=empty()
  fill(band,'#d9d4dc',(238,y-30),(364,y-30),(364,y-5),(330,y-1),(286,y+2),(251,y-5),(238,y-2))
  cut(band,mask);white.alpha_composite(band)
  eye=empty();rim=empty()
  def oval(layer,col,dx,dy,rx,ry):ellipse(layer,col,x+w*dx,y+h*dy,w*rx,h*ry)
  oval(eye,'#1e2737',0,0,1,1)
  oval(eye,'#455e72',0,.015,.87,.93)
  oval(eye,'#75a5ad',0,.28,.84,.63)
  oval(eye,'#ace5dc',0,.58,.64,.31)
  oval(rim,'#243046ac',0,-.42,.9,.53)
  oval(rim,'#213346',0,-.03,.39,.59)
  oval(rim,'#253851',0,-.11,.32,.48)
  oval(rim,'#c4ffff68',-.02,.65,.38,.155)
  if i:
   eye=eye.transform(eye.size,Image.Transform.AFFINE,(1,.29,-.29*y*S,0,1,0))
   rim=rim.transform(rim.size,Image.Transform.AFFINE,(1,.29,-.29*y*S,0,1,0))
  cut(eye,mask);iris.alpha_composite(eye)
  cut(rim,eye);face.alpha_composite(rim)
  oval(light,W,-.30 if not i else -.12,-.36 if not b else -.21,.28,.235)
  oval(light,'#faffffdd',.48,.4,.094,.094)
  oval(light,'#efffffaa',.54,-.24,.082,.082)
  oval(light,'#f2fffeaf',-.52,.48,.06,.086)
 if not b:
  fill(face,dark,(237,177),(246,180,252,170,262,171),(268,169,286,174,291,192),(280,172,256,173,249,187),(249,193),(252,201),(242,182),(237,177))
  fill(face,dark,(249,175),(245,169),(260,174))
  fill(face,ink,(253,203),(259,207,267,210,276,209),(266,212,257,208,253,203))
  fill(face,dark,(324,204),(328,186,340,181,350,184),(356,181),(352,191),(343,207),(349,188),(338,185,329,193,324,204))
  fill(face,dark,(325,208),(326,212,330,215,337,214),(331,217,325,215,325,208))
  fill(face,warm,(261,167),(277,166,287,174,293,183),(283,172,276,169,261,167))
  fill(face,ink,(240,155),(261,151,286,156,297,173),(279,158,264,155,240,155))
  fill(face,'#89819c',(252,154.7),(270,154,285,161,292,168),(282,162,270,156,252,154.7))
  fill(face,ink,(327,183),(332,172,342,169,349,168),(341,171,333,176,327,183))
  line(face,ink,1.18,(284,249),(290,252,309,256,314,253))
  ellipse(face,ink,284,249,1.12,1.02)
  fill(face,'#bd7765',(298,260),(302,261),(306,260),(304,262,300,262,298,260))
 else:
  fill(face,dark,(237,177),(248,180,270,174,292,201),(279,191,260,183,248,185),(248,192),(254,204),(242,183))
  fill(face,ink,(252,201),(258,208,268,209,280,209),(271,211,258,209,252,201))
  fill(face,dark,(324,208),(327,195,344,192,355,189),(346,206),(348,196),(338,196,331,200,324,208))
  fill(face,ink,(325,207),(325,214,332,215,339,213),(332,217,324,215,325,207))
  fill(face,warm,(260,176),(270,176,285,184,292,194),(282,184,272,180,260,176))
  for seq in [[(241,159),(260,164,278,176,299,184),(296,186),(276,178,260,167,241,159)],[(321,191),(332,185,344,180,354,178),(328,190),(322,194)]]:
   fill(brow,'#958da7',*seq);line(face,ink,.94,*seq,seq[0])
  line(face,ink,1.26,(281,248),(288,255,308,260,314,254))
  ellipse(face,ink,281,248,1.1,1.12)
 cut(light,iris)
 return [brow if b else None,white,iris,face,light]
def fringe():
 # Raise only the far brow arc and keep the temple lock attached.
 src=Path('scripts/task032_design.py').read_text('utf-8-sig')
 ctx={'__name__':'fringe'}
 src=src[:src.index(" line(front,'#756487'")]
 src=src.replace('359,190),(322,177,289,136','359,181),(322,162,289,135')
 src=src.replace(" line(front,'#352b43'", " edgeMask=empty();fill(edgeMask,W,*fringe);cut(front,edgeMask)\n line(front,'#352b43'")
 exec(src+" return front\n",ctx)
 return ctx['draw']()
def paint():
 result=dict(zip(['S1:2385','S1:2101','S1:2303'],head()))
 result['S1:2500']=fringe()
 cast=empty()
 fill(cast,'#ffe6dcca',(190,165),(218,191),(225,182),(241,165,268,135,272,116),(289,146,323,174,357,188),(367,133),(264,105))
 cut(cast,result['S1:2385'])
 result['S1:1719']=cast
 for b,keys in [(False,[None,1312,1440,2193,2098]),(True,[1346,1903,2258,1795,1849])]:
  for key,layer in zip(keys,eyes(b)):
   if key:result['S2:'+str(key)]=layer
 for k,a in result.items():
  f=tile(a,1024 if k in ('S1:2500','S1:1719') else 1300);print(k,f.getbbox());f.save(p/(k.replace(':','_')+'.png'))
if __name__=='__main__':paint()
