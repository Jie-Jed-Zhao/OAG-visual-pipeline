from task048_art import *
import task048_art as art
def other(g,i,b,f,brow):
 ink='#271c2c';warm='#894a51'
 if i==9:
  fill(f,ink,(190,153),(218,154,262,177,285,194),(261,183,223,163,198,159))
  fill(f,ink,(315,198),(332,178,345,169,357,166),(354,172),(337,178,329,189,315,198))
  line(f,warm,1.5,(276,184),(287,192))
  line(f,ink,2.2,(267,306),(282,300,302,291,313,297))
  line(f,warm,1.4,(302,302),(311,300))
 elif g=='M':
  brow((184,173),(205,162,258,166,283,182),(258,176,221,169,185,179))
  brow((320,187),(334,175,350,172,359,174),(358,178),(342,178,328,184,320,191))
  line(f,warm,1.35,(207,184),(227,180,255,182,267,188))
  line(f,ink,2.8,(270,303),(277,300,302,299,315,300))
  line(f,warm,1.9,(290,310),(297,310))
 else:
  brow((179,179),(201,175,244,186,266,196),(241,193,208,181,180,184))
  brow((308,202),(323,191,334,186,346,185),(345,189),(331,189,316,199,309,206))
  line(f,ink,2.6,(263,315),(275,311,287,309,300,312))
  line(f,warm,1.4,(276,321),(284,320))
art.other=other
# Same canthi envelope. Flatten the lower profile for 04, push the leading corner for 09.
s=art.s.replace('  mask=empty()',"""  if i==4:
   top=(x-rx*.64,y-ry*1.04-slant,x+rx*.72,y-ry*1.03+slant,*right)
   bottom=(x+rx*.78,y+ry*1.43+slant,x-rx*.76,y+ry*1.38-slant,*left)
  elif i==9:
   top=(x-rx*.65,y-ry*.94-slant,x+rx*.58,y-ry*.78+slant,*right)
   bottom=(x+rx*.32,y+ry*1.36+slant,x-rx*.79,y+ry*1.52-slant,*left)
  mask=empty()""").replace('  eye=empty()',"""  if i==4:yy+=1.5
  if i==9:yy-=2;xx+=1.5
  eye=empty()""").replace('thick=8 if g=="M" else 10','thick=(6 if i==4 else 9) if g=="M" else 10').replace('y-ry*height+slant-thick','y-ry*(1.03 if i==4 else .8 if i==9 else height)+slant-thick').replace('y-ry*height-slant-thick','y-ry*(1.04 if i==4 else .94 if i==9 else height)-slant-thick')
exec(s,vars(art))
def wing(i):
 k=mapping['MB0'+str(i)][0];im=get(k)[0];dst=im.copy()
 # Inner contact follows the far jaw. Compress the outer half more gently.
 for y in range(413 if i==7 else 440,540):
  shift=(15 if i==7 else 14)*min(1,(540-y)/39)*min(1,(y-402)/20 if i==7 else (y-437)/12)
  row=im.crop((0,y,1024,y+1))
  for x in range(504,579):
   factor=min(1,(x-504)/16,max(.32,(580-x)/29))
   u=x+shift*factor;l=int(u)
   dst.putpixel((x,y),tuple(round(a+(b-a)*(u-l)) for a,b in zip(row.getpixel((l,0)),row.getpixel((l+1,0)))))
 dst.putalpha(ImageChops.multiply(alpha(dst),mask(k)))
 return dst
if __name__=='__main__':
 load(parent);style(-1);cells=[]
 for n in names:
  if n[1]=='F':
   tiles=painted(n)
   cells.append((n,render(n,tiles),'#415471'))
  else:
   i=int(n[2:]);tiles={mapping[n][0]:wing(i)}
   cells.append((n,static(parts('M',23,7,i),tiles).crop((431,450,758,777)),'#00ff70'))
  for k,img in tiles.items():img.save(out/idfile(k))
 grid(cells,318,318,4,out/'study.png')
 resume('初稿完成','F07 首件通过内部方向检查。五脸表情、两须远翼草图见 study.png 和 S*.png。','看草图，检查远侧、唇线与装配')
