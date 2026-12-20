"""Female rogue. Editable curves in mirrored silver-reference coordinates, separate tint slots."""
from task028_design import empty,fill,line,cut,ellipse,S
from PIL import Image,ImageDraw,ImageOps,ImageFilter,ImageChops
import json
from pathlib import Path
p=Path('artifacts/task032')
layers=json.loads((p/'probe.json').read_text())['layers']
def load(k):return Image.open(p/(k.replace(':','_')+'.png')).convert('RGBA')
def tile(im,z=1300):
 r=Image.new('RGBA',(z,z));scale=z/1300
 n=round(1050*scale);r.paste(im.resize((n,n),Image.Resampling.LANCZOS),(round(164*scale),round(236*scale)))
 r.putalpha(r.getchannel('A').point(lambda v:0 if v<5 else v));return r
def draw():
 back,head,shadow,ink,cast,white,iris,face,glow,front,light=[empty() for i in range(11)]
 W='#ffffff';I='#3c2534';B='#78434a'
 # Independent scalp with ear and a compact chin. The collar belongs to the outfit.
 edge=[(199,176),(196,112,220,87,283,85),(342,82,366,128,357,177),(350,205,356,229,343,248),(335,263,318,278,307,290),(302,296,294,295,283,292),(261,284,234,266,219,228),(216,223,211,229,204,225),(196,217,180,203,185,185),(187,174,191,165,199,176)]
 fill(head,'#fff2e7',*edge);line(ink,I,1.9,*edge)
 fill(shadow,'#f9ded8',(185,192),(193,174,200,169,209,194),(203,206,209,208,214,216),(201,210,194,219,185,192))
 fill(shadow,'#e7c3c4',(217,222),(237,264,257,272,296,293),(272,300),(212,233))
 fill(shadow,'#f8d5ce',(303,233),(312,230,321,234,325,225),(316,241),(311,240))
 fill(shadow,'#fff4e3',(348,187),(357,165),(360,193),(351,224))
 cut(shadow,head)
 line(ink,B,1.2,(189,195),(190,169,202,175,208,194),(204,202,207,209,213,214),(201,208,195,214,194,199))
 line(ink,B,1.2,(194,183),(196,189,199,189,202,184))
 line(ink,B,1.1,(201,209),(196,199,201,192,207,195))
 fill(ink,B,(319,216),(326,229),(316,238),(323,227))
 line(ink,B,1,(306,234),(310,233),(312,235))
 # Back mass, separated from the forehead and from all skin.
 border=[(164,146),(160,240,141,300,110,360),(79,421,75,511,133,574),(119,543,115,521,122,498),(128,549,152,591,223,611),(184,570),(264,628),(313,567),(310,594),(365,549),(390,541,412,514,418,491),(410,503),(433,440,416,400,397,362),(387,340,361,262,374,155),(316,59),(202,83)]
 fill(back,'#aba7c3',*border);line(back,'#282639',2.2,*border,border[0]);shape=back.copy()
 fill(back,'#787492',(189,116),(180,295),(107,457),(129,418,151,392,164,371),(147,451,155,504,197,561),(178,505),(384,532),(400,440),(346,218))
 fill(back,'#e5e2ef',(166,141),(163,287,98,341,94,424),(117,357,159,348,175,269),(161,343,137,344,119,408),(176,340,191,236,196,153))
 fill(back,'#fffaf3',(167,140),(163,264,133,302,111,362),(168,249,169,245,178,159))
 fill(back,'#ede9f6',(358,191),(350,320,420,387,429,430),(420,387,359,343,362,182))
 for seq in [[(176,191),(165,347,118,344,111,425)],[(155,322),(97,422,110,475,124,510)],[(195,182),(184,299,139,365,147,414)],[(348,216),(355,373,421,385,416,457)]]:
  line(back,'#5e5578',1,*seq)
 fill(back,'#d3cfe5',(369,327),(404,365,418,443,391,489),(393,461,403,416,369,327))
 fill(back,'#8c84a6',(391,372),(422,421,407,479,388,499),(414,470,418,420,391,372))
 line(back,'#585373',1,(375,353),(397,380,415,449,393,491))
 cut(back,shape)
 # Separate front hair traced over the concept. No face pixels in the hair layer.
 ref=ImageOps.mirror(Image.open(p/'silver.png').convert('RGB')).resize((568*S,760*S),Image.Resampling.LANCZOS)
 fringe=[(161,201),(158,125,169,72,228,57),(256,26,356,48,378,126),(388,163,387,179,400,195),(383,184),(381,213,355,259,368,293),(345,268,345,231,359,190),(322,177,289,136,272,104),(268,135,239,169,226,172),(222,184,223,196,227,207),(212,195,213,173,199,169),(186,165,184,188,184,207),(173,266,158,303,148,316),(158,272,162,239,161,201)]
 fill(front,W,*fringe)
 lum=Image.new('L',front.size,180);lum.paste(ref.convert('L'))
 col=ImageOps.colorize(lum,'#221c35','#fffdf7','#a59fbd',blackpoint=28,whitepoint=244,midpoint=179)
 col.putalpha(front.getchannel('A'));front=col
 # Remove scarf and background fringes using cool block shadows.
 fill(front,'#dedcec',(162,154),(166,167,181,171,184,168),(181,226,169,282,149,311),(160,265),(164,218))
 fill(front,'#aaa4bf',(303,132),(322,160),(356,173),(359,191),(333,181),(311,157))
 fill(front,'#dcd8e8',(298,121),(321,153,348,162,358,177),(349,173,317,163,298,121))
 line(front,'#776787',.8,(306,133),(326,158,344,156,358,175))
 fill(front,'#aca8c4',(183,183),(180,219,171,271,151,306),(167,283,186,249,183,183))
 fill(front,'#ada5c2',(350,241),(364,213),(368,291),(351,267))
 line(front,'#352b43',1.6,*fringe)
 line(front,'#756487',1,(275,102),(282,140,308,167,334,183))
 fill(front,'#c9c3da',(273,110),(298,166,326,180,337,185),(308,174,275,129,273,110))
 fill(cast,'#ffe6dc',(190,165),(218,191),(225,182),(241,165,268,135,272,116),(287,149,323,185,357,196),(367,133),(264,79))
 cut(cast,head)
 cast.paste((0,0,0,0),(0,0,700*S,104*S))
 for pts in [[(183,123),(197,102),(190,119)],[(218,127),(244,110),(234,122),(209,139)],[(306,106),(336,118),(320,117)],[(345,120),(354,133),(350,122)]]:
  fill(light,'#ffffffa0',*pts)
 cut(light,front)
 # Taper the lower mass to fit the shared page with the male back locks.
 back.paste(back.crop((0,300*S,700*S,680*S)).resize((700*S,255*S),Image.Resampling.LANCZOS),(0,300*S))
 back.paste((0,0,0,0),(0,555*S,700*S,700*S))
 # Independent almond eyes, warm lid shadow and cool translucent iris highlights.
 for x,y,w,h,seq in [(264,190,11.6,11.7,[(248,183),(264,173,284,183,289,196),(278,202,261,201,254,196)]),(334,198,8,9.5,[(324,202),(329,186,341,184,353,188),(347,203,335,212,324,202)])]:
  bounds=empty();fill(bounds,W,*seq)
  fill(white,W,*seq)
  band=empty();fill(band,'#c6bcd1',(x-21,y-19),(x+23,y-21),(x+20,y+1),(x-16,y-4));cut(band,bounds);white.alpha_composite(band)
  eye=empty();ellipse(eye,'#1c2538',x,y,w,h);ellipse(eye,'#587477',x,y+1,w-2,h-2);ellipse(eye,'#8ae6cb',x,y+6,w-3,h*.48)
  cut(eye,bounds);iris.alpha_composite(eye)
  detail=empty();ellipse(detail,'#31294f60',x,y,w,h);ellipse(detail,'#193042ef',x,y-1,w*.36,h*.56)
  cut(detail,bounds);face.alpha_composite(detail)
  ellipse(glow,W,x-4,y-3,2.5,2.3);ellipse(glow,'#fffedf',x+4,y+4,1.1,1.1)
 fill(face,I,(240,178),(249,180),(246,175),(253,179),(270,174,286,184,290,196),(280,184,263,181,250,184),(256,197))
 fill(face,I,(323,203),(327,186,339,181,351,185),(356,182),(352,187),(359,184),(345,201),(349,189),(336,186,328,195,323,203))
 line(face,B,1,(256,196),(262,199,270,200,278,199))
 line(face,B,1,(327,205),(333,208,340,205,343,203))
 line(face,'#925e63',1,(260,175),(273,172,285,180,292,188))
 line(face,'#925e63',1,(325,192),(331,182,338,181,344,180))
 for pts in [[(246,163),(268,157,287,161,297,168),(301,175),(277,165,261,161,246,163)],[(325,180),(338,166,350,166,355,172),(348,170,342,168,327,184)]]:
  fill(face,'#9990a6',*pts);line(face,'#563849',1.15,*pts,pts[0])
 fill(face,'#bc59655c',(275,247),(293,250,306,246,320,252),(304,265,289,257,275,247))
 line(face,B,1.4,(275,247),(291,255,303,252,315,254),(320,252))
 ellipse(face,I,277,248,1.8,1.3);line(face,'#b57572',1,(297,262),(306,264))
 line(face,'#fff4dc',1.2,(298,256),(304,257))
 return dict(zip([0,4,5,7,6,8,9,10,11,12,13],[back,head,shadow,ink,cast,white,iris,face,glow,front,light]))
def export():
 a=draw();ims={}
 for i,im in a.items():
  k=layers[i][0];ims[k]=tile(im,load(k).width)
 import task032_cloth as cloth
 ims['R:2870']=cloth.dress(load('R:2870'));ims['R:3319']=cloth.skin(load('R:3319'))
 return ims
def review(ims):
 panel=Image.new('RGBA',(1300,1300),'#35455d')
 colors=json.loads((p/'probe.json').read_text())['colors']
 for k,c in layers:
  im=ims.get(k)
  if im is None:im=load(k)
  if c:im=ImageChops.multiply(im,Image.new('RGBA',im.size,tuple(colors[c])))
  panel.alpha_composite(im.resize(panel.size,Image.Resampling.LANCZOS))
 panel.crop((274,215,943,1300)).save(p/'dress.png')
 panel.crop((340,248,820,735)).save(p/'fit.png')
 for k,im in ims.items():
  print(k,im.getbbox())
  im.save(p/('fit-'+k.replace(':','_')+'.png'))
if __name__=='__main__':review(export())
