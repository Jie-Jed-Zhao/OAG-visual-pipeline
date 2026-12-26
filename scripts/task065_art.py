from task065_map import *
import task035_art as pen,task030_paint as combat
first=[5,12,13]
# Native coordinates, root to tip. Narrower reflection than the scalp.
guides={
5:[(488,456,452,454,444,493),(444,479,436,508,478,521),(452,503,469,522,492,528),(534,461,542,480,516,503)],
6:[(395,463,400,492,442,510),(417,487,442,519,482,533),(455,514,478,533,501,540),(493,521,503,532,505,546),(462,458,496,449,530,462),(536,469,531,498,516,520)],
10:[(388,412,384,464,406,479),(390,462,402,486,427,495),(410,486,428,506,453,517),(437,504,448,526,471,539),(464,519,473,547,495,557),(492,521,497,541,495,564),(511,518,524,530,509,551),(501,457,472,460,452,491),(505,457,528,455,545,483)],
11:[(509,454,472,448,445,470),(513,455,530,452,544,468),(463,512,458,542,482,559),(480,520,477,548,490,563),(505,511,511,539,495,557)],
12:[(492,455,448,449,446,489),(447,476,442,517,443,572),(532,459,537,494,529,538),(470,520,477,577,487,620),(490,522,494,600,486,655),(506,517,508,555,495,610)],
13:[(394,467,395,510,421,532),(413,493,424,539,454,548),(440,500,449,539,484,566),(465,499,470,541,496,572),(490,500,504,536,496,568),(518,495,530,528,505,560),(542,484,548,513,529,538),(503,456,471,450,453,486),(510,455,531,454,547,481)],
14:[(384,407,394,473,391,524),(386,473,390,536,421,565),(400,490,398,543,450,592),(422,514,433,576,475,623),(448,526,470,564,480,614),(471,536,500,587,489,649),(501,533,511,595,494,645),(524,514,528,571,505,607),(538,496,547,530,524,577),(507,454,477,453,450,488),(508,455,534,453,552,482)]}
# Shift origin only, retain physical atlas rectangles.
offset={5:(-10,11),6:(0,11),11:(-10,15),12:(-10,15)}
def ramp(v,a,b):return max(0,min(1,(v-a)/(b-a)))
def warp(i,im):
 l,t,r,b=im.getbbox();dest=Image.new('RGBA',im.size);src0=im.convert('RGBa')
 for y in range(t-18,b):
  for x in range(l-19,r):
   side=ramp(x,492,528)
   if i in [5,6,11,12]:
    dy=offset[i][1]
    dx=10 if i!=6 else 10*ramp(x,420,490)
    if i in (5,6):dx+=(6*side-5*(1-side))*ramp(y,530,475)
    if i==12:dx+=6*side
    if i==11:dx-=8*ramp(y,490,510)
    if i==12:dx-=8*ramp(y,490,510)*(1-ramp(x,516,526))*ramp(x,454,465)
    if i in (5,6):
     dx-=11*ramp(y,480,516)*ramp(x,405,487)
     if i==5:dx=max(-10,dx)
   else:
    dy=(16 if i!=13 else 14)*ramp(x,422,461)*ramp(y,423,448)*ramp(y,519 if i!=13 else 493,461)
    dx=ramp(x,430,501)*10*ramp(y,526,465)*ramp(y,420,451)
    dx+=side*(1-ramp(y,472,511))*ramp(y,406,436)*5
    if i==14:dx+=4*side*ramp(y,475,495)*ramp(y,524,510)
    if i in (10,13,14):
     dy+=12*ramp(x,450,486)*ramp(x,546,514)*ramp(y,451,469)*ramp(y,506,469)
     dx+=9*ramp(x,442,478)*ramp(x,540,513)*ramp(y,426,450)*ramp(y,510,476)
   u=x+dx;v=y+dy;j=int(u);h=int(v)
   if j<l-1 or j>=r or h<t-1 or h>=b:continue
   a0=u-j;a1=v-h
   ps=[src0.getpixel((j+m,h+n)) for n in (0,1) for m in (0,1)]
   z=[((1-a0)*p+a0*q)*(1-a1)+((1-a0)*s+a0*w)*a1 for p,q,s,w in zip(*ps)]
   if z[3]>=4:dest.putpixel((x,y),tuple(min(255,round(c*255/z[3])) for c in z[:3])+(round(z[3]),))
 if i==13:
  hole=Image.new('L',(300,150));d=ImageDraw.Draw(hole)
  d.polygon([(3*x,3*y) for x,y in [(12,24),(17,17),(22,12),(31,8),(37,5),(43,8),(50,10),(56,14),(61,22),(52,21),(46,23),(41,22),(35,25),(27,23),(22,24),(18,22)]],255)
  hole=hole.resize((100,50),Image.Resampling.LANCZOS)
  dest.paste((47,39,65,255),(458,459,558,509),hole.filter(ImageFilter.MaxFilter(3)))
  dest.paste((0,0,0,0),(458,459,558,509),hole)
 return dest
def make(i):
 s,=item(i)['static'];k,=item(i)['battle']
 im=warp(i,get(s)[0]);key='B'+str(i)
 pen.locks[key]=[tuple((x*1300/1024-(306 if j%2==0 else 194))*242/548 for j,x in enumerate(g)) for g in guides[i]]
 tile=Image.blend(pen.hair(im,key),pen.hair(im,'B0'),.36 if i in (5,6,11,12) else .22)
 return {s:tile,k:combat.hairpaint(get(k)[0])}
def gaps(i,im):
 head=alpha(cached('S1:1796'));a0=alpha(im.resize(head.size,Image.Resampling.LANCZOS));res=[]
 for y in range(540,662):
  x=max(x for x in range(575,735) if head.getpixel((x,y))>=128)
  r=next((x for x in range(647,746) if a0.getpixel((x,y))>=128),None)
  if r and r>x+1:res.append([y,r-x-1])
 return res
if __name__=='__main__':
 load6(pkg);pen.locks['B0']=[];cells=[];tag=sys.argv[1]
 for i in (first if tag.startswith('first') else [j for j in nums if j not in first]):
  tiles=make(i);s=item(i)['static'][0];im=tiles[s]
  g=gaps(i,im);print(i,im.getbbox(),len(g),g[:3],g[-3:])
  for f in (7,13):cells.append((mb(i)+' MF'+str(f),scene(i,f,tiles=tiles).crop((400,433,840,873))))
  if 'save' in sys.argv:
   for k,img in tiles.items():
    p=work/idfile(k);assert not p.exists();img.save(p)
   mark(mb(i)+' native',[work/idfile(k) for k in tiles],'art.py rest save' if i in first else 'plan.py')
 page(tag,'Trial / MF07 + 13','native before BC3',cells,2,360)
