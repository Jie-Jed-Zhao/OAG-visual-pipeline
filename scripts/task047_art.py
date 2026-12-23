"""Task047. Local coordinates on the Task036 face canvas and Task035 hair grid."""
from task047_plan import *
import task035_art as pen
import task030_paint as small
from task028_design import fill,line,empty,cut,ellipse
pairs={
'M4':[(237,201,34,11,14,3,1),(332,207,21,10,11,-2,1.17)],
'F4':[(223,227,34,18,18,4,1),(323,234,21,16,14,-3,1.2)],
'M7':[(239,200,36,16,13,11,1.14),(331,207,21,13,10,-8,1.29)],
'F7':[(224,224,37,21,17,11,1.15),(322,234,22,18,13,-7,1.28)],
'M9':[(238,203,35,14,14,9,1.05),(331,209,21,12,11,-6,1.18)],
'F9':[(225,226,36,20,19,10,1),(323,235,21,17,14,-5,1.19)]}
def expression(g,i,b,f):
 m=g=='M';ink='#291e31';rust='#864650'
 y=(151 if i==7 else 161 if i==9 else 169) if m else (172 if i==7 else 181);x=193 if m else 180
 rise={4:8,7:35,9:28}[i]
 for a,c,w,d in [(x,y,90 if m else 87,rise),(354 if m else 344,y+11,-35,-1+rise*.7)]:
  seq=[(a,c),(a+w*.3,c-6,a+w*.68,c+d*.32,a+w,c+d),(a+w*.97,c+d+6),(a+w*.57,c+d*.37+4,a+w*.22,c+3,a,c)]
  fill(f if i==9 else b,ink if i==9 else '#90899e',*seq)
  line(f,ink,1.45,*seq,seq[0])
 cx=290 if m else 278;cy=300 if m else 311
 if i==7:
  l=cx-(46 if m else 39);r=cx+(37 if m else 32)
  shape=[(l,cy-12),(l+20,cy-3,r-20,cy-2,r,cy-7),(r-5,cy+26,l+15,cy+24,l,cy-12)]
  fill(f,'#fff6e6',*shape);line(f,ink,2.6,*shape)
  line(f,rust,1,(l+6,cy-5),(l+26,cy+4,r-16,cy+4,r-4,cy-2))
  line(f,rust,1.5,(cx-9,cy+22),(cx+6,cy+21))
 else:
  d=4 if i==4 else 8
  line(f,ink,2.1,(cx-31,cy+d//2),(cx-13,cy-d,cx+8,cy+1,cx+22,cy))
  line(f,rust,1.35,(cx-10,cy+8),(cx+3,cy+8))
s=src('036_face')
exec(s[s.index('def face'):s.index(" if g=='M':")]+" expression(g,i,b,f)\n"+s[s.index(' for side,'):])
# Sweeps in 242px head space. Thinner paired accents ride each quadratic.
paths={
2:[(129,51,61,40,43,105),(131,53,75,49,58,104),(130,54,94,65,87,102),(137,57,154,75,170,95),(143,54,195,60,197,109),(62,99,47,150,87,201),(78,102,65,154,93,206),(95,101,74,155,98,196),(184,92,201,141,180,186)],
5:[(104,103,77,85,98,48),(117,97,95,64,133,31),(130,99,121,58,171,34),(147,104,140,65,201,39),(164,99,166,61,218,35),(182,101,187,69,222,34),(81,119,54,87,80,55),(66,124,46,99,65,73)],
7:[(151,67,84,54,64,132),(148,58,86,34,52,108),(142,55,93,28,66,65),(152,69,110,66,85,112),(158,63,186,83,165,168),(166,63,202,83,180,194),(178,66,217,99,190,172),(187,72,222,97,207,148),(61,113,50,147,85,186)],
21:[(138,51,76,53,68,148),(156,54,95,64,82,185),(174,66,113,91,82,204),(183,77,151,147,88,215),(184,77,176,148,121,185),(189,75,209,117,175,206),(72,74,51,38,69,14),(71,65,91,34,64,7)],
34:[(142,72,89,84,88,165),(132,72,118,98,95,151),(146,76,161,115,126,164),(153,79,171,105,148,151),(164,77,202,92,188,168),(110,70,28,22,25,164),(97,60,38,35,42,181),(97,59,59,76,48,228),(54,100,79,164,33,239)],
35:[(145,54,101,120,27,130),(133,63,89,129,49,144),(148,58,119,110,151,161),(155,59,155,131,167,160),(167,61,189,125,222,127),(101,101,62,152,25,158),(90,117,52,161,33,171),(92,122,69,170,78,210),(180,116,205,146,185,194)],
44:[(153,63,88,73,90,161),(168,64,106,80,103,174),(183,70,165,119,136,143),(188,82,205,123,161,164),(100,57,39,97,30,215),(94,71,44,128,51,231),(92,99,63,152,68,232)],
'B7':[(81,161,73,182,57,191),(85,177,82,194,63,199),(85,191,122,211,145,229),(91,197,118,223,140,238),(181,171,180,189,197,193),(185,190,171,208,155,234)],
'B8':[(78,161,73,179,61,189),(87,177,80,194,65,198),(94,188,99,211,88,218),(107,197,112,222,121,226),(127,202,125,221,142,239),(144,201,156,215,148,231),(169,189,176,210,165,222),(179,167,181,188,192,197)]}
def paint(tag,i,ks):
 g,t=tag
 if t=='F':return {k:a for k,a in zip(ks,face(g,i)) if k}
 key=('B' if t=='B' else g)+str(i)
 pen.locks[key]=paths[i if t=='H' else key]
 allpaths=pen.locks[key]
 result={}
 for j,k in enumerate(ks):
  if not k or (t=='H' and j not in (1,4)):continue
  split={34:5,35:5,44:4,21:6}.get(i,len(allpaths))
  pen.locks[key]=allpaths[split:] if j==4 else allpaths[:split]
  result[k]=pen.hair(get(k)[0],key,j>2)
 return result
def battlepaint(t,i):
 for u,k in dynamic(t,i).items():
  if roles[u]=='hair':yield k,small.hairpaint(get(k)[0])
  if roles[u]=='eye':yield k,small.face(get(k)[0],'2364')
if __name__=='__main__':
 switch(cp);palette()
 first='first' in sys.argv
 cells=[]
 for tag,i,ks in entries():
  if first and (tag,i) not in [('MF',7),('FF',4),('MH',5),('FH',34),('MB',8)]:continue
  g,t=tag;tiles=paint(tag,i,ks)
  if not first:
   for k,v in {**tiles,**dict(battlepaint(t,i))}.items():v.save(out/idfile(k))
  im=static(parts(g,i if t=='H' else (23 if g=='M' else 3),i if t=='F' else 1,i if t=='B' else 0),tiles)
  cells.append((tag+str(i),im.crop((306,194,854,742))))
  textures.clear()
 s=src('039_base');exec(s[s.index('def sheet'):s.index("if __name__",s.index('def sheet'))])
 sheet('first' if first else 'draft','047  /  local study',3 if first else 5,cells,320,320)


