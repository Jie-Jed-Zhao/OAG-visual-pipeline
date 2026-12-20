"""Palette common to the portrait and dagger poses. Details in local portrait coordinates."""
from task028_design import empty,fill,line,ellipse,S
from PIL import Image,ImageChops,ImageOps,ImageFilter
def finish(pic,orig):
 q=pic.convert('RGB');q.putalpha(orig.getchannel('A'));return q
def palette(im):
 # Native shadow boundaries retained on the independently skinned parts.
 out=im.copy()
 for y in range(im.height):
  for x in range(im.width):
   r,g,b,a=im.getpixel((x,y))
   if a<8:continue
   if b>r+9 and b>g:
    v=max(0,min(1,(g-48)/127))
    col=(38+107*v,41+139*v,70+132*v)
   elif r>g+46 and g<48 and b<52:col=(r*.88,42,67)
   elif r>b+16:
    v=min(1,g/153)
    col=(46+136*v,27+99*v,42+57*v)
   elif max(r,g,b)<52:col=(r*.72+19,g*.72+14,b*.72+27)
   else:continue
   out.putpixel((x,y),tuple(round(c) for c in col)+(a,))
 return out
def dress(im):
 under=palette(im)
 tile=empty()
 I='#302638';navy='#273552';sky='#95bed2';gold='#d9a75a';sun='#ffe7a0';leather='#945d46'
 def badge(x,y,r):
  ellipse(tile,I,x,y,r+1.8,r+2)
  ellipse(tile,'#a76933',x,y,r,r)
  ellipse(tile,gold,x,y-1,r*.94,r*.86)
  fill(tile,sun,(x-r*.8,y),(x,y-r),(x+r*.8,y),(x,y-r*.25))
  fill(tile,'#73402a',(x-r*.8,y),(x,y+r*.85),(x+r*.8,y),(x,y+r*.31))
  ellipse(tile,'#ffedb8',x-1,y-2,r*.28,r*.24)
 fill(tile,'#7c4443',(201,-5),(323,-5),(322,83),(199,59))
 # Scarf: indigo folds with a pale selvedge.
 fill(tile,'#46597f',(84,90),(100,37),(132,53),(178,96),(323,123),(449,127),(448,143),(272,129),(440,169),(427,226),(253,152))
 fill(tile,'#2d3959',(98,60),(169,114,349,132,409,149),(294,131),(238,136),(326,178),(228,129),(105,83))
 fill(tile,'#6178a0',(52,108),(98,88,136,107,203,146),(140,119,92,109,52,132))
 fill(tile,'#849fc1',(102,46),(116,79,163,80,227,111),(94,82),(97,60))
 fill(tile,'#839ec0',(286,145),(427,169),(405,192),(320,170))
 fill(tile,'#2b3853',(150,110),(249,154),(335,183),(443,218),(435,242),(267,185))
 line(tile,navy,2,(140,55),(210,90,340,127,438,133))
 line(tile,'#b7dce1',2,(177,71),(270,96,360,109,430,98))
 line(tile,sky,2,(32,165),(128,121,194,186,259,188),(333,197,405,215,436,242))
 line(tile,navy,3,(10,177),(70,125,183,183,246,185),(341,197,393,219,439,244))
 line(tile,'#c49c69',2,(23,157),(123,105,204,184,265,180))
 # Small compass brooch.
 badge(190,139,17);ellipse(tile,'#213753',190,139,13,13)
 fill(tile,sun,(190,125),(193,136),(202,139),(193,142),(190,153),(187,142),(178,139),(187,136))
 ellipse(tile,'#54d8d8',190,139,3.7,4)
 # Seam, gusset and subtle fabric light on the blue jerkin.
 fill(tile,'#3b5377',(199,193),(210,286),(185,345),(174,448),(220,470),(214,354),(231,321),(209,280))
 fill(tile,'#b9e4ef69',(216,197),(260,202),(297,242),(247,216),(226,223))
 fill(tile,'#40547a88',(212,320),(249,356,359,348,423,311),(402,343,344,337,301,364),(261,377,236,353,212,320))
 fill(tile,'#303c60aa',(217,393),(240,437),(301,470),(250,460))
 line(tile,'#304763',1.5,(203,195),(228,276,203,292,182,343))
 line(tile,navy,2.8,(264,186),(478,335,320,378,342,470))
 line(tile,'#aacee4',1.7,(272,191),(482,339,324,376,347,469))
 line(tile,'#d7b97c',2,(240,196),(266,257,300,256,351,281))
 line(tile,'#38446a',1.3,(241,201),(258,234),(307,260))
 # Oiled leather and stitched borders.
 fill(tile,'#f3bd8277',(55,254),(126,244),(98,253),(77,276),(75,316),(84,338),(64,324))
 fill(tile,'#633c3a',(24,365),(69,343),(113,357),(73,354),(42,367),(38,403))
 fill(tile,'#673e3e99',(144,448),(128,489),(106,513),(146,498),(161,478),(171,390))
 fill(tile,'#d09465',(95,368),(118,354),(113,432),(101,478),(95,466))
 for pts in [[(18,284),(78,252,119,251,157,259)],[(48,536),(128,526),(167,502)],[(32,562),(40,592,124,601,167,562)],[(144,266),(158,331),(179,354),(157,503)]]:
  line(tile,'#61393b',4,*pts);line(tile,'#d9a067',1.7,*pts)
 for x,y in [(57,287),(65,331),(73,387),(79,444),(81,493),(76,546),(67,579)]:badge(x,y,8.8)
 for j in range(13):line(tile,'#d1a07d',1.3,(144-j*.7,374+j*9),(143-j*.7,378+j*9))
 for pts in [[(200,480),(272,502,365,493,393,467)],[(189,554),(223,589,340,608,413,544)]]:
  line(tile,'#cb904c',2,*pts)
 for x,y,q in [(238,547,-1),(386,515,1)]:
  fill(tile,'#991e3d',(x-9,y),(x+9,y),(x+q*27,y+98),(x+q*15,y+79))
  fill(tile,'#ff6960',(x-6,y),(x-2,y),(x+q*20,y+74))
  badge(x,y,11)
 line(tile,'#ffe5a1',3,(317,568),(307,554),(312,524),(344,517))
 layer=tile.resize((700,700),Image.Resampling.LANCZOS)
 under.alpha_composite(layer,(290,600))
 return finish(under,im)
def skin(im):
 tile=empty()
 fill(tile,'#e6c7bc',(18,254),(29,188,45,182,105,178),(94,183,51,185,18,254))
 fill(tile,'#edcfc3',(133,179),(176,194,190,220,193,284),(184,241,165,203,133,179))
 fill(tile,'#f6dcd3',(389,143),(381,169),(427,223),(414,164))
 line(tile,'#ffe9d5',3,(50,203),(71,190,104,187,123,191))
 ellipse(tile,'#fff9ea',56,204,6,4)
 pic=im.copy();pic.alpha_composite(tile.resize((700,700),Image.Resampling.LANCZOS),(290,600))
 return finish(pic,im)
