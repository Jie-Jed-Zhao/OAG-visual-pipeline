from task060_study import *
R=root/'reports/task061'
O=root/'artifacts/task061'
P=O/'review'
N=['FH13','FH36','MH19','FH30','FH32']
def check():
 verify60()
 meta=read(rep/'summary.json')
 assert meta['source']==F
 verify(root,meta['SHA256'])
 for f in R.glob('*.json'):
  z=read(f)
  if 'outputs' in z:verify(root,z['outputs'])
 print('inputs and saved evidence verified')
def hashes(files):return {p.relative_to(root).as_posix():digest(p) for p in files}
def setup():
 for p in (R,O,P):p.mkdir(exist_ok=True)
 check()
 put(R/'source.json',dict(candidate=F,baseline='CP016',parent='058 r3',prior=digest(rep/'summary.json'),frame=box,controls='360 x 360, multiply by two for cached pixels',order=N,mode='offline only',resume='Run .venv/Scripts/python.exe -B scripts/task061_draw.py check then run same script with missing IDs in order. Finish with scripts/task061_review.py. Masks are RGBA alpha plus delta masks. Review pending, no native integration.'))
def bend(im,pts):
 def sample(x,y):
  u,v=x/2,y/2
  for cx,cy,a,b,dx,dy in pts:
   t=max(0,1-((x/2-cx)/a)**2-((y/2-cy)/b)**2)**2
   u-=dx*t;v-=dy*t
  return u*2,v*2
 mesh=[((x,y,x+8,y+8),sum((sample(i,j) for i,j in [(x,y),(x,y+8),(x+8,y+8),(x+8,y)]),())) for y in range(0,720,8) for x in range(0,720,8)]
 return im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
fields61={
'FH13':[(176,90,148,45,4,6),(95,170,30,94,6,-1),(267,169,24,103,-3,1)],
'FH36':[(182,89,135,44,7,7),(111,180,48,95,-7,-5),(251,178,38,86,-5,0)],
'MH19':[(173,79,145,65,9,12),(93,163,53,73,17,-4),(263,111,53,65,-7,8)],
'FH30':[(174,94,145,48,5,6),(101,191,50,109,6,-1)],
'FH32':[(176,92,105,46,6,11),(91,179,45,90,9,-3)]}
def stage(n):
 b=variant(n,recommend[n],n=='FH13','E' if n in N[:3] else 'C' if n=='FH30' else 'A')
 b={s:b.get(s,layers(n)[s][1]) for s in 'RFSH'}
 c={s:bend(im,fields61[n]) if s=='R' or n not in ['FH36','FH32'] else im for s,im in b.items()}
 if n=='MH19':pin(c,b)
 return b,c
def pin(d,b):
 m=Image.new('L',(720,720));pen=ImageDraw.Draw(m)
 pen.polygon([(226,321),(267,295),(324,280),(476,296),(476,470),(222,470)],255)
 m=m.filter(ImageFilter.GaussianBlur(5))
 for s in 'FS':d[s]=Image.composite(b[s],d[s],m)
 d['H']=bend(d['H'],[(255,150,54,26,0,-4)])
# Quadratic chains, in portrait coordinates. Cel layers are clipped to the hand drawn contour.
ink='#252036'
def path(p,k=6):
 x,y,*q=p;res=[(round(k*x),round(k*y))]
 assert len(q)%4==0,p
 for a,b,u,v in zip(*[iter(q)]*4):
  for j in range(1,29):
   t=j/28;r=1-t
   res.append((round(k*(r*r*x+2*t*r*a+t*t*u)),round(k*(r*r*y+2*t*r*b+t*t*v))))
  x,y=u,v
 return res
def paint(edge,base,facets,lines=()):
 im=Image.new('RGBA',(2160,2160));dr=ImageDraw.Draw(im)
 border=path(edge);dr.polygon(border,base);m=alpha(im)
 for color,p in facets:dr.polygon(path(p),color)
 for color,w,p in lines:dr.line(path(p),color,round(w*6),joint='curve')
 im.putalpha(m);dr.line(border+[border[0]],ink,6,joint='curve')
 return im.resize((720,720),Image.Resampling.LANCZOS)
def bob():
 return paint([158,102,120,96,104,137,85,181,102,226,107,235,103,246,110,241,110,230,116,246,130,251,126,244,124,237,133,252,145,255,140,240,141,231,168,241,208,257,216,258,209,270,233,264,240,242,245,252,235,272,260,247,254,194,253,115,158,102],
 '#a09ab8',[
 ('#766e91',[103,173,111,227,142,217,204,246,254,192,246,300,111,260,89,243,103,173]),
 ('#d3ceeb',[155,97,103,85,92,177,98,215,108,221,100,206,104,182,104,213,116,219,110,200,117,171,112,198,133,208,175,161,155,104]),
 ('#efebfc',[150,107,111,107,99,171,106,150,118,138,109,150,106,177,128,133,148,132,161,121,150,107]),
 ('#bbb5d4',[105,169,94,200,106,228,100,203,105,169]),
 ('#49425f',[114,197,112,232,137,239,116,226,114,197]),
 ('#554e70',[118,210,132,245,158,248,132,210,118,210]),
 ('#f9f6ff',[134,115,119,121,111,142,122,125,134,115]),
 ('#8882a3',[133,107,149,110,155,140,153,116,133,107])],
 [('#585270',.8,[124,120,89,151,104,211]),('#5e5679',.8,[118,155,98,205,127,239]),('#413958',.8,[108,190,105,217,111,226]),('#ece7ff',1.1,[111,144,103,160,103,177])])
def gather():
 return paint([191,99,139,97,117,136,100,164,107,202,110,216,118,229,120,238,115,252,120,251,125,238,126,253,114,279,106,302,111,360,188,360,238,360,239,306,244,271,241,280,238,283,240,256,251,228,268,169,252,131,240,102,191,99],
 '#ada6c5',[
 ('#746d8e',[103,170,123,227,164,234,220,245,260,173,250,285,242,360,145,360,102,360,123,239,103,170]),
 ('#dad5ef',[108,192,104,82,197,88,267,95,261,197,212,110,154,160,120,184,122,222,117,211,115,186,111,196,114,212,107,200,108,192]),
 ('#f6f2ff',[181,102,122,105,107,178,119,145,146,130,134,143,127,162,148,126,181,102]),
 ('#b4aecf',[178,103,128,117,116,181,132,126,178,103]),
 ('#8b85a5',[180,101,196,101,216,116,194,107,190,108,197,111,201,119,190,111,180,101]),
 ('#57506d',[104,194,117,226,138,232,128,240,106,235,114,220,104,194]),
 ('#c8c1dc',[126,234,118,268,109,284,107,315,110,355,115,294,121,284,128,263,126,234]),
 ('#4c4664',[129,232,135,262,117,302,144,273,146,236,135,236,129,232])],
 [('#787294',.9,[149,116,104,150,114,204]),('#f6f4ff',1.2,[131,133,114,156,115,185]),('#59516c',.9,[110,166,105,209,130,230]),('#4d465e',1,[163,109,182,98,206,110]),('#534e6c',.8,[174,100,193,104,202,118]),('#39334c',.7,[125,239,130,251,112,296])])
def sweep(d):
 # Keep the high crest, fold the lower fan back toward the tie. Tail remains behind armour.
 field=[(95,184,49,48,2,12),(140,140,64,41,-6,-5),(71,271,100,49,18,11)]
 for s in d:d[s]=bend(d[s],field)
 # New turn under the sweep, drawn behind the original side lock.
 wedge=paint([103,171,117,139,158,130,146,179,137,233,127,238,119,226,106,213,101,195,103,199,107,200,98,185,103,171],
 '#aaa4c4',[
 ('#d8d3eb',[101,170,133,135,150,140,113,167,112,194,109,187,109,181,104,184,104,191,100,182,101,170]),
 ('#6e6687',[103,187,113,212,132,215,134,224,136,237,124,236,116,226,108,205,103,187]),
 ('#504865',[111,206,122,222,145,222,140,235,122,229,115,219,111,206]),
 ('#efeaff',[110,166,123,146,150,140,122,153,110,176,108,174,110,166])],
 [('#544c6b',.8,[104,172,102,191,118,209]),('#c9c3df',1,[109,184,110,198,118,202])])
 r=d['R'].copy()
 ImageDraw.Draw(r).polygon([(0,238),(287,238),(254,420),(227,455),(0,430)],(0,0,0,0))
 ImageDraw.Draw(r).polygon([(242,345),(320,323),(302,435),(252,449)],'#a5a0ba')
 d['R']=Image.alpha_composite(r,wedge)
 # Add inked lines of tension, fading to points inside existing fan.
 f=d['F'];a=alpha(f)
 stroke=Image.new('RGBA',(2160,2160));dr=ImageDraw.Draw(stroke)
 for col,p in [
 ('#7f779e',[105,169,125,124,179,119,128,129,105,169]),
 ('#9e97b6',[105,181,120,147,155,138,124,151,105,181]),
 ('#59536f',[108,154,131,115,166,113,131,119,108,154]),
 ('#fffbff',[116,150,137,124,168,125,139,127,116,150])]:
  dr.polygon(path(p),col)
 stroke=stroke.resize(f.size,Image.Resampling.LANCZOS)
 stroke.putalpha(ImageChops.multiply(alpha(stroke),a))
 d['F']=Image.alpha_composite(f,stroke)
def transfer(n,d):
 if n=='FH30':
  for s in 'RF':d[s]=bend(d[s],[(104,268,41,53,5,-16)])
  right=paint([194,136,237,88,259,143,273,176,258,237,253,249,258,259,248,253,247,243,246,260,233,270,240,251,235,239,230,252,209,258,218,208,194,136],
  '#9891b0',[('#d4cfea',[210,130,271,97,267,198,253,182,253,164,256,203,243,224,233,179,210,130]),('#635d7e',[219,255,248,230,250,189,254,229,233,263,211,279,219,255]),('#ece8ff',[248,145,265,170,259,218,259,178,248,145])],[('#45405b',.9,[256,183,260,218,247,244])])
  ImageDraw.Draw(d['R']).rectangle((386,0,720,720),(0,0,0,0))
  d['R']=Image.alpha_composite(d['R'],right)
 else:
  d['R']=bend(d['R'],[(79,207,52,64,-7,11),(99,242,44,45,11,-14),(249,250,47,47,-6,-17),(275,207,29,39,8,6)])
  wing=paint([131,133,100,133,89,169,82,194,64,203,76,208,86,196,80,209,68,215,92,218,104,187,120,152,131,133],
  '#a39dbf',[('#dad5ef',[72,200,92,193,110,146,106,177,72,200]),('#7e779a',[73,215,97,201,102,177,106,204,73,215])],[('#eeeaff',1,[85,190,99,166,107,150])])
  d['R']=Image.alpha_composite(wing,d['R'])
def article(n):
 b,c=stage(n);d=c.copy()
 if n=='FH13':
  d['R']=bob()
  for s in 'FHS':d[s]=bend(c[s],[(256,252,28,31,-2,1),(243,268,27,43,3,-1)])
 if n=='FH36':d['R']=gather()
 if n=='MH19':
  sweep(d);h=d['H'];pin(d,b);d['H']=h
 if n in N[3:]:transfer(n,d)
 folder=O/n;folder.mkdir(exist_ok=True)
 if n=='FH13':
  d['H'].putalpha(ImageChops.darker(alpha(d['H']),ImageChops.lighter(alpha(d['F']),alpha(d['R'])).filter(ImageFilter.MaxFilter(3))))
 if n in ('FH13','FH36'):
  under=Image.new('RGBA',(720,720))
  poly=[(273,455),(315,454),(313,508),(280,487)] if n=='FH13' else [(461,518),(496,518),(494,580),(459,580)]
  ImageDraw.Draw(under).polygon(poly,'#696380')
  d['R']=Image.alpha_composite(under,d['R'])
 imgs=[]
 for code,state in zip('ABCD',[{},b,c,d]):
  for s,im in state.items():
   im.save(folder/(code+s+'.png'))
   if code=='D':ImageChops.difference(alpha(im),alpha(layers(n)[s][1])).save(folder/('delta'+s+'.png'))
  imgs.append(compose(n,white,replace=state))
 im=Image.new('RGB',(1440,360),'#465974')
 for j,t in enumerate(imgs):
  t=t.resize((360,360),Image.Resampling.LANCZOS);im.paste(t,(360*j,0),t)
 im.save(O/(n+'.png'))
 put(R/(n+'.json'),dict(source=F,slots=keys(n),B=recommend[n],C=fields61[n],D='hand paths and local fields in scripts/task061_draw.py',outputs=hashes([*folder.glob('*.png'),O/(n+'.png')]),nextStep=N[N.index(n)+1:] or ['review'],status='experimental, inspect before selection'))
if __name__=='__main__':
 if 'setup' in sys.argv:setup()
 elif 'check' in sys.argv:check()
 for n in N:
  if n in sys.argv:article(n)
