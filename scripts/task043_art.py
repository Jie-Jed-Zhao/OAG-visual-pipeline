"""Original archer costume detailing. Draw in native UV space, retain native alpha."""
from PIL import Image,ImageDraw,ImageChops,ImageFilter
from task028_design import fill,line,ellipse,S
import math
from functools import lru_cache
ink='#342039';dusk='#5a3543';gold='#dda44e';lit='#ffecaa';edge='#fff6d3'
@lru_cache(65536)
def shade(r,g,b):
 if max(r,g,b)<49:return (24+r//2,17+g//2,32+b//2)
 if r>g*1.5 and g<b*1.75 and r>b*1.6 and g<104:
  v=min(1,max(0,(r-126)/119))
  return (round(94+115*v),round(17+42*v*v),round(46+26*v))
 if r>g+24 and r>b+38:
  t=min(1,g/171)
  if r>210 and b<55:return (min(255,r+5),min(255,g+18),min(255,b+53))
  return (int(48+153*t),int(24+103*t),int(40+38*t))
 if max(r,g,b)-min(r,g,b)<24:
  t=min(1,max(0,(g-92)/145))
  return (int(61+179*t),int(67+181*t),int(100+155*t))
 return r,g,b
def palette(im):
 pic=im.copy();pix=pic.load();box=im.getbbox()
 if not box:return pic
 for y in range(box[1],box[3]):
  for x in range(box[0],box[2]):
   r,g,b,a=pix[x,y]
   if a>15:pix[x,y]=(*shade(r,g,b),a)
 return pic
def rivet(t,x,y,r):
 for c,s,dy in [(ink,1.2,0),('#85502e',1,0),(gold,.93,-.11),(lit,.58,-.35),('#ffffff',.23,-.49)]:
  ellipse(t,c,x,y+r*dy,r*s,r*s*.93)
def accent(t,x,y,s):
 # Fletched arrow crest on a dark blue enamel ground.
 def p(*pts):return [(x+a*s,y+b*s) for a,b in pts]
 for col,w in [(ink,1.14),(gold,1.05),(lit,.97),('#263652',.86)]:
  fill(t,col,*p((0,-48*w),(32*w,-7*w),(26*w,20*w),(0,53*w),(-26*w,20*w),(-32*w,-7*w)))
 fill(t,gold,*p((0,-35),(-17,-3),(-3,-10),(-3,26),(0,35),(3,26),(3,-10),(17,-3)))
 fill(t,lit,*p((0,-35),(-17,-3),(0,-16)))
 for sign in [-1,1]:
  for j in [0,10]:
   fill(t,gold,*p((sign*5,11+j),(sign*21,-2+j),(sign*17,8+j),(sign*5,17+j)))
def plate(im):
 pic=palette(im);t=Image.new('RGBA',(1300*S,1300*S))
 def F(c,*p):fill(t,c,*p)
 def L(c,w,*p):line(t,c,w,*p)
 # Scarlet puffed gambeson with tapered, cool reflected shadows.
 F('#8e203c',(214,947),(257,1000,371,1007,413,962),(398,986),(434,964),(416,1020),(448,1043),(466,1093),(383,1096),(317,1112),(286,1045))
 F('#641932',(231,984),(304,1031,364,1045,431,986),(391,1031),(427,1020),(359,1059),(309,1042),(356,1066),(407,1079),(324,1081))
 F('#f3524d',(221,924),(228,853,244,806,270,802),(337,795,394,851,414,923),(365,866),(385,924),(331,868),(344,930),(279,872),(270,928),(253,889))
 F('#ff8d65',(232,882),(239,827,255,807,276,804),(301,804),(268,816),(282,817),(253,836))
 F('#8b2036',(354,820),(406,845,432,901,442,971),(400,896),(412,933),(376,860))
 F('#f87559',(769,800),(795,736,823,749,845,801),(863,871),(831,817),(841,865),(809,813),(799,871))
 F('#9b2136',(807,934),(846,951,869,892,880,869),(859,964),(810,995),(841,980),(810,1032),(800,1100),(838,1161),(787,1151),(761,1092))
 # Quilted sleeve bands
 for path in [[(239,985),(284,1027,395,1057,437,997)],[(804,939),(832,955,862,923,873,900)]]:
  for c,w in [(ink,20),('#672741',15),(gold,6),(lit,2)]:L(c,w,*path)
 for x,y in [(289,1014),(383,1029),(836,937)]:rivet(t,x,y,5)
 # Steel body. Split reflective planes, blue underturn, engraved border.
 F('#565879',(444,877),(479,973),(500,1060),(609,1120),(718,1099),(778,1012),(753,1104),(704,1180),(586,1203),(483,1103),(461,965))
 F('#858ba9',(467,921),(547,1028),(651,1056),(744,1030),(791,950),(762,1071),(684,1113),(570,1090),(490,1040))
 F('#d3daeb',(588,927),(662,953),(745,867),(763,811),(793,890),(793,967),(757,1013),(655,1049))
 F('#f1f8ff',(681,967),(727,876),(755,838),(777,884),(737,877))
 F('#ffffff',(707,987),(774,910),(783,933),(736,962))
 F('#4a4766',(351,781),(389,755),(601,882),(652,892),(695,770),(707,777),(661,914),(581,894))
 for path in [[(373,780),(490,854,574,893,657,907),(669,856,695,820,704,786)],[(478,1046),(573,1102,709,1118,774,1044)],[(512,1113),(602,1150,706,1143,748,1107)]]:
  L('#433852',10,*path);L('#c89859',5,*path);L('#fff2b4',1.6,*path)
 for x,y in [(496,1075),(578,1106),(681,1111),(739,1091)]:rivet(t,x,y,6)
 # Quiver baldric. Foreshorten at top and tuck behind the far elbow.
 strap=[(314,765),(474,806,583,981,739,1143)]
 for c,w in [(ink,65),('#682f2a',57),('#965138',48),('#b56b42',31)]:L(c,w,*strap)
 L('#efaa64',3,(345,756),(460,782,613,964,747,1111))
 L('#442336',4,(381,816),(509,887,603,1036,712,1149))
 for x,y in [(421,823),(463,855),(609,1000),(678,1075)]:rivet(t,x,y,5)
 for x,y in [(538,932),(552,948)]:
  L(ink,14,(x-23,y+21),(x+23,y-21));L(gold,9,(x-23,y+21),(x+23,y-21));L(lit,3,(x-20,y+17),(x+21,y-20))
 accent(t,519,909,.99)
 # Neck scarf with gold folded edging
 F('#9e4a27',(406,749),(447,715),(477,676),(528,737),(639,758),(688,757),(648,870),(642,880),(544,831))
 F('#df7c29',(430,746),(476,693),(492,726),(557,763),(661,789),(601,788),(665,810),(649,844),(621,851),(501,790))
 F('#ffc046',(455,730),(489,725,503,780,646,797),(584,799),(616,823),(523,789),(539,813))
 F('#ffe584',(556,777),(641,783),(670,751),(652,790),(637,796))
 L('#ffda64',5,(409,747),(515,811,598,860,640,872),(652,824,672,797,688,765))
 L('#6f3925',3,(438,732),(475,771,532,769,595,788))
 # Quiver lip and studs
 for c,w in [(ink,22),('#82442e',17),(gold,9),(lit,3)]:L(c,w,(238,796),(283,759,393,714,451,697))
 for x,y in [(270,775),(322,747),(382,722),(434,703)]:rivet(t,x,y,5)
 # Bracer plates taper along forearm.
 F('#452638',(352,1220),(367,1124,389,1108,440,1121),(501,1138),(546,1205),(639,1286),(603,1300),(437,1300),(371,1243))
 F('#793935',(378,1217),(380,1148),(403,1135),(488,1152),(532,1213),(611,1283),(548,1299),(440,1284))
 F('#b3633e',(387,1159),(413,1138),(473,1156),(500,1198),(455,1180),(484,1218),(422,1193))
 for path in [[(366,1236),(357,1155,388,1111,421,1099)],[(423,1291),(419,1216,458,1165,504,1140)],[(515,1300),(508,1246,534,1212,552,1208)],[(741,1197),(768,1254,848,1263,868,1202)]]:
  for c,w in [(ink,18),('#aa703c',12),(gold,7),(lit,2)]:L(c,w,*path)
 for x,y in [(386,1132),(450,1195),(524,1250),(832,1242)]:rivet(t,x,y,6)
 # Shadow of the quiver rim across the strap and tucked return at the waist.
 L(ink,5,(303,794),(326,784,353,771,388,756))
 L(ink,5,(705,1182),(720,1160,739,1132,749,1111))
 accent(t,312,935,.65)
 # Laminated bow limb
 for c,w in [(ink,9),(gold,5),(lit,2)]:L(c,w,(1009,766),(1062,944,1177,1026,1083,1300))
 for j in range(4):L('#533033',6,(1090+j*2,1046+j*11),(1156+j,1032+j*11))
 t=t.resize(im.size,Image.Resampling.LANCZOS)
 pic.alpha_composite(t);pic.putalpha(im.getchannel('A'))
 return pic
def combat(k,im):
 pic=palette(im)
 # Small scale material contrast; conserve silhouettes and antialiasing.
 pix=pic.load();src=im.load()
 for y in range(2,im.height-2):
  for x in range(2,im.width-2):
   r,g,b,a=src[x,y]
   if a<140 or r<90:continue
   top=src[x,y-2];below=src[x,y+2]
   if top[0]<r-68 and r>135 and top[3]>180:
    pix[x,y]=tuple(min(255,c+d) for c,d in zip(pix[x,y][:3],(24,17,11)))+(a,)
   elif below[0]<r-68 and below[3]>180:
    pix[x,y]=tuple(round(c*.81) for c in pix[x,y][:3])+(a,)
 # Match the portrait baldric across torn-down and baked poses.
 marks={2389:(54,39,83,79),4739:(54,39,83,79),
        2376:(98,53,131,94),1884:(98,91,130,132),
        1946:(102,39,134,75),2379:(170,38,135,82)}
 i=int(k.split(':')[1])
 t=Image.new('RGBA',(S*im.width,S*im.height))
 if i in marks:
  x,y,u,v=marks[i]
  for color,w in [(ink,10),(gold,7),('#804132',5)]:
   line(t,color,w,(x,y),(u,v))
  accent(t,x+(u-x)*.42,y+(v-y)*.42,.18)
  rivet(t,x+(u-x)*.81,y+(v-y)*.81,1.6)
  for color,w in [(ink,3),(gold,1.3)]:
   line(t,color,w,(min(x,u)-3,v-6),(min(x,u)+10,v+2),(max(x,u),v))
 if i in (1505,4142):
  for x in (24,48):
   line(t,ink,4,(x+9,10),(x-4,30))
   line(t,gold,2,(x+9,10),(x-4,30))
 if i==1946:
  for c,w in [(ink,4),(gold,2)]:
   line(t,c,w,(80,131),(95,106,155,132,210,120))
 if i in (2477,1826,2376,1884,2379):
  x,y,w={2477:(8,41,87),1826:(8,41,87),2376:(58,149,113),1884:(58,187,113),1946:(80,145,119),2379:(92,127,125)}[i]
  line(t,'#73213e',4,(x,y),(x+.35*w,y+16,x+.7*w,y+10,x+w,y-6))
  line(t,gold,1.8,(x,y),(x+.35*w,y+16,x+.7*w,y+10,x+w,y-6))
 pic.alpha_composite(t.resize(im.size,Image.Resampling.LANCZOS))
 pic.putalpha(im.getchannel('A'))
 return pic
