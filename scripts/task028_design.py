"""Task028. Coordinates traced on the 700px bright sheet. Separate premultiplied coverage by role."""
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageOps
from pathlib import Path
import random,math
out=Path('artifacts/task028')
S=3
def empty():return Image.new('RGBA',(700*S,700*S))
def path(seq):
 p=[seq[0]]
 for v in seq[1:]:
  if len(v)==2:p.append(v);continue
  x,y=p[-1];a,b,c,d,e,f=v
  for i in range(1,33):
   t=i/32;u=1-t
   p.append((u**3*x+3*u*u*t*a+3*u*t*t*c+t**3*e,u**3*y+3*u*u*t*b+3*u*t*t*d+t**3*f))
 return [(round(x*S),round(y*S)) for x,y in p]
def fill(im,col,*seq):ImageDraw.Draw(im).polygon(path(seq),col)
def line(im,col,w,*seq):ImageDraw.Draw(im).line(path(seq),col,width=round(w*S),joint='curve')
def ellipse(im,col,x,y,w,h):ImageDraw.Draw(im).ellipse(tuple(round(t*S) for t in (x-w,y-h,x+w,y+h)),col)
def cut(im,mask):im.putalpha(ImageChops.multiply(im.getchannel('A'),mask.getchannel('A')))
def design(rich=False):
 back,base,shade,cast,outline,white,iris,face,glow,beard,front,sheen=[empty() for i in range(12)]
 ink='#302028';burn='#623f3b';soft='#915c50';W='#ffffff'
 ear=[(268,468),(260,450,256,425,248,415),(243,411,227,423,218,409),(198,378,174,365,181,334),(186,300,205,283,226,303),(245,320,244,339,252,359)]
 jaw=[(511,201),(524,228,530,267,534,299),(532,314,519,322,517,343),(515,364,520,394,510,417),(487,476,474,497,465,537),(461,557,423,557,394,548),(367,540,296,492,268,468)]
 # Short neck terminates just inside CP009 collar.
 scalp=[(219,302),(178,162,256,92,370,99),(454,100,496,144,511,201)]
 fill(base,'#fff0de',*jaw,(251,448),(241,371),(204,314),*scalp)
 line(outline,ink,2,*scalp)
 fill(base,'#fff0de',*ear,(292,340),(303,462))
 fill(base,'#fff0de',(242,402),(279,430),(410,525),(414,543),(360,526),(247,451))
 fill(shade,'#ba9a9c',(242,404),(261,415),(272,465),(403,545),(402,551),(360,535),(247,451))
 fill(shade,'#e3d0c1',(190,339),(190,312,214,283,233,340),(223,357,244,365,241,391),(230,377,214,388,207,360),(207,341,216,337,219,323),(210,339,196,330,196,326))
 fill(shade,'#ffe6d8',(257,425),(269,462),(333,513),(277,465))
 fill(shade,'#f5e4dc',(509,210),(522,249),(534,300),(529,240))
 if rich:
  fill(shade,'#ceacaa',(325,266),(388,255),(437,286),(449,315),(420,326),(398,301),(340,296),(360,280))
  fill(shade,'#dab7b3',(477,299),(530,296),(525,324),(490,319),(472,331))
  fill(shade,'#e2beba',(468,326),(489,386),(482,405),(459,418),(421,401),(456,384))
  fill(shade,'#d9b5ab',(260,349),(319,386),(366,352),(408,344),(369,373),(343,397),(302,395),(267,379))
  fill(shade,'#e6beb3',(277,411),(308,454),(382,515),(417,546),(362,526),(267,460))
  fill(shade,'#edc6b8',(490,433),(460,494),(450,545),(470,526))
 cut(shade,base)
 line(outline,ink,2.6,*jaw);line(outline,ink,2.2,*ear)
 line(outline,ink,1.8,(190,337),(193,297,218,298,232,344),(229,355,224,362,232,369),(239,377,241,381,240,391),(229,378,214,390,194,355))
 line(outline,burn,1.6,(199,328),(207,340,216,327,219,322))
 line(outline,burn,1.6,(213,374),(199,352,216,328,230,342))
 fill(cast,'#efdcdc',(265,301),(269,340),(284,364),(269,350),(259,358))
 fill(cast,'#fdece1',(321,175),(386,184),(439,201),(476,218),(504,213),(514,204),(386,148))
 cut(cast,base)
 # Eyelids and eyes are drawn independently of skin.
 for left,x,y,w,h,seq in [(True,369,304,17,19,[(332,300),(359,284,397,285,409,312),(402,321,390,322,378,319),(351,319,347,315,332,300)]),(False,491,331,13,16,[(475,325),(491,312,510,317,518,334),(512,351,489,344,477,339)])]:
  fill(white,'#fffdf8',*seq)
  if left:fill(white,'#ccc3c5',(333,302),(346,310),(365,298),(406,307),(401,280),(342,286))
  ellipse(iris,'#323638',x,y,w,h);ellipse(iris,'#6a9166',x,y+3,w-3,h-4)
  ellipse(iris,'#bfe8a1',x,y+10,w-7,6)
  ellipse(face,'#172127',x,y-2,6 if left else 4,8)
  ellipse(glow,W,x+6,y-4,3.2,2.8);ellipse(glow,'#faffde',x-6,y+6,1.6,1.5)

 # Clip the upper band of the sclera and the irises.
 bounds=empty()
 fill(bounds,W,(332,300),(359,284,397,285,409,312),(402,321,390,322,378,319),(351,319,347,315,332,300))
 fill(bounds,W,(475,325),(491,312,510,317,518,334),(512,351,489,344,477,339))
 cut(white,bounds);cut(iris,bounds)
 wash=Image.new('RGBA',face.size,'#8e9995')
 wash.putalpha(iris.getchannel('A').point(lambda a:a//2))
 wash.alpha_composite(face);face=wash
 fill(face,ink,(327,299),(347,293,370,279,401,294),(412,303),(403,300),(411,313),(396,296,364,288,338,301),(345,311))
 fill(face,ink,(473,330),(483,308,511,311,518,329),(524,333),(518,334),(510,344),(513,333),(506,316,484,316,473,330))
 for pts in [[(352,316),(361,319,384,319,395,320)],[(477,339),(485,342,498,345,503,344)],[(344,285),(374,277,398,280,416,298)],[(480,313),(489,307,507,306,517,318)],[(403,332),(410,330),(416,326)]]:
  line(face,burn,1.5,*pts)
 for pts in [[(323,267),(344,256,354,251,363,253),(385,257,421,267,430,272),(435,275,439,284,442,290),(414,281,373,260,349,263)],[(480,306),(493,291),(513,287,526,288,529,290),(534,294),(533,306),(528,293,500,300,480,306)]]:
  fill(face,'#797c92',*pts);line(face,ink,2,*pts,pts[0])
 line(face,burn,1.2,(318,268),(335,257));line(face,burn,1.3,(446,293),(453,286))
 fill(shade,'#ceacaa',(434,400),(449,388,462,389,469,391),(482,393,487,389,490,385),(482,401),(461,418))
 line(outline,ink,1.8,(478,314),(471,320,469,324,488,381))
 fill(outline,ink,(491,384),(486,400,473,404,466,414),(469,403,484,397,491,384))
 line(outline,burn,1.6,(441,401),(446,398,450,398,454,401))
 fill(face,ink,(372,433),(358,441,418,441,442,450),(417,445,368,444,363,437),(365,434))
 line(face,ink,2,(442,450),(454,451,466,455,469,449))
 line(face,burn,1.4,(448,442),(454,443))
 fill(face,'#93483778',(410,468),(451,471),(447,482,430,488,410,468));line(face,burn,1.8,(411,468),(427,471,445,473,451,471))
 rng=random.Random(28)
 for x in range(362,484,6):
  y=421+max(0,x-450)*.49+rng.uniform(-2,2)
  line(beard,'#77737ed8',1.7,(x,y),(x+(-5 if x>452 else 7),y+5 if x>452 else y-3))
 for x in range(335,464,7):
  y=546-0.54*max(0,395-x)-max(0,x-448)*.55+rng.uniform(-3,2)
  line(beard,'#79707cdb',1.55,(x,y),(x+(3 if x<420 else -1),y-rng.uniform(5,11)))
 for i in range(17):
  x=rng.randrange(404,456);y=rng.randrange(507,533)
  line(beard,'#77707bb8',1.6,(x,y),(x+1,y-7))
 return [back,base,shade,cast,outline,white,iris,face,glow,beard,front,sheen]
def build(rich=False):
 layers=design(rich)
 im=Image.open(out/'bright.png').convert('RGB').resize((700*S,700*S),Image.Resampling.LANCZOS)
 blue=ImageChops.subtract(im.getchannel('B'),im.getchannel('R')).point(lambda x:max(0,min(255,(68-x)*6)))
 inner=empty()
 fill(inner,'white',(180,341),(178,302,207,279,232,305),(241,310),(251,359),(268,343),(267,297),(277,271),(303,230),(292,235),(313,204),(302,206),(329,185),(316,185),(354,174),(343,171),(382,177),(410,183),(417,188),(430,184),(440,193),(458,204),(475,213),(496,204),(491,211),(513,208),(518,213),(536,293),(550,423),(399,604),(240,533),(213,476),(207,427),(220,405),(181,356))
 # Keep cool hair pixels at the temples and eliminate peach fringe.
 cool=ImageChops.subtract(im.getchannel('R'),im.getchannel('B')).point(lambda x:max(0,255-8*max(0,x-6)))
 matte=ImageChops.multiply(ImageChops.subtract(blue,inner.getchannel('A')),cool)
 dark=im.convert('L')
 hair=ImageOps.colorize(dark,'#191422','#fffefa',mid='#797b99',blackpoint=30,whitepoint=221,midpoint=144)
 hair.putalpha(matte)
 ImageDraw.Draw(matte).polygon(path([(0,505),(192,486),(201,453),(215,475),(218,414),(560,351),(700,358),(700,700),(0,700)]),0)
 ImageDraw.Draw(matte).polygon(path([(322,249),(459,264),(501,301),(510,353),(335,353)]),0)
 hair.putalpha(matte)
 rear=empty()
 fill(rear,'white',(0,284),(126,286),(183,314),(225,407),(258,459),(256,640),(0,640))
 layers[0]=hair.copy();cut(layers[0],rear)
 hair.putalpha(ImageChops.subtract(matte,rear.getchannel('A')))
 layers[10]=hair
 shine=Image.new('RGBA',hair.size,'white')
 shine.putalpha(ImageChops.multiply(hair.getchannel('A'),dark.point(lambda v:min(100,max(0,(v-201)*5)))))
 layers[11]=shine
 result=[]
 for i,layer in enumerate(layers):
  z=1024 if i==9 else 1300
  tile=Image.new('RGBA',(z,z));sz=round(581*z/1300)
  tile.paste(layer.resize((sz,sz),Image.Resampling.LANCZOS),(round(300*z/1300),round(235*z/1300)))
  tile.putalpha(tile.getchannel('A').point(lambda v:v if v>=5 else 0))
  result.append(tile)
 return result
if __name__=='__main__':
 for tag in ['clean','rich']:
  layers=build(tag=='rich')
  canvas=Image.new('RGBA',(1300,1300),'#32425c')
  for i,layer in enumerate(layers):
   if tag=='clean':print(i,layer.getbbox())
   layer.save(out/f'{tag}{i}.png')
   if i in (1,2,3,6):layer=ImageChops.multiply(layer,Image.new('RGBA',layer.size,{1:'#fde4dd',2:'#f1b29e',3:'#f1b29e',6:'#12b900'}[i]))
   canvas.alpha_composite(layer.resize(canvas.size))
  canvas.crop((345,211,835,711)).save(out/(tag+'.png'))
