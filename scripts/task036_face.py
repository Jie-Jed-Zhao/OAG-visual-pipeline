from task036_art import *
def face(g,i):
 b,w,r,f,l=[empty() for _ in range(5)]
 # Local drawing origin (340,300)
 ink='#251e31';brown='#71414a';cream='#fffcfa'
 def stroke(x,y,c,d,ex,ey,width,shade=ink,target=f):
  fill(target,shade,(x,y),(c,d,c,d,ex,ey),(c,d+width,c,d+width,x,y))
 def eyebrow(seq):
  fill(b,'#91899f',*seq);line(f,ink,1.2,*seq,seq[0])
 if g=='M':
  if i==3:
   eyebrow0=[(197,172),(221,161,258,165,283,182),(259,172,228,171,197,172)]
   fill(f,'#4d3e49',*eyebrow0)
   stroke(321,193,335,174,358,183,3)
   stroke(210,183,244,179,271,191,1.5,brown)
   line(f,ink,1.65,(256,297),(274,298,294,300,313,296))
   line(f,brown,1.2,(281,308),(296,307))

  elif i==5:
   eyebrow([(194,169),(236,156,269,164,285,180),(251,169,219,167,194,169)])
   eyebrow([(322,190),(333,178,346,177,359,182),(344,181,331,185,322,190)])
   stroke(211,184,239,178,276,194,1.5,brown)
   stroke(253,305,284,297,313,301,3.1)
   stroke(276,313,287,311,298,311,1.7,brown)

  else:
   eyebrow([(191,159),(224,159,259,174,287,187),(283,192),(249,178,225,165,191,159)])
   eyebrow([(318,199),(333,185,345,181,359,181),(336,192),(320,204)])
   line(f,ink,2,(237,293),(252,301,284,303,307,297))
   stroke(268,310,282,312,294,307,2,brown)

 elif i==10:
  eyebrow([(192,170),(210,157,235,158,249,171),(248,177),(224,166,209,166,192,170)])
  eyebrow([(309,191),(317,180,329,177,340,183),(327,182),(312,197)])
  line(f,ink,1.7,(244,307),(257,316,283,318,295,312))

 else:
  stroke(175,161,217,148,258,177,4)
  stroke(315,191,328,174,350,174,3)
  line(f,ink,1.7,(245,313),(257,310,277,311,297,306))
  stroke(266,320,275,321,283,319,1.6,brown)

 for side,(x,y,rx,ry,radius,slant,sy) in enumerate(pairs[g+str(i)]):
  height=1.33 if i!=10 or g=='M' else 1.52
  left=(x-rx,y-slant-2);right=(x+rx,y+slant+1)
  top=(x-rx*.57,y-ry*height-slant,x+rx*.65,y-ry*height+slant,*right)
  bottom=(x+rx*.62,y+ry*1.3+slant,x-rx*.6,y+ry*1.27-slant,*left)
  mask=empty();fill(mask,cream,left,top,bottom);w.alpha_composite(mask)
  band=empty();fill(band,'#cec9db',(x-rx,y-ry*2),(x+rx,y-ry*2),(x+rx,y+slant),(x-rx,y-slant-ry*.35));cut(band,mask);w.alpha_composite(band)
  xx=x-(rx*.09 if side else rx*.065);yy=y-ry*.06
  eye=empty();hi=empty();detail=empty()
  def oval(layer,col,dx,dy,a,h):ellipse(layer,col,xx+radius*dx,yy+radius*dy*sy,radius*a,radius*h*sy)
  oval(eye,'#273344',0,0,1,1.34);oval(eye,'#74969c',0,0,.86,1.17)
  oval(eye,'#b2ddcb',0,.59,.69,.52);oval(detail,'#25304c99',0,-.58,.88,.78)
  oval(detail,'#1d2c40',0,-.09,.4,.73);oval(detail,'#d7fff790',0,.78,.36,.18)
  oval(hi,cream,-.36,-.31,.24,.25);oval(hi,'#fff9e5',.45,.35,.11,.11)
  cut(eye,mask);cut(detail,eye);cut(hi,eye);r.alpha_composite(eye);f.alpha_composite(detail)
  (f if i==5 else l).alpha_composite(hi)
  thick=5 if g=='M' else 8
  fill(f,ink,left,top,(x+rx*.6,y-ry*height+slant-thick,x-rx*.6,y-ry*height-slant-thick,*left))
  if not side:
   fill(f,ink,(x-rx-9,y-slant-ry*.55),(x-rx*.59,y-slant-ry*.92),(x-rx*.85,y-slant-ry*.26),(x-rx*.71,y-slant+ry*.6))
   if g=='F':fill(f,ink,(x-rx-2,y-ry*.93),(x-rx*.48,y-ry*.84),(x-rx*.85,y-ry*.4))
  else:fill(f,ink,(x+rx+5,y+slant-ry*.68),(x+rx*.5,y+slant-ry*.88),(x+rx*.85,y+slant+ry*.49))
  stroke(x-rx*.54,y+ry*.68-slant*.5,x,y+ry*1.1,x+rx*.55,y+ry*.72+slant*.5,1.5)
 def place(im):
  dest=Image.new('RGBA',(1300,1300));tile=im.resize((700,700),Image.Resampling.LANCZOS)
  tile.putalpha(tile.getchannel('A').point(lambda z:0 if z<5 else z));dest.paste(tile,(340,300));return dest
 return list(map(place,[b,w,r,f,l]))
