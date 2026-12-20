"""Native-size paint for the shield bearer. All geometry, coverage and tint slots are external."""
from PIL import Image,ImageOps,ImageFilter,ImageDraw,ImageChops
from math import sin,cos,pi
def rgb(im,new):
 new=new.convert('RGB');new.putalpha(im.getchannel('A'));return new
def metal(im,mix=.38):
 lum=im.convert('L')
 steel=ImageOps.colorize(lum,'#0d0d21','#fffcff','#7585ae',blackpoint=18,midpoint=137,whitepoint=237)
 cool=Image.blend(im.convert('RGB'),steel,mix)
 warm=ImageChops.subtract(im.getchannel('R'),im.getchannel('B')).point(lambda x:min(255,32*x))
 gold=ImageOps.colorize(lum,'#301d23','#fff5ca','#bd8244',blackpoint=43,midpoint=155,whitepoint=232)
 return rgb(im,Image.composite(gold,cool,warm).filter(ImageFilter.UnsharpMask(1,60,4)))
def shield(im):
 result=metal(im,.6)
 # Repaint only the central field and bevel, keep native outer ink and silhouette.
 s=4
 tile=Image.new('RGBA',(256*s,512*s))
 d=ImageDraw.Draw(tile)
 def poly(c,*pts):d.polygon([(round(x*s),round(y*s)) for x,y in pts],c)
 # two translucent reflections flanking the vertical ridge
 poly('#f8fcff49',(83,222),(109,192),(142,184),(138,227),(98,297),(85,263))
 poly('#53699a3c',(138,227),(165,192),(185,211),(175,239),(128,320))
 poly('#ffffff69',(98,297),(138,227),(113,292),(102,305))
 poly('#fff9dd74',(113,189),(144,183),(164,185),(144,186))
 # Compass, centered in the rim and foreshortened with the shield.
 def point(x,y):return (140+x*.86-y*.088,248+y+x*.046)
 z=point(0,0)
 rays=[(0,-40),(5,-9),(17,-17),(10,-5),(34,0),(10,5),(17,17),(5,10),(0,39),(-5,10),(-17,17),(-10,5),(-34,0),(-10,-5),(-17,-17),(-5,-9)]
 poly('#493343',*[point(x*1.10,y*1.1) for x,y in rays])
 for i,(x,y) in enumerate(rays):
  poly(['#ffe8a0','#b77838','#fff3c9','#98602f'][i%4],z,point(x,y),point(*rays[(i+1)%16]))
 poly('#563442',point(0,-7),point(6,0),point(0,7),point(-6,0))
 poly('#fff8c6',point(0,-5),point(4,0),point(0,5),point(-4,0))
 poly('#e39842',point(0,-5),point(4,0),point(0,5))
 return rgb(im,Image.alpha_composite(result,tile.resize(im.size,Image.Resampling.LANCZOS)))
def face(im,k):
 # Q eye size and the original lid positions stay fixed.
 w,h=im.size;s=6
 if k in ['2364','968']:
  return rgb(im,ImageOps.colorize(im.convert('L'),'#120f26','#fcffd7','#89af83',midpoint=125))
 if k in ['1042','1043']:
  return rgb(im,ImageOps.colorize(im.convert('L'),'#90738b','#fffbf3',blackpoint=118))
 brow={
 '1041':([(0,12),(10,4),(15,3),(28,7),(29,10),(14,6)],[(36,7),(40,1),(46,0),(50,4),(44,3),(39,6)]),
 '1050':([(0,7),(10,5),(18,7),(31,14),(26,16),(13,10)],[(35,13),(44,3),(50,0),(45,6),(38,14)]),
 '2517':([(1,0),(12,1),(30,9),(26,10),(10,4)],[(39,10),(49,2),(56,0),(51,4),(42,11)]),
 '1138':([(0,10),(12,3),(21,4),(30,8),(26,9),(13,6)],[(39,7),(45,1),(50,0),(50,2),(45,4)])}
 if k not in brow:return rgb(im,ImageOps.colorize(im.convert('L'),'#391f32','#fff0e8','#af5853',midpoint=141))
 result=rgb(im,ImageOps.colorize(im.convert('L'),'#21172b','#ece3ef'))
 tile=Image.new('RGBA',(s*w,s*h));d=ImageDraw.Draw(tile)
 if k in ('1041','1050'):
  # Thin translucent neutral tint over both irises, still modulated by the original eye layer.
  for x,y,rx,ry in ([(17,18,4.4,7.9),(43,14,2.4,7)] if k=='1041' else [(17,20,4,7.7),(43,15,2.4,6.8)]):
   d.ellipse(tuple(round(v*s) for v in (x-rx,y-ry,x+rx,y+ry)),fill='#75889864')
   d.ellipse(tuple(round(v*s) for v in (x-rx*.55,y-ry*.6,x+rx*.55,y+ry*.16)),fill='#192334d5')
   d.ellipse(tuple(round(v*s) for v in (x-1.5,y+ry*.42,x+.4,y+ry*.63)),fill='#f4ffcfbb')
 for pts in brow[k]:
  scaled=[(x*s,y*s) for x,y in pts]
  d.polygon(scaled,'#707184')
  d.line(scaled+scaled[:1],'#291e30',width=6,joint='curve')
 return Image.alpha_composite(result,tile.resize(im.size,Image.Resampling.LANCZOS))
def hairpaint(im):
 lum=im.convert('L')
 return rgb(im,ImageOps.colorize(lum,'#1a172c','#fffdf5','#908fb1',blackpoint=25,midpoint=152,whitepoint=247))
def beard(im):
 out=rgb(im,ImageOps.colorize(im.convert('L'),'#322331','#d6c3bd','#887282'))
 out.putalpha(im.getchannel('A').point(lambda a:int(a*.79)))
 return out
