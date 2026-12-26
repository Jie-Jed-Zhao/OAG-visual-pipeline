from task060_source import *
@lru_cache(5)
def layers(n):
 return {s:(t,Image.open(cache/((n+'_'+s if len(s)==1 else s.replace(':','_'))+'.png')).convert('RGBA')) for s,t in read(cache/(n+'.json'))}
def compose(n,hair=dark,skin=0,replace=None,omit=''):
 return render([(s,t,(replace or {}).get(s,im)) for s,(t,im) in layers(n).items() if len(s)>1 or s not in omit],hair,skin)
def sheet(items,w,cols,path,grid=False):
 pic=Image.new('RGB',(w*cols,w*math.ceil(len(items)/cols)),'#465974')
 for i,(label,im) in enumerate(items):
  x=i%cols*w;y=i//cols*w
  im=im.resize((w,w),Image.Resampling.LANCZOS);pic.paste(im,(x,y),im)
  d=ImageDraw.Draw(pic,'RGBA')
  if grid:
   for j in range(0,w,40):
    d.line((x+j,y,x+j,y+w),fill=(0,190,176,60));d.line((x,y+j,x+w,y+j),fill=(0,190,176,60))
    d.text((x+j,y+19),str(j),'white');d.text((x,y+j),str(j),'white')
  d.text((x+5,y+2),label,'yellow',ImageFont.load_default(15))
 pic.save(out/(path+'.png'))
def diagnose():
 sheet([(n,compose(n)) for n in B+['MH37','MH46','FH17']],360,4,'detail',True)
 sheet([(n+s,compose(n,white,omit=s)) for n in A for s in ('','R','FSH')],360,3,'shape',True)
if __name__=='__main__' and 'probe' in sys.argv:diagnose()

# All control points in half-size frame (origin 210,110 at 1300 px).
patches={
 'FH13':[[(125,170),(127,153),(135,140),(150,129),(153,133),(138,155),(130,167)]],
 'FH41':[[(122,174),(127,155),(136,140),(153,129),(158,136),(141,165),(126,178)]],
 'MH39':[[(133,158),(137,147),(148,140),(152,145),(144,154),(137,158)]],
 'MH06':[[(114,181),(124,174),(132,180),(135,194),(127,191),(119,188),(115,193)],[(239,157),(247,155),(256,171),(255,199),(249,208),(249,185),(245,169)]],
 'FH08':[[(126,168),(127,157),(131,148),(137,142),(145,137),(151,135),(153,149),(139,160)]]}
def correction(n):
 fg=layers(n)['F'][1];under=Image.new('RGBA',fg.size);d=ImageDraw.Draw(under)
 for pts in patches[n]:
  xy=[(x*2,y*2) for x,y in pts];d.polygon(xy,(165,159,186,255))
  if n=='FH08':d.line(xy[:6],(38,34,54,255),3)
  if n=='MH06':d.line(xy[3:],(50,44,68,255),2)
 if n in ('FH41','FH13','MH39'):
  ref0=alpha(under)
  d.polygon([(249,341),(265,298),(306,261),(273,302)],(184,178,203,255))
  under.putalpha(ref0)
 under=under.filter(ImageFilter.GaussianBlur(1.65 if n in ("FH13","FH41","MH39") else .65))
 return Image.alpha_composite(under,fg)
# local pull of outer contours, never warp the head or armour
fields={
 'FH13':[(83,193,57,128,14,0),(268,196,46,106,-8,-2),(190,84,104,40,0,5)],
 'MH19':[(76,164,76,72,17,-1),(154,85,120,58,0,12),(272,177,49,101,-9,-2)],
 'FH30':[(85,213,58,122,13,-4),(269,223,46,114,-10,-4),(181,87,98,46,0,6)],
 'FH32':[(62,197,65,95,30,0),(278,204,42,83,-13,0),(177,90,112,42,0,6)],
 'FH36':[(73,258,72,196,43,0),(268,238,43,121,-18,0),(161,87,110,45,0,9)]}
def warp(im,n,strength):
 def shift(x,y):
  dx=dy=0
  for u,v,w,h,a,b in fields[n]:
   g=math.exp(-((x*.5-u)/w)**2-((y*.5-v)/h)**2)
   if n in ('FH13','MH19','FH30') and a:
    g*=min(1,max(0,((119-x*.5) if a>0 else (x*.5-243))/25))
   dx+=a*g;dy+=b*g
  return (x-2*strength*dx,y-2*strength*dy)
 mesh=[]
 for y in range(0,720,16):
  for x in range(0,720,16):
   mesh.append(((x,y,x+16,y+16),sum([shift(u,v) for u,v in ((x,y),(x,y+16),(x+16,y+16),(x+16,y))],())))
 return im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
def shape(n,mode,fix=False):
 d={}
 if fix:d['F']=correction(n)
 if mode!='A':
  for s in ('RFHS' if n in ('MH19','FH13','FH30') else 'R'):
   d[s]=warp(d.get(s,layers(n)[s][1]),n,.60 if mode=='B' else 1.)
 return d
# break points along existing glow arcs, with local slant following individual locks
breaks={'FH13':[(106,-.5),(119,-.4),(254,.7),(269,.4)],'FH17':[(135,-.2),(149,-.1),(161,.05),(248,.1)],'MH14':[(123,-.8),(137,-.6),(242,.5)],'MH19':[(116,-1),(139,-.7),(159,-.6),(264,.55)],'FH36':[(151,-.4),(165,-.4),(183,.25),(245,.1),(259,.2)]}
def glow(n,mode,orig):
 if mode=='A':return orig
 mask0=alpha(orig)
 if mode in 'DE':
  mod=Image.new('L',orig.size,255);px=mod.load()
  x0,y0,x1,y1=mask0.getbbox()
  for x in range(x0,x1):
   ys=[y for y in range(y0,y1) if mask0.getpixel((x,y))>24]
   if not ys:continue
   center=(min(ys)+max(ys))/2
   for y in range(min(ys)-2,max(ys)+3):
    r=min(abs(x-2*u-s*(y-center)) for u,s in breaks[n])
    gain=min(1,max(0,(r-2)/6))
    if mode=='E':
     gain=(.17+.83*min(1,(r/14)**1.2))*(.78+.25*math.sin(.102*x+.9)+.11*math.cos(.24*x))
    px[x,y]=min(255,round(255*gain))
  mask0=ImageChops.multiply(mask0,mod)
 if mode in 'CE':mask0=mask0.filter(ImageFilter.GaussianBlur(1.35))
 mask0=mask0.point(lambda v:round(v*(.68 if mode=='E' else .53)))
 res=Image.new('RGBA',orig.size,'white');res.putalpha(mask0);return res
def variant(n,struct='A',fix=False,light='A'):
 d=shape(n,struct,fix)
 if light!='A':d['H']=glow(n,light,d.get('H',layers(n)['H'][1]))
 return d
recommend={'FH13':'C','MH19':'B','FH30':'C','FH32':'B','FH36':'C'}
def trial():
 sheet([(n+c,compose(n,white,replace=shape(n,c))) for n in A for c in 'ABC'],316,3,'trial')
 sheet([(n,compose(n,h,replace=variant(n,fix=True)).crop((160,190,536,566))) for n in B for h in (dark,white)],240,4,'test')
 sheet([(n+c,compose(n,replace=variant(n,light=c))) for n in C0 for c in 'ABCDE'],242,5,'shine')
if __name__=='__main__' and 'trial' in sys.argv:trial()


