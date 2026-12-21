"""Static retouch on the Task035 coordinate system. No file writes."""
from task035_art import *
from task028_design import path
# x,y, half width/height, iris horizontal radius, slope, vertical scale
pairs={
 'M3':[(240,196,32,12,13,5,1),(331,205,21,11,11,-2,1.14)],
 'M5':[(240,199,33,9,12,7,1),(331,207,21,8,10,-2,1.16)],
 'M6':[(238,198,33,14,14,10,1),(332,211,21,12,11,-5,1.18)],
 'F2':[(225,222,36,25,21,5,1),(322,236,22,23,15,-4,1.29)],
 'F10':[(226,226,34,29,23,1,1),(321,239,21,26,16,-2,1.32)]}
# retain the CP012 nose (shared head). Adjust only the independent mouth and lower accent.
def curl(im):
 # narrower span, raise outer ends relative to philtrum; compensate old left bias in mesh.
 box=im.getbbox();w,h=im.crop(box).size
 a=im.crop(box).resize((w*4,h*4),Image.Resampling.LANCZOS)
 b=Image.new('RGBA',a.size)
 for x in range(a.width):
  u=x/a.width
  col=a.crop((x,0,x+1,a.height)).resize((1,round(h*3.35)),Image.Resampling.LANCZOS)
  b.paste(col,(x,round(4+14*math.sin(u*math.pi)**2+2*u)))
 res=Image.new('RGBA',im.size)
 res.paste(b.resize((w-9,h),Image.Resampling.LANCZOS),(box[0]+7,box[1]))
 return res

def back(im,num):
 # 500px review frame. Broad, curved planes follow each cut, independent from fringe.
 a=im.getchannel('A');lum=im.convert('L')
 canvas=Image.new('RGBA',(500*S,780*S))
 def plane(col,*pts):fill(canvas,col,*pts)
 def sweep(col,p,c,d,end,e,f):plane(col,p,(*c,*d,*end),(*e,*f,*p))
 if num==4:
  # reflected inner plane behind neck, near and far curtains
  plane('#8984a8eb',(53,408),(141,304),(190,411),(369,450),(413,369),(477,789),(39,789))
  sweep('#c7c3e1ff',(232,78),(49,105),(99,336),(24,710),(137,485),(63,158))
  sweep('#edeafaff',(167,125),(65,194),(114,349),(40,602),(105,438),(88,222))
  sweep('#70698dcc',(210,98),(65,187),(128,353),(43,669),(129,480),(90,198))
  sweep('#e6e2f6ff',(193,118),(81,204),(157,337),(65,666),(183,407),(87,277))
  sweep('#fffdf8eb',(132,209),(91,272),(128,332),(87,494),(137,348),(109,294))
  sweep('#938db7ed',(143,244),(132,375),(120,429),(73,553),(152,418),(138,363))
  sweep('#b7b2d1ff',(154,335),(132,425),(159,519),(93,718),(154,603),(154,478))
  sweep('#eeeaf9ff',(358,110),(477,202),(390,387),(445,753),(412,447),(494,205))
  sweep('#9993b8ff',(421,203),(457,361),(372,440),(434,729),(396,481),(468,349))
  sweep('#fffefde0',(429,254),(438,324),(404,434),(420,532),(415,437),(449,306))
  sweep('#c2bedfff',(409,292),(401,424),(351,477),(397,695),(379,543),(416,417))
  sweep('#635e83e0',(396,325),(377,479),(368,571),(398,747),(353,601),(373,479))
  # ease near-black inner sawtooth contrast
  ramp=Image.new('L',im.size)
  for y in range(506,756):ImageDraw.Draw(ramp).line((283,y,581,y),min(98,(y-506)*3))
  im=Image.composite(Image.new('RGBA',im.size,'#afa9c9'),im,ramp)
 else:
  sweep('#777299fc',(258,82),(65,81),(39,265),(58,403),(76,325),(24,157))
  sweep('#b6b0d5ff',(251,84),(64,94),(52,211),(35,374),(81,266),(51,137))
  sweep('#eeeafaff',(220,93),(103,110),(75,224),(44,282),(95,244),(92,137))
  sweep('#615c82ff',(196,108),(42,219),(52,370),(79,422),(63,332),(68,210))
  sweep('#d5d0ebff',(224,98),(72,161),(38,338),(121,426),(57,303),(109,153))
  sweep('#797399ff',(164,133),(45,250),(87,366),(114,411),(68,264),(151,154))
  sweep('#f7f3ffff',(178,122),(113,166),(86,222),(86,289),(103,223),(127,182))
  sweep('#aba6cbff',(112,211),(72,332),(97,369),(135,451),(119,371),(91,325))
  sweep('#524e70ff',(114,257),(82,363),(114,413),(142,451),(114,393),(100,352))
  sweep('#e4e1f5ff',(124,297),(112,362),(125,368),(149,449),(131,371),(126,338))
  sweep('#625b7eff',(238,98),(46,154),(3,296),(43,378),(19,279),(65,146))
  sweep('#dad6f4ff',(135,133),(32,191),(41,266),(15,315),(41,291),(38,211))
  sweep('#8881a6ff',(325,98),(427,131),(441,236),(462,351),(419,301),(460,166))
  sweep('#d8d3ebff',(372,129),(421,168),(413,265),(453,358),(439,264),(435,187))
  sweep('#655d82ff',(411,218),(421,311),(399,352),(404,417),(426,334),(432,315))
  sweep('#e6e1f8ff',(407,231),(409,277),(426,319),(397,427),(443,349),(424,297))
  for x,y in [(47,243),(77,241),(100,213),(413,222),(433,238)]:
   sweep('#fffefada',(x-6,y+26),(x-4,y),(x+6,y-17),(x+12,y-23),(x+7,y-8),(x+5,y+18))
 tile=Image.new('RGBA',im.size)
 tile.paste(canvas.resize((394,614),Image.Resampling.LANCZOS),(244,166))
 mask=ImageChops.multiply(tile.getchannel('A'),lum.point(lambda v:min(255,max(0,(v-54)*5))))
 im.paste(tile,mask=mask);im.putalpha(a)
 if num==4:
  # Trim inside the old mesh only. Two loose tips on each curtain.
  m=Image.new('L',(501*S,806*S),255)
  fill(m,0,(0,166),(46,166),(61,345,38,482,8,656),(72,507,59,383,83,298),
       (62,458,94,569,47,742),(105,605,83,538,102,443),(90,647,118,728,91,806),(0,806))
  fill(m,0,(501,165),(493,165),(502,292,434,470,488,637),(455,563,442,465,461,363),
       (424,522,481,668,463,777),(448,689,423,628,421,590),(426,684,443,742,428,806),(501,806))
  m=m.resize((334,537),Image.Resampling.LANCZOS)
  box=(272,218,606,755)
  edge=ImageChops.subtract(m,m.filter(ImageFilter.MinFilter(3)))
  im.paste('#373147',box,edge)
  a.paste(ImageChops.multiply(a.crop(box),m),box);im.putalpha(a)
 return im
