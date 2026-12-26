from task059_plan import *
from task059_flow import guides
first=['MH14','MH19','MH33','MH37','FH27','FH43']
def portrait(n,rgb0=(255,255,255),face=7,beard=0,job='',preview=False):
 g=n[0];i=int(n[2:]);ks=spec(n)[0];nf,nb=rows[ref('H',i)]['frontBack'][0 if g=='M' else 2:][:2]
 seq0=parts(g,i,face,beard)
 seq0[0]=(ks[-1] if nb else None,'hair')
 if nf<3:seq0[-1]=(None,None)
 if job in ('Archer','Mage'):
  c=rows['S1:44426' if g=='M' else 'S1:44428'][g]
  seq0=seq0[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+seq0[2 if g=='M' else 4:]
 seq0.insert(-9 if __name__=="__main__" and pilot else -8,(ks[nf],'hair'))
 colors.update(hair=rgb0+(255,),eye=(70,185,195,255))
 im=Image.new('RGBA',(1300,1300))
 for k,z in seq0:
  if not k:continue
  tile=Image.open(out/idfile(k)).resize(im.size,Image.Resampling.LANCZOS) if preview and k in selected(n) else cached(k)
  im.alpha_composite(tint(tile,z))
 return im
def make(n):
 design={}
 for k,j in selected(n).items():
  if len(textures)>4:textures.clear()
  im=get(k)[0]
  if j=='Q':result=small.hairpaint(im)
  else:
   paths=guides[int(n[2:])][j]
   result=Image.blend(draw(im,[],j==4,'A',[]),draw(im,paths,j==4,'A',[]),.4)
  assert alpha(result).tobytes()==alpha(im).tobytes()
  storepng(out/idfile(k),result);design[k]=digest(out/idfile(k))
 bind(rep/(n+'.json'),design)
if __name__=='__main__':
 init(parent/'package');pilot=sys.argv[1]=='first';cases=first if pilot else names
 plan=read(rep/'plan.json');assert plan['parent']==P
 design={}
 for n in cases:
  p=rep/(n+'.json')
  if not p.exists():make(n)
  rec=read(p);assert rec.keys()==selected(n).keys()
  for k,h in rec.items():assert digest(out/idfile(k))==h
  design.update(rec)
 if pilot:
  sheet=Image.new('RGB',(6*286,3*300))
  for j,n in enumerate(first):
   for r in range(3):
    im=portrait(n,(80,56,97) if r==2 else (255,255,255),preview=r>0)
    sheet.paste(flat(im.crop((245,145,925,858))).resize((286,300)),(j*286,r*300))
  storepng(out/'first.png',sheet)
  stage('first preview pending inspection',first,'art.py all',[out/'first.png',*[rep/(n+'.json') for n in first]])
 else:
  assert design.keys()==plan['mapping'].keys()
  bind(out/'allow.json',dict(**plan,design=design,colorCorrection=digest(here/'task058_color.py'),guides=digest(here/'task059_flow.py')))
  stage('art and allowlist ready',names,'build.py',[out/'allow.json'])


