from task050_base import *
from task028_design import empty,line,fill,ellipse,cut
paint=out/'paint';paint.mkdir(exist_ok=True)
ink='#281e31';warm='#8b4950'
# Near and far eye centres, horizontal and vertical radii, iris, lid tilt.
profiles={
'S13':[(230,209,34,14,15,7),(328,212,20,12,11,-5)],
'S14':[(230,208,34,20,11,2),(328,210,20,17,8,-3)],
'M10':[(239,204,34,29,25,2),(334,207,18,24,15,-2)],
'M11':[(238,202,35,10,13,5),(332,208,21,8,10,-2)],
'F11':[(222,226,36,13,18,5),(322,233,21,11,13,-2)],
'M12':[(236,203,36,13,17,6),(331,210,22,11,13,-2)],
'F12':[(222,226,36,15,21,6),(323,233,22,13,15,-2)],
'F3':[(223,225,36,21,20,7),(323,233,21,18,14,-5)],
'F5':[(222,225,35,14,16,4),(323,232,21,12,12,-4)]}
def drawface(n):
 i=int(n[2:]);g='S' if i>=13 else n[0];m=g=='M'
 b,w,r,f,l=[empty() for _ in range(5)]
 def brow(x,y,a,c,d,e,u,v,h):
  p=[(x,y),(a,c,d,e,u,v),(u-1,v+h),(d,e+h,a,c+h*.7,x,y+1)]
  fill(b,'#938a9d',*p);line(f,ink,1.55,*p,p[0])
 def pen(*p,width=2.4,col=ink):line(f,col,width,*p)
 def shade(*p):pen(*p,width=1.45,col=warm)
 if i==13:
  pen((187,171),(219,160,254,175,275,191),width=2.7)
  pen((307,195),(320,182,339,177,350,179),width=2.6)
  ellipse(f,ink,199,239,2.8,2.6)
  pen((254,308),(273,307,293,299,306,309),width=2.8)
  shade((279,315),(286,314),(291,316))
 elif i==14:
  pen((191,175),(211,151,255,158,273,184))
  pen((308,190),(319,171,337,166,347,174))
  pen((255,302),(258,312,274,302,285,302),(292,302,301,309,306,301),width=2.7)
  shade((278,316),(288,315))
 elif i==8:
  brow(211,161,237,163,268,173,284,191,6);brow(318,197,325,181,343,170,358,167,5)
  fill(f,ink,(194,196),(222,192,262,204,276,221),(241,204,201,209,194,196))
  fill(f,ink,(319,216),(324,206,342,201,356,200),(350,211,332,207,319,216))
  shade((221,186),(241,187,252,192,263,200));shade((328,199),(340,193))
  pen((244,287),(270,295,293,310,330,288),width=2.8);shade((282,311),(292,312))
 elif i==10:
  brow(201,157,222,147,250,146,266,157,8);brow(326,166,336,158,348,157,356,162,6)
  pen((265,298),(279,306,300,309,314,300),width=2.1);shade((287,314),(296,314))
 elif i==11:
  if m:
   brow(180,165,216,165,262,169,283,185,3);brow(317,190,334,180,347,181,359,183,3)
   pen((255,301),(275,300,298,298,317,303),width=2.1);shade((289,310),(295,311))
  else:
   brow(172,176,210,174,248,184,269,199,4);brow(306,204,320,195,338,194,347,197,4)
   pen((250,312),(261,312,272,309,278,311));pen((281,311),(293,311),(301,317));shade((275,322),(282,322))
 elif i==12:
  if m:
   brow(181,171,215,161,262,179,285,148,7);brow(315,152,321,171,344,170,359,184,6)
   pen((258,305),(265,297,292,301,315,302),width=2.1);shade((284,311),(297,312))
  else:
   brow(168,184,210,190,246,194,268,162,8);brow(304,168,308,184,328,197,346,197,6)
   pen((254,316),(257,309,267,312,302,312));shade((275,322),(287,322))
 elif i==3:
  pen((172,170),(207,163,247,175,268,197),width=2)
  pen((308,202),(321,181,338,179,346,177),width=2)
  pen((253,314),(269,314,275,309,284,311),(293,312,297,310,301,307))
  shade((275,321),(282,323,287,322,292,319))
 elif i==5:
  brow(174,172,210,169,250,187,268,199,4);brow(307,206,324,187,334,185,348,185,5)
  pen((259,316),(272,312,282,310,297,310));shade((275,322),(286,321))
 for far,(x,y,a,h,rho,s) in enumerate(profiles.get(g+str(i),[])):
  L=(x-a,y-s-2);R=(x+a,y+s+1)
  ht={10:1.47,11:.84,12:.93,14:1.4,5:1.03}.get(i,1.19)
  top=(x-a*.59,y-h*ht-s,x+a*.64,y-h*ht+s,*R)
  bot=(x+a*.61,y+h*1.39+s,x-a*.64,y+h*1.23-s,*L)
  clip=empty();fill(clip,'#fffdf8',L,top,bot);w.alpha_composite(clip)
  band=empty();fill(band,'#d4cdda',L,top,(x+a*.66,y-h*.26+s,x-a*.65,y-h*.48-s,*L));cut(band,clip);w.alpha_composite(band)
  xx=x-({14:6,3:5,5:4,11:1,12:2,10:0}.get(i,2))*(.62 if far else 1)
  yy=y+{12:-4,11:-2,3:-2,10:2}.get(i,0)
  ry=(h*.91 if i in [10,14] else rho*(1.4 if far else 1.19))
  iris=empty();detail=empty();light=empty()
  def dot(layer,color,dx,dy,rx,hh):ellipse(layer,color,xx+dx*rho,yy+dy*ry,rho*rx,ry*hh)
  dot(iris,'#253449',0,0,1,1);dot(iris,'#80a4ac',0,0,.86,.89);dot(iris,'#bce9df',0,.42,.72,.41)
  dot(detail,'#283055a0',0,-.52,.85,.61)
  dot(detail,'#172336',0,-.12,{14:.21,13:.25,3:.28,10:.51,12:.35}.get(i,.39),.62 if i==14 else .51)
  if i!=14:dot(detail,'#d9fff7bb',0,.63,.32,.11)
  if i not in [5,13,14]:
   dot(light,'#fffefa',-.39,-.31 if i not in [11,12] else -.06,.31 if i==10 else .21,.2 if i!=12 else .13)
   if i in [3,10]:dot(light,'white',.39,.36,.1,.09)
  cut(iris,clip);cut(detail,iris);cut(light,iris);r.alpha_composite(iris);f.alpha_composite(detail);l.alpha_composite(light)
  thick={13:10,14:7,11:6 if m else 9,12:8,3:10,5:9,10:8}[i]
  fill(f,ink,L,top,(top[2],top[3]-thick*.63,top[0],top[1]-thick,*L))
  d=-1 if far else 1;u,vv=R if far else L
  fill(f,ink,(u-6*d,vv-8),(u+d*a*.46,vv-h*.7),(u+d*a*.16,vv+h*.48))
  if i==13:
   fill(f,ink,(u-7*d,vv-13),(u+14*d,vv-5),(u+6*d,vv+2))
   pen((u+3*d,vv+4),(u+8*d,vv+6),(u+16*d,vv+10),width=1.8)
  pen((x-.58*a,y+h*.68-s*.6),(x-a*.27,y+h*1.07,x+a*.37,y+h*1.01,x+a*.68,y+h*.63+s*.68),width=1.6 if i!=13 else 2.4)
  if i in [3,5,11,12]:shade((x-a*.72,y-h-10-s),(x-a*.1,y-h-13,x+a*.48,y-h-9,x+a*.69,y-h-7+s))
 for k,img in zip(layers[n],[b,w,r,f,l]):
  if not k:continue
  dest=Image.new('RGBA',(1300,1300));dest.paste(img.resize((700,700),Image.Resampling.LANCZOS),(340,300))
  dest=dest.resize(get(k)[0].size,Image.Resampling.LANCZOS)
  dest.putalpha(alpha(dest).point(lambda v:0 if v<6 else v))
  print(k,dest.crop(dest.getbbox()).size,flush=True)
  dest.save(paint/idfile(k))
if __name__=='__main__':
 load(parent);style(-1)
 group=sys.argv[1];ns={'first':[faces[i] for i in (4,5,10,11)],'rest':[n for n in faces if int(n[2:])<13]}[group]
 cells=[];done=set()
 for n in ns:
  if not done.intersection(mapping[n]) and ('--touch' not in sys.argv or n in ('MF08','MF10')):drawface(n)
  done.update(mapping[n])
  tiles={k:Image.open(paint/idfile(k)) for k in mapping[n]}
  cells.append((n,static(parts(n[0],sample(n)[1],int(n[2:])),tiles).crop((430,380,760,710)),'#43516b'))
 grid(cells,304,304,4,out/(group+'.png'))
 resume(group,' '.join(ns)+' 已落盘 paint/，预览 '+group+'.png，待目检、压缩核验。余 '+str([n for n in names if not all((paint/idfile(k)).exists() for k in mapping[n])]),'检查预览后运行 scripts/task050_art.py rest' if group=='first' else '检查预览后编写 task050_beard.py')
