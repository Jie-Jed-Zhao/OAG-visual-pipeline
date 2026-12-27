"""Task076. Hand laid-out cloth seams and plate sections on the 340-unit portrait study.
All paths use quadratic curves (control pairs after the initial point) or straight polygons.
"""
from PIL import Image,ImageDraw,ImageChops,ImageFilter,ImageOps,ImageColor
import math,functools
ink='211b35';nav='182041';bone='fff3cd';gold='edb565';ice='e3fbff';snow='fffef3';jade='65e6cb'
def rgb(c):return tuple(bytes.fromhex(c))
def ramp(cs,x):
 x=min(.999999,max(0,x))*(len(cs)-1);n=int(x);d=x-n
 return tuple(round(a*(1-d)+b*d) for a,b in zip(cs[n],cs[n+1]))
@functools.lru_cache(None)
def strip(seq):
 cs=list(map(rgb,seq.split()));im=Image.new('RGB',(512,1));im.putdata([ramp(cs,x/511) for x in range(512)])
 return im
class Studio:
 def __init__(self,im,combat=False):
  self.src=im;self.dst=im.convert('RGB');self.alpha=im.getchannel('A')
  self.combat=combat;self.s=im.width/340;self.dy=600/1300*340
  if combat:
   x,y,r,b=im.getbbox();self.s=(r-x)/100;self.sy=(b-y)/100;self.dx=x;self.dy=y
 def points(self,p,curve):
  if isinstance(p,str):p=list(map(float,p.split()))
  if self.combat:q=[(x*self.s+self.dx,y*self.sy+self.dy) for x,y in zip(p[::2],p[1::2])]
  else:q=[(x*self.s,(y+self.dy)*self.s) for x,y in zip(p[::2],p[1::2])]
  if not curve:return q
  out=[q[0]]
  for n in range(1,len(q)-1,2):
   x,y=out[-1];u,v=q[n];a,b=q[n+1]
   for h in range(1,21):
    z=h/20;t=1-z;out.append((x*t*t+2*u*t*z+a*z*z,y*t*t+2*v*t*z+b*z*z))
  if len(q)%2==0:out.append(q[-1])
  return out
 def layer(self,c,p,w=0,alpha=255,curve=True,angle=0,edge=None):
  q=self.points(p,curve);x,y=zip(*q);m=math.ceil(w*self.s)+3
  l=max(0,int(min(x))-m);r=min(self.dst.width,int(max(x))+m);t=max(0,int(min(y))-m);b=min(self.dst.height,int(max(y))+m)
  if r<=l or b<=t:return
  W=r-l;H=b-t;mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask);v=[(round(i-l),round(j-t)) for i,j in q]
  if w:d.line(v,alpha,width=max(1,round(self.s*w)),joint='curve')
  else:d.polygon(v,alpha)
  if ' ' in c:
   u=math.cos(math.radians(angle));h=math.sin(math.radians(angle));k=510/(abs(u)*W+abs(h)*H)
   col=strip(c).transform((W,H),Image.Transform.AFFINE,(u*k,h*k,256-k*(W*u+H*h)*.5,0,0,.5),Image.Resampling.BILINEAR)
  else:col=rgb(c)
  self.dst.paste(col,(l,t,r,b),mask)
  if edge:self.layer(edge,qraw(p),.72,245,curve)
 def f(self,c,p,angle=0,a=255,edge=None):self.layer(c,p,0,a,True,angle,edge)
 def p(self,c,p,angle=0,a=255,edge=None):self.layer(c,p,0,a,False,angle,edge)
 def l(self,c,w,p,a=255):self.layer(c,p,w,a)
 def line(self,c,w,p,a=255):self.layer(c,p,w,a,False)
 def stud(self,x,y,r=1.6,c=gold):
  for dx,dy,size,color in [(0,0,1.2,ink),(0,-.12,.94,c),(-.22,-.41,.4,snow)]:
   self.p(color,[v for i in range(16) for v in (x+r*(dx+size*math.cos(i*math.pi/8)),y+r*(dy+size*math.sin(i*math.pi/8)))])
 def finish(self):
  # light subpixel antialias only where painted
  v=self.dst;src=self.src.convert('RGB');delta=ImageChops.difference(v,src).convert('L').point(lambda x:255 if x else 0)
  if not self.combat:
   v=Image.composite(v.filter(ImageFilter.GaussianBlur(.62)),src,delta.filter(ImageFilter.MaxFilter(3)))
  if not self.combat and getattr(self,'protect',True):
   inside=(self.alpha.point(lambda x:255 if x>30 else 0) if getattr(self,'clean',False) else self.alpha).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(1))
   v=Image.composite(v,src,inside)
  v.putalpha(self.alpha);return v
def qraw(p):return p
def monk(s,m):
 f,l,p=s.f,s.l,s.p
 if m:
  # shoulder yoke, strips under tension, turned facing and double tie
  f('64302a b6602e ffbc57 e48a31 963f28','199 48 215 52 228 57 243 72 257 94 247 120 212 149 202 158 202 183 157 190 113 183 184 128 199 48',32)
  f('ffe195 e18831 92392b','201 52 197 89 169 130 205 106 223 63 208 86 206 85 209 71 201 52',65)
  f('7a3026 502533','229 61 225 111 165 157 202 141 211 125 193 157 142 184 185 183 203 183 198 150 219 133 213 129 210 135 231 93 229 61',88)
  f('f9ae4b 9c4226','229 61 233 84 220 115 244 104 255 94 246 73 229 61',35)
  f('2a2032 595165 221c31','248 82 223 121 171 163 155 174 129 185 148 185 162 185 206 164 232 131 246 115 257 94',78,255,ink)
  l('ffce80',1.1,'250 86 214 144 138 184')
  l('b66e4d',1,'255 94 213 156 156 184')
  f('fff1cb bda181 fff3d1','187 39 199 95 117 183 142 164 169 126 207 70 190 41',68)
  l(ink,2,'197 49 198 107 118 184')
  for x,y in [(219,117),(225,109),(231,101)]:
   s.line('bd6943',2.4,[x,y,x+12,y+7]);s.line(bone,.7,[x,y-1,x+12,y+6])
  l('fff3ae',1,'201 55 196 93 176 116')
 else:
  f('592533 da7331 ffb044 9c412a','129 119 158 124 188 104 184 123 166 131 179 129 183 126 182 139 185 145 151 158 119 145',38)
  f('422135 882d22','110 137 153 137 181 117 151 146 110 137',8)
  f('261e35 585065 201a2d','176 38 172 56 150 73 157 71 167 72 177 65 186 50 185 44 176 38',25)
  l('ffd183',1,'180 41 175 58 157 71')
  f('231d30 53475d 231e31','109 146 145 161 183 141 184 148 185 164 139 183 100 162',65,255,ink)
  for n in range(3):l('e89d56',1.5,[108-n*2,150+n*5,135,163+n*5,183+n,146+6*n])
  for n in range(3):s.line('ad5031',2.5,[123+n*4,153+n,120+n*4,168+n]);s.line('ffe1a2',.65,[122+n*4,153+n,119+n*4,168+n])
  p('7f3127 d47837 5d2a2a','120 160 130 157 144 185 132 184 124 168 114 181 109 174',35,255,ink)
  l('ffdb89',1,'118 162 124 161 134 183')
def blade(s,m):
 f,l,p=s.f,s.l,s.p
 # Silk robe. Broad, offset pale lapel crosses the chest into the belt.
 if m:
  f('273058 42628b 162442','38 51 92 45 109 26 98 53 144 90 103 102 66 83 49 72 38 51',65,255,ink)
  f('93b9da feffff e4f2ff','40 50 90 42 107 29 96 57 142 87 92 82 40 50',45)
  f('7893b4 d8f4ff','42 51 76 67 122 78 89 77 74 71',65)
  f('1c3054 5283a1 172341','73 45 90 41 106 33 95 55 132 82 100 65 73 45',44)
  l(ice,.95,'81 45 103 56 120 74')
  f('152a48 345478 13213d','126 84 157 98 176 44 178 117 156 155 139 141 126 84',27)
  f('f5ffff c2e4ef 7794b8','176 44 179 86 145 141 153 150 160 150 190 90 176 44',22,255,nav)
  f('345578 132238','120 85 144 124 192 157 165 171 145 154 125 131 120 85',36,255,nav)
  f('8db7ce f6ffff b7cde3','121 90 149 125 190 158 184 159 176 161 135 128 121 90',60)
  l(jade,.85,'124 103 141 135 173 160')
  f('192843 46749a 152339','86 102 62 117 35 120 85 115 99 102 83 133 44 153 87 140 102 103',50)
  f('b0c6de ffffff a2c8de','41 120 78 106 92 105 61 112 41 120',60)
  l(ice,1,'36 154 80 142 101 109')
  xx,yy=147,90
 else:
  f('132745 4784a1 1b2548','79 33 120 51 140 133 125 133 114 104 106 53 79 33',28,255,ink)
  f('b2cbe4 ffffff 9baad4','108 26 121 74 172 106 168 121 157 129 118 96 108 26',63,255,nav)
  f('192b4c 487899 132138','183 42 180 83 134 127 143 134 155 135 186 112 192 67',30,255,nav)
  f('ffffff bde5ed a5bed5','186 53 180 89 139 130 145 133 147 133 189 92 186 53',33)
  l('1c233f',2.1,'175 64 178 96 137 127')
  l(jade,1.2,'189 65 181 108 153 131')
  f('1f2849 3d5477 121e3b','65 113 92 118 108 74 113 104 91 116 109 110 113 108 98 148 59 127',12)
  f('90bfd1 f5ffff 94accd','54 120 93 144 110 104 102 144 56 126',10)
  l('c5f5ff',1,'196 78 190 105 215 118')
  f('131931 315974 18223d','114 132 145 146 171 141 157 158 109 145',68)
  xx,yy=169,151
 # knot, toroidal stone and one hanging cord
 for d in [-1.4,1.4]:l('224253',1.6,[xx+d,yy,xx+d-1,yy+12,xx+d-5,yy+24])
 for d in (-1.4,1.4):l('8cdece',.65,[xx+d,yy,xx+d-1,yy+12,xx+d-5,yy+24])
 s.stud(xx,yy,7,'b6905c')
 s.stud(xx,yy,5.6,'20827b')
 s.stud(xx+.5,yy,1.7,'122b43')
 l(jade,1.3,[xx-4,yy+2,xx,yy+8,xx+4.6,yy])
 s.line('d99952',2,[xx-7,yy+19,xx-2,yy+20])
def draw(im,i,slot):
 s=Studio(im);s.clean=i[:2] in ['08','17','19','21','23','26','27'];s.protect=i[:2] not in ('04','05','25')
 fn=globals()['paint'+i[:2]]
 if slot:front(s,i[-1]=='M')
 else:fn(s,i[-1]=='M')
 return s.finish()
paint04=monk
paint25=blade
def paint05(s,m):
 f,l,p=s.f,s.l,s.p
 # narrow laminated lower cuirass below cloak, leave spear hand facing intact
 if m:
  f('39416a 8196b4 4a547b','113 90 139 85 169 73 174 114 173 122 139 126 103 127 116 104 113 90',28,255,nav)
  f('8799b7 e6f0ff 7385a9','170 73 203 80 218 93 215 111 205 126 184 123 173 122',32,255,nav)
  f('eef8ff 93a9c7','115 91 145 92 171 115 141 81 115 91')
  f('596789 334567','174 115 207 98 215 94 206 118 204 120 187 114 174 115')
  f('293252 495e87 252645','106 112 140 108 173 121 196 114 209 115 206 124 205 128 187 119 172 126 131 124 103 132',12,255,nav)
  l(ice,1.5,'106 113 144 110 173 121 194 113 209 116')
  l('d0dfef',1,'104 124 136 116 172 125')
  for x,y in [(112,118),(202,120),(126,94)]:s.stud(x,y,1.5,'e8c98d')
  l(nav,.95,'171 76 175 105 173 121')
 else:
  f('3a4468 778aad bfcde4','124 65 160 77 201 58 206 69 209 80 185 95 168 102 138 90 120 86 125 77 124 65',14,255,nav)
  f('c0d3eb f9ffff 9db6db','130 69 148 86 166 89 189 75 205 69 181 92 167 97 157 93 130 69',15)
  f('282c50 576a96 212448','113 89 149 99 168 108 189 99 204 89 201 99 198 103 181 111 170 120 139 112 111 113',22,255,nav)
  l(ice,1.5,'113 90 151 102 168 109 191 99 205 89')
  l('abc5ec',1,'114 108 136 106 170 117 181 108 198 99')
  for x,y in [(121,100),(195,100),(130,75)]:s.stud(x,y,1.5,'e8c98d')
bronze='543139 b47a42 fcdc92 b1773b 744339'
bronzelow='402436 865236 513039 a46b45'
def paint16(s,m):
 f,l,p=s.f,s.l,s.p
 # Cast shoulder bowl. Horizon at visor height, bright raised rim.
 x=0 if m else -14;y=0 if m else 4
 def q(path):return [float(z)-(x if i%2==0 else -y) for i,z in enumerate(path.split())]
 f('683c33 b47440 f9cd81 ffeaab b57b42 57313a',q('44 70 52 23 80 22 106 20 110 55 99 72 70 82 55 87 44 70'),28,255,ink)
 f('3c2430 975836 3e2b37',q('44 67 74 75 109 48 108 65 97 78 79 86 51 90 45 81 44 67'),20,245)
 f('fffad7 eeba69 a0643e',q('47 57 58 26 83 26 64 28 53 55 51 58 47 57'))
 l(ink,3,q('45 73 55 91 59 91 80 87 96 81 106 71 111 60'))
 l('ffd06a',1.5,q('45 72 55 90 59 90 80 86 96 80 106 70 111 59'))
 l(bone,1,q('49 50 76 8 105 42'))
 for h,j in [(57,79),(95,68)]:s.stud(h-x,j+y,1.9,'e2a464')
 if m:
  f(bronze,'110 77 125 83 143 85 163 94 199 80 202 90 202 96 179 131 168 140 143 129 105 124',32,255,ink)
  f(bronzelow,'111 87 127 94 142 100 160 128 167 134 124 118 108 118',12)
  f('754128 eebe64 fff3ab','167 93 175 95 198 84 184 121 167 136',22)
  p('432535 7e4731 e6a04e','143 88 166 93 167 135 142 101',13)
  l(ink,2,'111 87 131 95 142 101 159 127 167 135 189 111 199 91')
  l(bone,1.4,'111 86 131 94 143 100 159 126 167 134 189 110 199 90')
  l('a66f44',1.6,'106 127 146 136 166 153 187 139 197 115')
 else:
  f(bronze,'121 78 143 83 163 90 184 90 198 78 190 107 170 122 144 113 111 109',26,255,ink)
  f(bronzelow,'116 87 151 105 169 109 185 104 193 92 184 108 170 122 143 113 112 108',15)
  p('ffeda7 c57a3b 693533','125 115 144 118 168 125 167 152 140 132',25,255,ink)
  p('884c36 ffde88','168 125 183 115 170 153',35,255,ink)
  l(bone,1.5,'120 85 149 99 169 106 184 98 197 83')
  l('fff1ba',1.4,'128 117 157 132 167 151')
 for xx,yy in ([(55,113),(85,113)] if m else [(66,104),(92,110)]):s.stud(xx,yy,1.45)
 f('80472e e8ab54 fff2ba 673441','199 31 208 31 221 58 213 51 206 45 207 58 209 76 203 73 199 31' if not m else '200 28 206 24 219 53 206 38 206 43 219 72 216 80 213 56 200 28',10)
 l('e6ba74',1,'48 145 63 130 66 130 77 137 91 146' if m else '58 136 72 124 73 123 87 135 100 135')
def steelColor(s,mode):
 # Distinct material response by chroma, preserving interleaved cloth, leather and ink
 def adjust(r,g,b):
  y=.29*r+.55*g+.16*b
  if mode==18:
   if max(r,g,b)-min(r,g,b)<.29 and r-b<.125:
    c='11132b 282642 455574 6a84ab 98add0 d2e3f5 f9faff';y=min(1,y*1.08)
   elif r>b+.15 and g<r*.62 and b>g*.44:c='381020 771627 c53632 f37445 fdd0a1'
   else:return r,g,b
  else:
   if g>r*.54 and r-b>.05 and r>g:c='241827 541f29 865033 cb8030 f1bd61 ffe6a6 fffff1'
   else:return r,g,b
  return tuple(x/255 for x in ramp(list(map(rgb,c.split())),y))
 s.dst=s.dst.filter(ImageFilter.Color3DLUT.generate(24,adjust))
steel='354261 748cb5 c5dbf3 8fa7cf 455677'
def paint18(s,m):
 steelColor(s,18)
 # protect belt, neck and handle from steel selectivity
 mask=Image.new('L',s.dst.size);d=ImageDraw.Draw(mask)
 for poly in (['25 23 102 22 98 47 168 91 187 55 198 47 249 57 244 116 201 117 187 159 164 162 100 143 37 137'] if m else ['50 43 102 36 122 70 163 80 183 56 177 37 221 31 228 119 188 123 119 109 102 146 60 126']):d.polygon(s.points(list(map(float,poly.split())),False),255)
 s.dst=Image.composite(s.dst,s.src.convert('RGB'),mask.filter(ImageFilter.GaussianBlur(4)))
 f,l,p=s.f,s.l,s.p
 if m:
  f(steel,'31 77 33 38 66 28 101 19 112 65 100 81 78 83 55 79 37 87',24,255,nav)
  f('2e3d60 7691ac 29355a','32 70 53 53 81 62 97 67 110 52 108 77 93 79 61 77 36 86',28)
  l(ice,1.6,'34 71 53 52 80 61 98 67 110 52')
  f('cddcf4 ffffff 9eb1dc','38 60 51 30 77 29 59 33 48 53',28)
  for x,y in [(44,76),(79,73),(100,69)]:s.stud(x,y,1.6,'d2b491')
  p(steel,'114 57 157 89 185 88 211 71 192 131 168 160 102 137 96 118 111 89',18,255,nav)
  p('293654 4a587c 819aba','111 67 134 94 169 113 168 156 103 134 97 116',30)
  p('f3fdff 93a4c8','173 110 208 79 191 128 170 151',35)
  s.line(nav,3,'114 67 170 105 209 74');s.line(ice,1.7,'114 66 170 103 209 73')
  s.line('c8dffc',1,'112 74 167 112 168 154')
  l('ac7859',2,'101 129 148 145 168 156 181 146 191 130')
 else:
  f(steel,'63 79 59 54 85 41 109 29 122 60 126 81 115 91 92 76 66 91',22,255,nav)
  f('293955 738aaa 2d3356','64 74 88 54 116 74 120 82 115 90 92 76 66 91',16)
  l(ice,1.6,'64 74 88 54 116 74')
  f('cddcf4 ffffff b2d5fd','68 69 78 40 101 40 85 44 75 65',25)
  for x,y in [(72,80),(109,78),(108,51)]:s.stud(x,y,1.6,'d2b491')
  f(steel,'126 61 160 78 188 56 196 62 199 74 190 103 177 122 150 118 120 107 127 83 126 61',23,255,nav)
  p('39435f 556c91 334260','126 77 177 105 177 121 120 107',18)
  p('c5e1ff 8297bc','177 104 198 75 178 118')
  s.line(nav,3,'126 75 177 104 198 74');s.line(ice,1.5,'126 74 177 102 198 73')
  s.line('c7dbfc',1,'126 82 173 108 175 119')
  l('ac7859',1.5,'122 105 148 114 176 120 180 116 184 108')
 # dyed scarf, common fold lighting
 if m:
  f('7d1b2a bc3027 ec6441 8c1726','104 26 154 64 187 43 193 70 178 81 145 81 104 26',63,255,'591529')
  l('ffac77',1,'111 37 162 76 185 53')
 else:
  f('7d1b2a c33228 e76246 911d26','105 24 147 52 181 42 188 55 182 59 149 85 105 24',65,255,'591529')
  l('ffab75',1,'111 34 154 65 180 51')
def paint19(s,m):
 steelColor(s,19);f,l,p=s.f,s.l,s.p
 # double-shelled gilded spaulder, reflected dark red cloth under the raised outer leaf
 x,y=(0,0) if m else (23,6)
 def q(path):return [float(z)+(x if i%2==0 else y) for i,z in enumerate(path.split())]
 f('774028 d68b2d fff0a3 fffad9 eab85c 8d462a 59404a',q('38 74 44 31 76 32 107 29 112 74 87 94 43 86'),20,255,ink)
 f('743130 b37631 e9ac46 7c432e 452437',q('39 74 72 95 112 72 110 102 88 108 54 127 39 74'),17,255,ink)
 l('fff2af',2,q('39 74 76 95 112 71'))
 l('5a2922',1.8,q('42 81 77 102 111 78'))
 f('854324 f7ce67 fffed3 c37c33 713332',q('54 54 61 31 80 24 69 43 62 76 61 90 67 109 51 84 54 54'),8,255,'773828')
 l('fffed5',1.4,q('56 76 56 45 74 29'))
 s.stud(60+x,81+y,4.3,'a41624')
 for j in (0,1):l('ffdb82',.9,q('78 98 95 95 106 86') if j else q('46 87 50 93 55 96'))
 if m:
  f('79442b ba782b fce183 fff9c0 995833','109 79 129 82 151 97 174 114 198 100 187 123 174 139 146 113 104 111',17,255,ink)
  p('6f3031 914626 5c2731','105 98 144 108 173 133 169 150 142 126 102 117',9,255,ink)
  p('f8c456 fff2af b57c3a','102 118 140 127 167 152 158 161 131 144 106 139',14,255,ink)
  l('fffbcd',2,'110 83 145 95 173 124 185 117 199 103')
  f('563035 bf7b3c fff4b8','213 64 254 62 296 62 258 71 218 74',48)
  p('633133 a45629 ffea87','218 92 240 102 266 87 257 106 217 98',5)
  x,y=167,142
 else:
  f('924c2a ffc75e fff7ac c17e33 683132','129 79 149 75 165 88 178 100 192 98 186 117 166 123 141 117 122 103',32,255,ink)
  f('682532 98552c 622536','113 99 139 115 167 119 184 113 187 104 184 124 163 130 133 125 113 108',15,255,ink)
  f('bf7a30 ffe492 8b4730','116 113 143 129 165 131 158 151 169 174 131 151 118 140',12,255,ink)
  l('fff3ab',1.5,'118 104 143 117 165 118 180 114 191 101')
  p('6a2c2a bc712f fbd679','210 96 235 107 248 98 244 114 205 102',8)
  x,y=166,126
 # ruby cross in relief at the point where the tassets meet
 p('56212d f4b64f 7c3227',[x-4,y-8,x,y-23,x+4,y-8,x+13,y-5,x+4,y,x,y+28,x-4,y,x-13,y-5],12,255,ink)
 p('fffed3 eeb74b',[x,y-20,x,y+20,x-2,y-2,x-10,y-5,x-2,y-6],0)
 s.stud(x,y-5,3.6,'c02625')
cobalt='151d48 2343a3 547de5 223772 111a40'
moon='496499 9bcbed fbffff 92b6dd 435485'
def paint08(s,m):
 f,l,p=s.f,s.l,s.p
 if m:
  # Replace the bottom of the overly deep mantle with an armoured yoke.
  f(cobalt,'51 94 117 65 172 78 189 90 219 90 205 128 189 149 174 169 167 190 100 186 96 152 93 130 57 125',28,255,nav)
  f(moon,'49 101 88 107 113 94 166 69 171 76 149 113 102 123 68 125 49 101',30,255,nav)
  f('253b72 81b3da 233983','46 94 87 108 136 72 129 96 75 111 101 112 126 106 95 134 56 112',4)
  p('754e54 b78b86 784d59','35 73 66 51 101 56 115 38 112 60 134 53 141 62 160 55 168 65 142 79 147 69 112 94 115 84 80 100 86 91 58 100 63 91 35 95 44 86 30 87',55)
  f('96a4bc e1ecf4 92a4bd','42 73 71 60 78 45 73 61 61 70 88 65 101 45 99 67 86 75 123 64 126 40 133 57 114 73 138 66 148 53 140 78 103 83 113 75 116 67 87 87 73 86 79 80 79 76 50 87 33 85',35)
  f(moon,'113 116 147 102 169 74 174 112 174 135 147 117 103 128',28,255,nav)
  p('1d2958 4792d6 171d46','118 114 147 107 167 85 158 107 165 119 147 113',30)
  f(moon,'178 77 194 93 218 91 204 106 187 108 179 126 174 135 179 113 178 77',51,255,nav)
  f('182048 294299 537bdd','98 131 141 115 174 141 194 121 204 118 188 160 171 178 141 147 95 155',10,255,nav)
  l(ice,1.4,'98 132 141 118 173 143 196 122 203 121')
  l('98b6ec',1,'99 143 142 126 172 155 186 143 197 132')
  p('5d78aa dbfaff 456598','168 84 180 78 177 100 185 97 172 144 173 110 164 116',6,255,nav)
  p('2184bb 75fcff','175 94 170 110 179 105 175 122')
  x,y=173,71
 else:
  f(cobalt,'107 121 112 87 132 64 158 41 185 52 211 65 209 84 205 107 190 120 164 137 108 126',33,255,nav)
  f('304785 739fff 121b42','131 67 142 40 170 47 192 37 199 63 163 71 131 67',30,255,nav)
  f(moon,'128 62 142 50 167 51 185 46 199 59 190 65 174 80 157 65 128 62',38,255,nav)
  p('14205d 226bb1 1b274f','142 56 174 62 184 53 174 73',22)
  f(moon,'128 68 161 81 177 97 189 76 203 67 211 79 205 87 196 84 181 111 144 84 116 95',26,255,nav)
  f('243977 7ec8ff 304485','123 85 145 78 171 99 145 88 123 90',3)
  f(cobalt,'110 99 145 90 181 117 195 99 204 96 190 127 196 165 151 144 111 155 119 129 110 99',20,255,nav)
  f(moon,'109 109 141 119 166 113 143 128 118 126 147 137 170 120 158 148 117 145',28,255,nav)
  l('24325c',2,'115 128 131 133 151 125')
  p(moon,'170 79 182 72 181 91 191 85 179 132 176 102 168 107',20,255,nav)
  p('107cae 8efffd','177 88 173 100 182 95 179 112')
  l(nav,1.7,'114 99 133 115 174 114')
  x,y=181,117
 s.stud(x,y,8,'d9eaff');s.stud(x,y,6.3,'183b81')
 f('bee9ff 25d4e2',[x-4,y,x,y+4,x+4,y-1,x,y+9,x-4,y])
violet='1c1139 563784 8863bc 392462 191734'
def orbit(s,x,y,n):
 # astrolabe with an inclined orbit and a single suspended star
 for w,col in [(3.8,'211634'),(1.8,'d2b276')]:
  path=[v for i in range(51) for v in (x+n*math.sin(i*.12566),y+n*math.cos(i*.12566))]
  s.line(col,w,path)
 s.l('fff5d1',1,[x-n*1.5,y+n,x-n*.9,y-n*.1,x+n*1.3,y-n*.8])
 s.p('fdfadd 99a7ff',[x,y-n*1.3,x+2,y-2,x+n*.6,y,x+2,y+2,x,y+n*1.5,x-2,y+2,x-n*.7,y,x-2,y-2],40,255,ink)
 s.stud(x,y,3.4,'8249de')
def front(s,m):
 f,l=s.f,s.l
 f(violet,'73 -35 107 -32 122 -29 121 23 186 91 136 73 99 36 77 15 73 -35',32)
 l('c2bcfa',4,'110 -29 112 26 177 82' if m else '107 -26 107 22 165 70')
 l('fff2bd',1.4,'106 -24 104 28 157 68' if m else '99 -25 98 24 156 63')
 l('1d1337',2,'82 -6 107 50 161 73')
 l('cca862',1,'83 -5 109 50 163 76')
def paint17(s,m):
 f,l,p=s.f,s.l,s.p
 if m:
  f(violet,'168 9 196 -7 223 -32 218 21 187 74 182 39 168 9',25)
  l('c6afff',3,'217 -19 203 27 184 70');l('f2d489',1,'212 -13 204 10 192 33')
  f(violet,'20 50 86 33 113 34 142 65 179 83 104 98 53 71',20,255,ink)
  f('26224b 433b7b 252049','25 51 104 63 173 83 123 97 55 72',10)
  f('d2beea 756bbd c2b8ff','19 50 70 42 116 67 69 55 19 50',8)
  l('efca7a',1.5,'26 52 111 86 171 84')
  f(violet,'66 74 97 89 104 88 89 115 88 153 56 129 43 136',5,230)
  f('8274bd 302259 1d163b','101 106 112 92 173 87 134 122 112 132',26)
  l('d9c8fc',2,'103 114 140 98 166 96')
  f(violet,'120 157 159 126 192 103 177 154 166 176 146 167 120 157',41)
  l('c2b5ff',2,'151 168 171 150 188 110')
  f('36214e 58368d 26153f','122 156 148 168 169 172 166 181 164 184 140 182 122 156',12,255,nav)
  l('e9cb8e',1,'124 158 145 167 166 174')
  l(nav,1.8,'101 107 135 88 173 88')
  orbit(s,131,80,13)
 else:
  f(violet,'155 5 181 -13 209 -23 201 17 178 61 186 27 155 5',20)
  l('c8b0fe',3,'206 -18 202 1 178 58');l('dbb876',.9,'199 -12 197 6 185 26')
  f(violet,'37 48 75 30 120 33 133 57 174 74 118 91 37 48',12,255,nav)
  f('201b43 564693 271942','39 48 101 54 168 75 117 92 39 48',16)
  l('f7d687',1.6,'41 49 127 90 168 75')
  f('e5d8ff 7154a2 b5a2f3','39 48 79 36 117 58 84 51 39 48')
  f(violet,'74 66 85 76 106 78 99 104 99 146 69 129 61 129',18,227)
  f('63549b 342369 907cbc 201635','110 85 149 93 186 74 180 93 149 123 126 113 109 104',44,255,nav)
  l('cab6f3',2.4,'110 88 142 104 180 84')
  l('cead6e',1,'111 94 151 108 173 94')
  f(violet,'120 126 135 136 155 128 137 151 116 166',20)
  orbit(s,136,76,12)
 for x,y,r in [(64,49,1.25),(82,56,1.6),(93,49,1),(111,62,1.8)]:
  s.p(bone,[x-r*2,y,x-.4,y-.7,x,y-r*2.8,x+.5,y-.4,x+2*r,y,x+.6,y+.4,x,y+2*r,x-.6,y+.4])
 l('e9c587',.5,'64 49 77 57 82 56 85 56 93 49 104 60 111 62')
 # voluminous piped sleeve
 l('281445',2,'62 77 60 99 48 126' if m else '73 74 78 108 65 126')
 f('483069 76529e 39205f','67 79 74 115 55 130 76 122 88 89' if m else '77 74 96 112 72 126 86 127 98 84',23)
 # glove cuff above foreground staff
 l('eedca8',1.5,'39 145 60 135 88 151' if m else '66 139 88 140 104 144')
 l('9b88cb',3,'40 151 59 141 77 151' if m else '65 144 84 144 102 149')
bark='331e29 78422b ae6742 623324 302232'
def fang(s,x,y,w,h,lean):
 s.f('b17852 fff6ce ebcd93 6a4433',[x-w,y,x-w,y+h*.65,x+lean,y+h,x+w+lean*.4,y+h*.63,x+w,y],10,255,'392433')
 s.line('4d2720',3,[x-w-1,y+2,x+w+1,y+1]);s.line('e4b66a',.9,[x-w-1,y,x+w+1,y-1])
def paint21(s,m):
 f,l,p=s.f,s.l,s.p
 # dyed hide panel, slotted belt, bone toggles and sheathed claws
 if m:
  f('103d3b 197368 183b36','94 91 112 75 132 59 142 103 165 182 130 163 117 129 104 114 94 91',10,255,ink)
  f(bark,'133 63 143 94 164 102 197 116 210 135 187 128 162 116 136 106 119 91',34,255,ink)
  l('d8ac72',1,'128 91 157 110 203 128')
  f('1f3e39 468170 253a33','205 71 214 87 228 183 210 169 204 140',7)
  p(bark,'8 139 53 122 118 165 112 181 66 183 28 171',23,255,ink)
  l('efc08e',1.6,'32 168 46 156 58 129')
  l('e6a364',1,'50 180 68 165 76 142')
  x,y=98,82
 else:
  f('102f2d 206e59 132c2a','104 93 115 82 134 73 126 114 133 149 120 137 104 136',15,255,ink)
  f(bark,'140 60 154 85 185 88 197 95 197 112 181 103 152 93 130 90 119 82',39,255,ink)
  l('ebb374',1.1,'133 80 165 97 195 105')
  f('153c36 42967c 164234','195 61 201 73 212 116 201 132 198 141',18)
  p(bark,'9 103 41 107 76 142 63 152 31 140 12 128',30,255,ink)
  l('dba16d',1.6,'18 134 25 112 44 106')
  l('ffd18e',1,'37 145 43 124 61 121')
  x,y=115,79
 if m:
  l('d1a36c',1.5,'11 141 47 126 54 125 84 148 115 165')
  p('473122 ce9154 5c382b','169 99 202 112 198 133 170 119',12,255,ink)
  s.line(bone,1.3,'183 107 198 113 192 126 178 120 183 107')
 else:
  f('6d4835 b57a42','165 82 181 81 184 91 188 105 178 107',45,255,ink)
  s.line(bone,1.3,'166 89 179 94 175 102 164 97 166 89')
 # wind-swept russet ruff with lighter crest
 f('7c3829 cc8050 f0be80',[x-40,y-42,x-8,y-25,x+27,y-35,x+23,y,x+4,y+16,x+8,y+4,x+8,y+3,x-12,y+24,x-32,y+22,x-24,y+15,x-20,y+5,x-33,y+15,x-50,y+11,x-42,y+4,x-40,y-6,x-54,y+2,x-60,y+1],260)
 f('fff4d4 df9454 8a472f',[x-27,y-46,x-36,y-22,x-49,y-14,x-39,y-14,x-30,y-20,x-37,y-4,x-47,y+1,x-18,y-6,x-10,y-36,x-7,y-13,x-25,y+6,x-3,y-7,x+2,y-25,x+14,y-39,x+19,y-46,x+10,y-40,x+6,y-48,x-4,y-40,x-14,y-52,x-20,y-44,x-27,y-46],60)
 f('fff4de ffdfa1 e0a66d',[x-14,y-52,x-22,y-33,x-36,y-24,x-22,y-27,x-12,y-42,x-14,y-30,x-22,y-17,x-9,y-27,x-6,y-43,x-3,y-24,x-11,y-6,x+4,y-23,x+7,y-40,x+10,y-24,x+9,y-18,x+22,y-34,x+8,y-55,x-1,y-48,x-14,y-52],77)
 p(bark,[x-21,y-4,x+8,y-21,x+25,y-3,x+10,y+15,x-9,y+10],19,255,ink)
 s.stud(x+4,y-1,9,'b6844e');s.stud(x+4,y-1,6.9,'165149')
 l('9acaa1',1,[x-1,y-2,x+2,y-7,x+9,y-1])
 for n in range(3):fang(s,x-11+12*n,y+5+3*n,5,20+9*n,-9+7*n)
 for n in range(2):fang(s,156+11*n if m else 147+11*n,112+6*n if m else 94+5*n,3.6,17-3*n,-4)
 for n in range(3):
  x0=48+10*n if m else 32+8*n;y0=136+7*n if m else 114+8*n
  l('4a211c',4,[x0,y0,x0-4,y0+12,x0-12,y0+18]);l('efc193',1.7,[x0,y0,x0-4,y0+11,x0-12,y0+18])
  s.stud(x0,y0,2,'c58d51')
obsidian='191126 483355 8265a0 392240 0e0d1f'
def paint23(s,m):
 f,l,p=s.f,s.l,s.p
 # layered cowl with a folded velvet facing
 if m:
  f('160e23 402742 24162f 0d0917','67 48 115 61 161 43 186 43 210 18 235 50 233 79 207 60 161 79 129 65 89 80',25,255,'0d0a18')
  f('845980 523254 23142f','74 40 119 72 191 46 147 84 74 40',40)
  f('0d0c19 32243e 674578','111 28 151 45 207 18 176 49 142 48 119 43 111 28',20)
  l('aa76ac',1.5,'76 41 120 66 176 54')
  # cuirass and hooked floating rib plates
  f(obsidian,'119 82 163 79 181 73 216 65 234 78 219 121 206 164 162 184 122 150',23,255,ink)
  f('100c22 26192b 0a0b1e','121 82 153 93 164 121 184 77 202 74 169 112 160 178 139 121 121 82',14)
  for y in [88,113,139]:
   f('120e22 664677 362443',[116,y,148,y+2,160,y+28,137,y+13,111,y+22],22,255,'0f091e')
   l('b891c7',1,[118,y+1,141,y+3,155,y+22])
   f('261333 795895 231832',[165,y+27,192,y-15,227-(y-88)*.18,y-12,225-(y-88)*.22,y+5,207-(y-88)*.12,y+14,214-(y-88)*.2,y-6,165,y+27],16,255,ink)
   l('b192be',1.1,[170,y+20,193,y-10,223-(y-88)*.18,y-11])
  f(obsidian,'66 63 88 45 114 83 104 119 76 136 87 110 66 99',22,255,ink)
  f('9967af 321d48','70 69 91 59 109 85 85 71 70 69')
  l('a17dba',1,'72 92 95 87 106 105')
  x,y=162,116
 else:
  f('150f26 492440 281837','93 25 141 21 178 46 189 56 204 43 195 76 158 60 127 30 100 34',20)
  l('ae79ae',1.4,'96 29 124 26 153 47 177 65 195 54')
  f(obsidian,'141 89 161 62 193 63 209 50 218 67 213 104 183 119 164 98 136 97',23,255,nav)
  f('120c1e 231730 110e20','142 89 161 90 181 101 189 83 214 67 202 97 186 119 175 139 138 99',10)
  f('ba92ba 553563 271934','149 84 184 72 215 66 203 68 183 92 168 83 149 84',20)
  for y in [112,128,144]:
   f(obsidian,[140,y,160,y+11,186,y+6,203,y-4,204,y-13,208,y,187,y+18,155,y+10,140,y],17,255,ink)
   l('bc90c4',.8,[144,y+3,172,y+10,186,y+8,202,y-2,204,y-9])
  f(obsidian,'84 112 109 137 121 139 116 162 92 172 97 153 84 112',21,255,ink)
  l('c8a4de',1,'86 116 99 139 118 140')
  p('2e1b38 64457a 211433','170 117 182 125 196 115 190 131 184 138 174 133',14)
  x,y=182,104
 # sharpened, open crescent enclosing the cool light of a crystal
 f('161026 805883 efcef3 653b86 191027',[x-23,y-19,x-23,y+12,x,y+28,x+26,y+5,x+24,y-24,x+15,y+4,x,y+10,x-16,y+5,x-23,y-19],18,255,'110926')
 p('150d26 0b1124',[x-8,y-4,x,y-19,x+8,y-6,x,y+22],8)
 p('1caeac efffff 33d8f3',[x-4,y-4,x,y-15,x+3,y-5,x,y+13],14)
 l('daf9ff',.7,[x,y+17,x+13,y+8,x+21,y-5])
def paint26(s,m):
 f,l,p=s.f,s.l,s.p
 # winged overlapping lames with turned underedges in place of the original white stack
 x,y,w,h=(38,5,84,147) if m else (65,14,57,119)
 def q(path):return [float(z)*(w/84 if not i%2 else h/147)+(x if not i%2 else y) for i,z in enumerate(path.split())]
 f('3d5780 7397c0 244169',q('9 47 32 -9 50 8 83 43 84 101 71 135 32 147 2 120 9 47'),35,255,nav)
 for d in (62,33,4):
  def v(path):return q(' '.join(str(float(z)+(d if i%2 else 0)) for i,z in enumerate(path.split())))
  f('455784 b9d6f7 fcffff c8e1f3 657fac 2c3f66',v('4 44 17 2 38 0 61 7 77 54 55 31 41 33 12 50 11 72 5 63 4 44'),26,255,'324569')
  f('455378 9ebddb 3c5a82',v('10 62 21 29 41 26 57 27 76 53 52 37 45 42 22 55 18 76'),24,255,'233653')
  f('fbffff c4e6fe 718eb8',v('6 39 20 8 37 5 20 21 14 43 11 49 6 39'),65)
  l('ffffff',1.25,v('13 57 41 8 68 44'))
  l('2b3d5a',1,v('39 3 59 17 69 37'))
 if m:
  f(moon,'120 71 161 86 182 73 203 69 228 55 248 111 209 136 193 119 116 153 133 103 120 71',30,255,nav)
  f('264576 7896c0 304d7c','123 81 157 106 192 110 222 86 232 65 222 99 194 133 169 116 121 132',10,255,nav)
  f('fffffe b7d1f9 5c77a6','122 70 171 84 191 110 158 95 132 98',12)
  f('f7fdff 98bee7','229 67 217 96 194 109 220 83 229 67')
  l('efffff',2,'124 134 148 119 193 131 212 113 228 79')
  f('fbffff aec9ea 405e8a','115 157 166 124 193 135 165 138 123 172',12,255,nav)
  x,y=192,103
 else:
  f(moon,'119 73 146 87 170 81 193 64 203 54 210 98 196 128 177 119 114 135 127 96 119 73',33,255,nav)
  f('294673 94b5d6 38577f','125 85 154 101 172 103 194 87 206 72 200 95 174 122 151 109 120 121',22,255,nav)
  f('ffffff d7f2ff 5d83b3','120 72 148 77 171 103 142 91 124 94',26)
  l('ffffff',1.5,'117 124 159 110 174 123 198 101 206 79')
  f('fbffff a9c7f2 395478','115 135 141 112 172 126 168 143 182 156 160 132 115 135',22,255,nav)
  x,y=171,98
 if m:
  f('283860 446797 dbf8ff','129 84 154 92 184 104 166 118 124 117 138 112 151 107',30)
  l('f3fcff',1.3,'125 117 139 113 154 107 169 105 182 106')
  l('395084',1.1,'235 28 243 58 245 75')
 else:
  f('33426d 719ac5 daeeff','125 90 153 94 168 100 149 107 123 115 128 105 140 102',25)
  l('efffff',1.3,'122 115 145 103 167 100')
 # split lance crest chased into the ridge of the breastplate
 p('3a4e7c accef4 365880',[x,y-30,x+6,y-9,x+18,y-18,x+11,y,x,y+30,x-11,y,x-20,y-13,x-6,y-9],18,255,nav)
 p('faffff 668ecd',[x,y-26,x+4,y,x,y+26,x-4,y],4)
 p('2f487c 5cb8ed 181e42',[x,y-12,x+4,y-2,x,y+10,x-4,y-2],6,255,nav)
 l('fcffff',1,[x-2,y-5,x+1,y-8,x+1,y])
 for a,b in ([(128,66),(210,58)] if m else [(137,66),(187,53)]):
  s.stud(a,b,7,'ad8a59');s.stud(a,b,4.5,'79243a')
def paint27(s,m):
 f,l,p=s.f,s.l,s.p
 # Velvet and damask sewn on a bias. Closed high neck on M, open asymmetric yoke on F.
 x,y=(177,70) if m else (178,88)
 cloth='241324 642257 b04975 78295f 27142e'
 plum='140f21 46214c 802e63 331834 190e28'
 if m:
  f(plum,'39 43 100 20 176 58 210 45 260 29 256 65 279 111 197 73 173 99 76 124 39 151 54 76 39 43',28)
  f(cloth,'37 46 102 16 175 64 104 37 55 64 47 56 37 46',24)
 else:
  f(plum,'42 25 84 4 169 79 187 99 234 19 249 70 253 98 221 130 179 100 63 141 32 140 48 92 42 25',27)
  f(cloth,'43 30 69 -4 161 73 97 37 55 59 50 37 43 30',17)
 if m:
  f('27152c 491c47 311939','152 46 167 54 201 48 178 62 192 78 161 74 152 46')
  f('2b192f 481f41 201125','38 89 56 92 100 87 63 119 30 137',30)
 else:
  f('32132e 51214e 24142d','34 65 65 86 99 88 36 134 30 121 49 97 34 65',30)
 f('26142c 441a41','229 80 258 76 271 82 273 98 275 104 253 96 229 80' if m else '211 97 241 103 254 89 254 103 250 115 228 106 211 97')
 # inverted satin folds and floating edge at the far shoulder
 f('6a3158 af527c 491a40',[x+6,y-4,x+65,y-61,x+75,y-38,x+49,y-39,x+6,y-4],39)
 f('471c48 8f3c69 301536',[x+11,y+3,x+41,y-5,x+82,y+19,x+57,y+12,x+11,y+3],68)
 l('f7c179',1.4,[x,y,x+46,y+4,x+74,y+17])
 f(cloth,[x-7,y+6,x-49,y+23,69,187,92,180,x-7,y+6],49)
 f('2b1834 4d2654 20112e',[x-4,y+9,x-67,y+87,115,188,139,148,x-4,y+9],25)
 f('d28d58 f8d38f 9b4f41',[x-11,y+9,128,142,82,188,90,179,x-11,y+9],18)
 # full scalloped crescent facing
 f('140e21 411c40 77315a',[37,y-19,99,y+28,x-3,y-6,106,y+55,32,y+62,39,y+36,37,y-19],38,255,ink)
 f('59204b b34b73 812550 391337',[34,y+21,78,y+30,x-6,y+1,93,y+48,34,y+51],36)
 l('f2ba71',2.5,[34,y+50,111,y+43,x-6,y+1])
 l('e9ba92',.85,[34,y+41,88,y+42,x-6,y+1])
 # gold crescent and moving string of pearls
 a,b=91,y-12
 f('b65f40 fff1b9 eaa049',[a+5,b-18,a-24,b-3,a-4,b+15,a+7,b+22,a+21,b+9,a+5,b+13,a-1,b+1,a-5,b-10,a+5,b-18],25,255,'482137')
 p('fff6bd e4a360',[a+12,b-14,a+14,b-4,a+21,b,a+14,b+1,a+11,b+10,a+9,b+1,a+4,b,a+10,b-4],68)
 l('c78059',1,[a+12,b+12,138,y+18,x,y-6])
 for j in range(6):
  z=(j+1)/7;s.stud(103+74*z,y+30*z*(1-z)-6*z*z,1.2 if j!=2 else 2.5,'ffe5c4')
 # asymmetric hanging garnet
 p('723337 ffe288 9a513b',[x,y-22,x+18,y,x,y+28,x-18,y],17,255,ink)
 p('460e31 c92956 ff4c6c 8d1240',[x,y-16,x+13,y,x,y+21,x-13,y],40,255,ink)
 p('6a093b e71650',[x-7,y+1,x,y-10,x+6,y,x,y+13],6)
 p('fff8d8',[x-5,y-9,x-4,y-4,x+2,y-3,x-4,y-2,x-6,y+3,x-7,y-2,x-10,y-3,x-7,y-4])
 l(gold,1.4,[x,y+24,x-1,y+34,x-5,y+40])
 s.stud(x-5,y+42,3.6,'d25277')
# Battle clothes use the original body sprite, including each whole-pose drawing.
combatRamps={
 '04':'1f122a 773a22 c26225 f7a237 fff0bd',
 '08':'101328 193077 3872da abcdfd fffffd',
 '16':'231428 58362b a76431 f3c067 fffad1',
 '17':'110c20 311947 7047a5 b790dd f1f1ff',
 '19':'1c1521 612637 a06621 efb947 fff6c8',
 '21':'1b1222 482527 8b4630 e8a05c fff5c7',
 '23':'090717 2d183a 754f8d d2b4e7 f7f7ff',
 '25':'101325 203056 366e8e b6d8ea fcfdff',
 '26':'101126 1c3254 425b8c 86aed8 f7ffff',
 '27':'100923 431735 8c305d dc6c82 fce2c5'}
@functools.lru_cache(None)
def smallLut(c):
 cs=list(map(rgb,combatRamps[c].split()))
 def apply(r,g,b):
  y=.3*r+.53*g+.17*b
  if y<.065 or (r>g+.065 and g>b and g>.74 and b>.63 and c not in ('16','19','21')):return r,g,b
  if c in ('08','17','25','26','27','23') and (r>b+.12 or g>b+.07):return r,g,b
  if c in ('16','19','04','21') and (g>=r or b>=g or g<r*.5):return r,g,b
  if c=='21' and g>r:return r,g,b
  z=min(1,y*(1.09 if c in ('16','17','23','27') else 1.01))
  amt=.78 if c not in ('25','26') else .58
  return tuple(x*(1-amt)+amt*v/255 for x,v in zip([r,g,b],ramp(cs,z)))
 return ImageFilter.Color3DLUT.generate(21,apply)
def battle(im,i,n):
 c=i[:2];m=i[-1]=='M';s=Studio(im,True);f,l,p=s.f,s.l,s.p
 s.dst=s.dst.filter(smallLut(c))
 # Use the silhouette's own material boundaries as a narrow bevel, including foreshortened poses
 v=s.dst.convert('L');light=ImageChops.subtract(v,ImageChops.offset(v,1,1))
 highlight='ffdb83' if c in ('16','19') else 'e1ecff' if c in ('08','23','26','25') else 'ffcda6'
 s.dst=Image.composite(Image.new('RGB',s.dst.size,rgb(highlight)),s.dst,light.point(lambda x:min(67,x*.68)))
 if c=='04' and n==(6 if m else 7):
  l('241c32',7,'20 94 71 60 88 17' if m else '16 81 59 46 72 25')
  l('ffc469',1.5,'25 94 74 60 91 20' if m else '19 85 62 46 75 25')
 if c=='08' and n==8:
  p(moon,'12 32 46 39 64 62 75 27 78 44 65 73 42 51 14 49',35,216,nav)
  s.line(ice,2,'17 40 45 44 62 65 75 35')
 if c=='16' and n==12:
  f('eab469 fdd38c 996542','15 39 40 6 76 19 45 20 15 39',28,210)
  l('482733',4,'11 47 51 37 89 47');l(bone,1.6,'13 45 53 36 87 45')
 if c=='17' and n==8:
  f(violet,'14 21 53 37 89 30 61 63 31 54',30,233,ink)
  l('debe81',2,'13 25 57 52 84 31')
  s.stud(53,40,7,'e8c379');s.stud(53,40,4.5,'7833ae')
 if c=='19' and n==9:
  f('fff8df f3b43f 8c452d','35 18 49 21 59 71 39 56 35 18',10,255,ink);s.stud(45,51,5,'c23634')
 if c=='21' and n==(11 if m else 12):
  for x in [30,42,54]:fang(s,x,40+.23*(x-30),5,17,0)
 if c=='23' and n==(12 if m else 14):
  f('301a4a c18cde 421b4d','23 43 33 63 60 67 78 55 84 31 75 62 60 74 28 69 23 43',22)
  p('77ffff','55 56 60 49 64 56 60 68')
 if c=='25' and n==(10 if m else 7):
  l('142346',6,'67 23 64 62 36 81' if m else '79 27 72 54 47 82')
  l('b0f3f2',2,'69 23 66 62 38 82' if m else '81 27 74 54 49 82')
 if c=='26' and n==(6 if m else 8):
  p(moon,'21 41 38 48 43 34 50 48 73 39 45 65',55,255,nav)
  s.stud(45,49,4.2,'3e598d')
 if c=='27' and n==(8 if m else 9):
  f('f0a354 fff4b5','25 24 16 43 36 46 23 62 18 45 17 32 25 24',20)
  l('eeb767',1.8,'31 48 39 56 50 51')
 return s.finish()
