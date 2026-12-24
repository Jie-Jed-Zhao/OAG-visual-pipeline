from task050_base import *
def contact():
 head=alpha(cached('S1:1796'));beard=alpha(cached('S2:1855'));gaps=[]
 for y in range(555,652):
  x=max(x for x in range(570,735) if head.getpixel((x,y))>=128)
  r=next((x for x in range(647,746) if beard.getpixel((x,y))>=128),None)
  if r and r>x+1:gaps.append([y,r-x-1])
 return gaps
if __name__=='__main__':
 load(parent);style(3)
 k='S2:1855';a=get(k)[0];dst=a.copy()
 for y in range(419,507):
  shift=max(0,min(7,(y-448)*.45,(507-y)*.32,2.8+abs(y-477)*.4))
  shift=max(shift,min(7,(y-447)*.43,(507-y)*.31),max(0,4-(y-419)*.17))
  for x in range(517,571):
   u=x+shift*min(1,(x-517)/10,(571-x)/23)
   j=int(u);dst.putpixel((x,y),tuple(round(c+(d-c)*(u-j)) for c,d in zip(a.getpixel((j,y)),a.getpixel((j+1,y)))))
 dst.putalpha(ImageChops.multiply(alpha(dst),mask(k)))
 path=out/'paint'/idfile(k);dst.save(path)
 gaps=contact();print(len(gaps),max(g[1] for g in gaps))
 grid([(label,static(parts('M',23,7,9),tiles).crop((570,480,760,700)),'#17ef92') for label,tiles in [('CP015',{}),('trial',{k:dst})]],350,405,2,out/'wing.png')
 resume('MB09 试装',f'CP015 {len(gaps)} 行透底，joint.png 和 wing.png，paint/S2_1855.png 仅内侧上翼随颊线内收，保留外尖。全部已画，未构建。','检查 wing.png 后 scripts/task050_build.py')
