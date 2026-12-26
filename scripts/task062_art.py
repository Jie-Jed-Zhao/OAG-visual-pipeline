from task062_base import *
a=read(logdir/'plan.json')
def rect0(g):
 x,y,u,v=g['rect'];i,j=g['translation'];h=g['size'][1]
 return (x-i,h-v+j,u-i,h-y+j)
def inspect(k,im):
 base,s,m0=get(k);g=a['before'][k];w=im.width
 vs=[(x*s.m_PixelsToUnits+w*s.m_Pivot.x,y*s.m_PixelsToUnits+w*s.m_Pivot.y) for x,y,z in m0.m_Vertices]
 mesh=Image.new('L',im.size)
 for group in m0.get_triangles():
  for tri in group:ImageDraw.Draw(mesh).polygon([vs[i] for i in tri],255)
 mm=ImageOps.flip(mesh)
 def measure(m0):return [sum(m0.histogram()[v:]) for v in [16,128]]
 def outside(v):return ImageChops.subtract(alpha(v),mm)
 excess=alpha(im);excess.paste(0,rect0(g))
 if a['mapping'][k][1]=='H':
  im.putalpha(ImageChops.darker(alpha(im),mm))
  excess=alpha(im);excess.paste(0,rect0(g))
 return dict(mesh=measure(outside(im)),rect=measure(excess),overflow=excess.getbbox(),roi=rect0(g),bounds=im.getbbox(),delta=ImageChops.difference(alpha(im),alpha(base)).getbbox())
def native(src,org,region=box):
 # Align local control artwork to full sprite space. Preserve native pixels off the edit mask.
 w=org.width;scale=1300/w
 l,t,r,b=region
 loc=src.transform(org.size,Image.Transform.AFFINE,(scale,0,-l,0,scale,-t),Image.Resampling.BICUBIC)
 mask=Image.new('L',org.size);mask.paste(255,(math.ceil(l/scale),math.ceil(t/scale),math.floor(r/scale),math.floor(b/scale)))
 return loc,mask
def jaw():
 # Start from the unpatched 061 rear. Open the far side behind jaw and braid.
 im=gather()
 cut=Image.new('L',(2160,2160));pen=ImageDraw.Draw(cut)
 pen.polygon(path([199,199,224,211,248,218,257,258,257,318,213,324,176,329,185,280,199,199]),255)
 im.putalpha(ImageChops.subtract(alpha(im),cut.resize(im.size,Image.Resampling.LANCZOS)))
 # carry the narrow near-side loose length behind the shoulder past y=360
 long=Image.new('RGBA',(720,1060))
 long.paste(im.crop((0,0,720,636)))
 for y in range(636,1008):
  t=(y-636)/372
  l=round(218-47*t);u=round(355-119*t-60*t**5)
  strip=im.crop((218,635,355,636)).resize((u-l,1))
  long.paste(strip,(l,y))
  for f0,col in [(.32,'#574e72'),(.38,'#988fb0'),(.62,'#585072'),(.97,'#403954')]:
   x=l+round((u-l)*(f0+.06*math.sin(t*4)))
   if x<u:long.putpixel((x,y),(*tuple(bytes.fromhex(col[1:])),round(255*min(1,t*10))))
 return long
def design(n,s,org):
 if n in sel:
  im=Image.open(O/n/(sel[n][0]+s+'.png')).convert('RGBA')
  if n=='FH36' and s=='R':
   im=jaw();loc,m0=native(im,org,(210,110,930,1170))
   return loc
  loc,m0=native(im,org)
  if n=='MH19' and s=='R':
   for x in range(210,260):m0.paste(round((x-210)*5.1),(x,110,x+1,830))
   for y in range(784,830):m0.paste(round((830-y)*255/46),(210,y,930,y+1))
  return Image.composite(loc,org,m0)
 if s in 'FM':
  # Only add the missing support under existing strokes, at native samples.
  factor=org.width/1300
  pts=patches[n][0];under=Image.new('RGBA',org.size)
  d=ImageDraw.Draw(under);p=[(round((210+2*x)*factor),round((110+2*y)*factor)) for x,y in pts]
  d.polygon(p,(165,159,186,255))
  if n in ('FH08','MH06'):d.line(p[:6] if n=='FH08' else p[3:],(45,39,62,255),2)
  if n in ('FH41','MH39'):
   a0=alpha(under);d.polygon([(round((210+x)*factor),round((110+y)*factor)) for x,y in [(249,341),(265,298),(306,261),(273,302)]],(184,178,203,255));under.putalpha(a0)
  return Image.alpha_composite(under.filter(ImageFilter.GaussianBlur((.65 if n in ('FH08','MH06') else 1.65)*factor)),org)
 assert s=='H'
 k=keys(n)[s]
 if n in a['modulation']:breaks[n]=[(x,-.48 if x<186 else .46) for x in a['modulation'][n]]
 tile=cached(k).crop(box);light=glow(n,a['lights'][n],tile)
 loc,mask=native(light,org)
 return Image.composite(loc,org,mask)
if __name__=='__main__':
 init(pkg);verify(pkg,F);assert scan(a['groups'])==a['entries']
 stats={};designs={}
 for n in [*sel,*[i for i in inventory if i not in sel]]:
  files0=[]
  for k,(name,s,v) in a['mapping'].items():
   if name!=n:continue
   p=work/idfile(k)
   org=get(k)[0];im=design(n,s,org)
   q=stats[k]=inspect(k,im)
   if q['mesh'][0] or q['rect'][0] or not q['delta']:print(n,s,k,q,flush=True)
   im.save(p);files0.append(p);designs[k]=digest(p)
  if files0:mark(n+' native draft '+sel.get(n,''),files0,'art.py','mesh check pending')
 put(logdir/'fit.json',stats)
 assert all(not q['rect'][0] and q['delta'] for q in stats.values())
 a.update(design=designs,meta=[k for k,q in stats.items() if q['mesh'][0]],plan=digest(logdir/'plan.json'),consumers=digest(logdir/'consumers.json'),fit=digest(logdir/'fit.json'),script=digest(Path(__file__)))
 put(work/'allow.json',a)
 mark('native art and allowlist',[work/'allow.json',logdir/'fit.json'],'build.py')
 print('art',len(stats),a['meta'])
