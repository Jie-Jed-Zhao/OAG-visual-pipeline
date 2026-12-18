"""Task026. Local only. Gemini requests are separate, never part of a rerun."""
from pathlib import Path
from PIL import ImageFilter,ImageOps,ImageStat
import sys
src=Path(__file__).with_name('task024_assemble.py')
code=src.read_text('utf-8-sig').split('results={};panels={}')[0]
assert "out=root/'artifacts/task024'" in code
assert "d=dict(roster(files))[636]" in code
code=code.replace("d=dict(roster(files))[636]", "d=read('artifacts/task024/evidence.json')['appearance']")
exec(compile(code.replace("out=root/'artifacts/task024'","out=root/'artifacts/task026'"),str(src),'exec'))
(out/'.gitignore').write_text('*\n')
hair=d['Hair']
boxes={'portrait':(102,200,1202,1300),'battle':(596,159,1520,1391)}
def flat(im):
 bg=Image.new('RGB',im.size,'#394863');bg.paste(im,mask=im.getchannel('A'));return bg

prev=root/'artifacts/task025'
import collections,shutil,zlib,etcpak
e=read('artifacts/task025/verification.json')
orig=streams.copy()
for key in ('R','S2'):
 assert digest(orig[key])==e['streams'][key]['original']
 streams[key]=prev/'package'/orig[key].name
 assert digest(streams[key])==e['streams'][key]['candidate']
P,pl=portrait(hair);B,bl=battle(hair)
assert not diff(P,Image.open(prev/'portrait-rgba.png')) and not diff(B,Image.open(prev/'battle-rgba.png'))
other=[v for k,v in body['renderers'].items() if v in body['parts']['body'] and k not in body['skinned']]

def channel(im):return im.getchannel('A')
idle=[v for k,v in body['renderers'].items() if k in body['skinned'] and v in body['parts']['body']]
cast=other[2:-1]
single=[other[i] for i in (0,1,-1)]
if '--prep' in sys.argv:
 sheet=Image.new('RGB',(1024,1024),'#394863')
 for i,k in enumerate(single):
  im=get(k)[0];w,h=im.size
  sheet.paste(flat(im).resize((w*3//2,h*3//2)),(512*(i%2)+32,512*(i//2)+25))
 sheet.paste(flat(B.crop((606,441,1530,1365))).resize((512,512)),(512,512))
 sheet.save(out/'armor-ref.png')
 for k in ['S2:1422','S2:1067']:
  im=get(k)[0];s=o(k).read();m=get(k)[2]
  mask=Image.new('L',im.size)
  for group in m.get_triangles():
   for tri in group:
    pts=[uv(s,complex(*m.m_Vertices[i][:2])) for i in tri]
    ImageDraw.Draw(mask).polygon([(p.real,p.imag) for p in pts],255)
  print(k,mask.getbbox(),records[k])
  Image.merge('RGB',(channel(im),mask,channel(im))).crop(mask.getbbox()).resize((460,310)).save(out/(k[3:]+'mesh.png'))
 for v,w in zip(idle,cast):
  a,b=[get(x)[0] for x in (v,w)];print(v,w,a.size,b.size,ImageStat.Stat(ImageChops.difference(channel(a),channel(b.resize(a.size)))).mean)
 sys.exit()


import random
def beard(dynamic):
 rng=random.Random(261)
 z=8
 canvas=Image.new('RGBA',(116*z,79*z))
 def strand(x,y,dx,dy,w,value,alpha):
  u=math.hypot(dx,dy);nx=-dy*w/u;ny=dx*w/u
  pts=[(x,y),(x+.23*dx+.4*nx,y+.23*dy+.4*ny),(x+.57*dx+.52*nx,y+.57*dy+.52*ny),(x+dx,y+dy),(x+.46*dx-.32*nx,y+.46*dy-.32*ny)]
  ImageDraw.Draw(canvas).polygon([(round(a*z),round(b*z)) for a,b in pts],(value,value,min(255,value+9),alpha))
 # Short tapered locks, separate upper lip, cheeks and jaw. Coordinates in static mesh.
 paths=[[(17,14),(24,7),(38,5),(54,7),(68,9),(80,9)],[(87,8),(96,6),(107,10)],[(16,13),(10,24),(11,34),(15,42),(25,50),(39,58),(48,65),(58,70),(65,69),(75,62),(88,49),(98,36),(106,24),(106,15)]]
 for j,path in enumerate(paths):
  for passes in range(3):
   for (x,y),(xx,yy) in zip(path,path[1:]):
    n=round(math.hypot(xx-x,yy-y)*[1.1,.84,.48][passes])
    for i in range(n):
     t=(i+rng.random())/n;X=x+(xx-x)*t;Y=y+(yy-y)*t
     if j<2:
      dx=(-1 if j==0 else 1)*rng.uniform(2,6);dy=rng.uniform(1.6,4.2)
      Y+=rng.uniform(-1.7,1.5)
     else:
      dx=(57-X)*.045+rng.uniform(-2,2);dy=rng.uniform(4,10)
      X+=rng.uniform(-2.8,2.8);Y+=rng.uniform(-3.3,3.3)
     w=[3.8,1.75,1.1][passes]*rng.uniform(.65,1.3)*(1.3 if dynamic else 1)
     if j==2 and Y<35 and rng.random()<.76:continue
     if j<2 and (X<22 or X>100) and rng.random()<.58:continue
     if j==2 and Y>47:
      dy*=1.33;Y-=2 if not dynamic else 5
     if j==2 and Y>40 and passes==0:
      strand(X-dx,Y-dy*1.15,dx*1.3,dy*1.3,5,95,64)
     strand(X-dx*.55,Y-dy*.55,dx,dy,w,[103,rng.randint(44,100),rng.randint(190,244)][passes],[78,188,176][passes])
 for i in range(85):
  x=rng.gauss(61,6);y=rng.uniform(51,65)-(5 if dynamic else 0)
  strand(x,y,(60-x)*.18,rng.uniform(3,8),rng.uniform(1,3),rng.choice([55,83,135,210]),rng.randint(90,180))
 if dynamic:return canvas.resize((37,25),Image.Resampling.LANCZOS)
 result=Image.new('RGBA',(1024,1024));result.paste(canvas.resize((116,79),Image.Resampling.LANCZOS),(437,465))
 return result
targets={'S2:1422':beard(False),'S2:1067':beard(True)}
def preview():
 global get
 old=get
 def sub(k):
  im,s,m=old(k);return targets.get(k,im),s,m
 get=sub
 a,b=portrait(hair)[0],battle(hair)[0]
 get=old
 flat(a.crop((425,410,735,720))).resize((620,620)).save(out/'portrait-test.png')
 flat(b.crop((900,266,1200,566))).resize((510,510)).save(out/'battle-test.png')


def parts(which):
 panel=Image.new('RGBA',(720*S,600*S));pieces=[]
 for k,v in reversed(list(body['renderers'].items())):
  if v not in which:continue
  r=o(k).read();go=r.m_GameObject.deref_parse_as_object()
  a,b=world(tr(go));im,s,m=get(v)
  vs=[complex(x,y) for x,y,_ in m.m_Vertices]
  src=[uv(s,p) for p in vs]
  dst=skin(k,go,s,m) if k in body['skinned'] else [screen(a*p+b) for p in vs]
  tris=[tri for group in m.get_triangles() for tri in group]
  layer=Image.new('RGBA',panel.size)
  raster(layer,im,src,dst,tris)
  panel.alpha_composite(layer)
  pieces.append((v,src,dst,tris,channel(layer)))
 return panel,pieces
def fit(im,size=512):
 x=flat(im.crop(im.getbbox()));x.thumbnail((size-36,size-36))
 tile=Image.new('RGB',(size,size),'#394863');tile.paste(x,((size-x.width)//2,(size-x.height)//2));return tile
if '--parts' in sys.argv:
 for name,ids in [('idle',idle),('cast',cast)]:
  im,_=parts(ids);print(name,im.getbbox());fit(im).save(out/(name+'.png'))
 sheet=Image.new('RGB',(1024,512))
 for i,name in enumerate(['cast','idle']):sheet.paste(Image.open(out/(name+'.png')),(512*i,0))
 sheet.save(out/'casting-ref.png')
 sys.exit()


def guide(name):
 meta=json.loads((out/(name+'-v1.json')).read_text())
 assert digest(out/(name+'-ref.png'))==meta['reference']['sha256'] and digest(out/(name+'-v1.png'))==meta['image']['sha256']
 return Image.open(out/(name+'-v1.png')).convert('RGB').resize((1024,1024))
def apply(im,paint):
 lum=im.convert('L')
 mask=lum.point(lambda v:min(237,max(0,(v-20)*6)))
 fallback=ImageOps.colorize(lum,'#070b18','#fbfdff','#63749c',midpoint=145)
 base=Image.blend(im.convert('RGB'),fallback,.65)
 rgb=Image.composite(paint.resize(im.size,Image.Resampling.LANCZOS),base,mask);rgb.putalpha(channel(im))
 return rgb
for j,k in enumerate(single):
 im=get(k)[0];w,h=im.size
 x=512*(j%2)+32;y=512*(j//2)+25
 targets[k]=apply(im,guide('armor').crop((x,y,x+w*3//2,y+h*3//2)))
# The third pose guide omitted the bracer. Use its original relief and silhouette.
im=get('R:2122')[0]
res=targets['R:2122']
steel=ImageOps.colorize(im.convert('L'),'#0b122b','#ffffff','#64799f',blackpoint=10,midpoint=122,whitepoint=215)
for y in range(57,165):
 for x in range(33,122):
  if x+.70*y>171 or x+.70*y<110:continue
  r,g,b,a=im.getpixel((x,y))
  if a<40:continue
  if b-r>=4 or y>129:
   clr=steel.getpixel((x,y))
   if y>130 and b-r<4:clr=tuple(int(t*.54) for t in clr)
   res.putpixel((x,y),clr+(a,))
for j,(ik,k) in enumerate(zip(idle,cast,strict=True)):
 im=get(k)[0];w,h=im.size
 if j<4:
  x=256-w*5//2+512*(j%2);y=256-h*5//2+512*(j//2)
  targets[k]=apply(im,guide('arms').crop((x,y,x+w*5,y+h*5)))
 else:
  ref=get(ik)[0];assert ref.size==im.size and ImageStat.Stat(ImageChops.difference(channel(ref),channel(im))).mean[0]<3
  pic=ref.copy();pic.putalpha(channel(im));targets[k]=pic
def safe(im):return channel(im).point(lambda v:255 if v>=128 else 0)
for k,pic in targets.items():
 get(k);pic.save(out/(k.replace(':','_')+'.png'))
baseline=pixels.copy()
priorViews=[get(k)[0] for k in single]+[parts(cast)[0]]


groups=collections.defaultdict(list)
for k in targets:groups[k.split(':')[0],records[k]['texture']].append(k)
atlasdata={}
neighbours=collections.defaultdict(list)
for a in ('R','S2'):
 atlases={}
 for pid,x in files[a].objects.items():
  if x.type.name!='Sprite':continue
  s=x.read();rd=s.m_RD
  if s.m_SpriteAtlas:
   at=s.m_SpriteAtlas
   if at.m_FileID:continue
   if at.m_PathID not in atlases:atlases[at.m_PathID]=dict(at.deref_parse_as_object().m_RenderDataMap)
   rd=atlases[at.m_PathID][s.m_RenderDataKey]
   atlasdata[f'{a}:{pid}']=rd
  tid=rd.texture.m_PathID
  if rd.texture.m_FileID or (a,tid) not in groups:continue
  k=f'{a}:{pid}'
  if k not in targets:neighbours[a,tid].append(k)
for (a,tid),ks in groups.items():
 t=o(f'{a}:{tid}').read()
 print(a,tid,t.m_Width,t.m_Height,len(ks),len(neighbours[a,tid]),flush=True)

def meshmask(k,size):
 x=o(k);s=x.read()
 rd=s.m_RD
 if s.m_SpriteAtlas:
  rd=atlasdata[k]
 mask=Image.new('L',size);draw=ImageDraw.Draw(mask)
 if (rd.settingsRaw>>2)&15:
  r=rd.textureRect;draw.rectangle((r.x,r.y,r.x+r.width,r.y+r.height),fill=255)
 else:
  mh=MeshHandler(rd if not s.m_SpriteAtlas else s.m_RD,x.version);mh.process()
  dx=round(rd.uvTransform.y-s.m_Rect.width*s.m_Pivot.x);dy=round(rd.uvTransform.w-s.m_Rect.height*s.m_Pivot.y)
  vs=[(dx+vx*s.m_PixelsToUnits+s.m_Rect.width*s.m_Pivot.x,dy+vy*s.m_PixelsToUnits+s.m_Rect.height*s.m_Pivot.y) for vx,vy,z in mh.m_Vertices]
  for group in mh.get_triangles():
   for tri in group:draw.polygon([vs[i] for i in tri],255)
 return mask
package=out/'package';package.mkdir(exist_ok=True)
stats={};hashes={}
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(a,tid,ks,blob,patches):
 t=o(f'{a}:{tid}').read();st=t.m_StreamData
 assert st.path==orig[a].name and t.m_TextureFormat==12
 w,h=t.m_Width,t.m_Height;pos=st.offset
 raw=bytes(blob[pos:pos+w*h])
 base=Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(raw,w,h),'raw','BGRA')
 desired=base.copy();active=Image.new('L',base.size)
 for k in ks:
  r=records[k];x,y=r['translation'];im=targets[k].transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  mask=safe(im)
  if a=='S2':
   mask=meshmask(k,base.size).crop((x,y,x+im.width,y+im.height))
  desired.paste(im,(x,y),mask);active.paste(255,(x,y,x+im.width,y+im.height),mask)
 protected=Image.new('L',base.size)
 for k in neighbours[a,tid]:
  m=meshmask(k,base.size);bbox=m.getbbox()
  if bbox:protected.paste(255,bbox,m.crop(bbox))
 metrics=[]
 for mip in range(min(t.m_MipCount,3)):
  scale=2**mip;size=(w//scale,h//scale);mw,mh=size
  assert mw%4==mh%4==0
  color=desired.resize(size,Image.Resampling.BOX)
  used=active.resize(size,Image.Resampling.BOX)
  guard=protected.resize(size,Image.Resampling.BOX).filter(ImageFilter.MaxFilter(3))
  blocks=(mw//4,mh//4)
  allow=ImageChops.subtract(used.resize(blocks,Image.Resampling.BOX).point(lambda x:255 if x>0 else 0),guard.point(lambda x:255 if x else 0).resize(blocks,Image.Resampling.BOX).point(lambda x:255 if x else 0))
  data=etcpak.compress_bc3(color.tobytes(),mw,mh);count=0
  for i,ok in enumerate(allow.tobytes()):
   if not ok:continue
   offset=8 if a=='R' else 0
   start=pos+i*16+offset
   old=bytes(blob[start:start+16-offset]);new=data[i*16+offset:i*16+16]
   if old==new:continue
   patches.append((start,old,new));blob[start:start+len(new)]=new;count+=1
  decoded=Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(bytes(blob[pos:pos+mw*mh]),mw,mh),'raw','BGRA')
  with streams[a].open('rb') as f:f.seek(pos);prior=f.read(mw*mh)
  prev=Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(prior,mw,mh),'raw','BGRA')
  if a=='R':assert not diff(channel(prev),channel(decoded))
  else:assert not ImageChops.multiply(ImageChops.difference(channel(prev),channel(decoded)),guard).getbbox()
  change=ImageChops.difference(prev.convert('RGB'),decoded.convert('RGB'))
  assert not Image.composite(change,Image.new('RGB',size),guard).getbbox()
  err=ImageStat.Stat(ImageChops.difference(color.convert('RGB'),decoded.convert('RGB')),used).mean
  metrics.append(dict(mip=mip,blocks=count,rgbMAE=err))
  pos+=mw*mh
 assert pos<=st.offset+st.size
 stats[f'{a}:{tid}']=dict(targets=ks,others=len(neighbours[a,tid]),mips=metrics)
 print('encoded',a,tid,[x['blocks'] for x in metrics],flush=True)
for a in ('R','S2'):
 blob=bytearray(orig[a].read_bytes());startHash=sha(blob);patches=[]
 data=zlib.decompress((prev/(a+'.delta.zlib')).read_bytes());i=0
 while i<len(data):
  p,n=struct.unpack_from('<QB',data,i);i+=9
  old,new=data[i:i+n],data[i+n:i+n*2];i+=n*2
  assert blob[p:p+n]==old
  patches.append((p,old,new));blob[p:p+n]=new
 assert sha(blob)==e['streams'][a]['candidate']
 for (idx,tid),ks in groups.items():
  if idx==a:encode(a,tid,ks,blob,patches)
 patches.sort()
 delta=bytearray();end=0
 for p,old,new in patches:
  assert p>=end and blob[p:p+len(new)]==new
  delta.extend(struct.pack('<QB',p,len(old))+old+new);end=p+len(old)
 path=out/(a+'.delta.zlib');path.write_bytes(zlib.compress(delta))
 streams[a]=package/orig[a].name
 streams[a].write_bytes(blob);finalHash=sha(blob);del blob
 restored=bytearray(streams[a].read_bytes());assert sha(restored)==finalHash
 data=zlib.decompress(path.read_bytes());i=0
 while i<len(data):
  p,n=struct.unpack_from('<QB',data,i);i+=9
  assert restored[p:p+n]==data[i+n:i+n*2]
  restored[p:p+n]=data[i:i+n];i+=n*2
 assert sha(restored)==startHash==digest(orig[a])
 del restored
 hashes[a]=dict(original=startHash,candidate=finalHash,delta=digest(path),records=len(patches),reverted=True)
textures.clear();pixels.clear()
final=render(hair)
afterViews=[get(k)[0] for k in single]+[parts(cast)[0]]
changed=sorted(k for k in baseline if baseline[k]!=pixels[k])
print('changed',len(changed),'missing',set(targets)-set(changed))
assert set(changed)==set(targets)
for mode,(im,ls),prior in zip(boxes,final,(pl,bl)):
 assert ls==prior
 flat(im.crop(boxes[mode])).save(out/(mode+'-final.png'))


for mode,(im,_) in zip(boxes,final):
 im.save(out/(mode+'-rgba.png'))
for im,name in zip(afterViews,['hit','attack','hostile','casting']):
 fit(im).save(out/(name+'-reload.png'))
assert digest(save)==before
(out/'verification.json').write_text(json.dumps(dict(streams=hashes,encoding=stats,changed=changed,saveUnchanged=True,inputs=baseline,reloaded=pixels),indent=2))

sheet=Image.new('RGB',(1632,1216),'#111d30')
def caption(x,y,msg,n=24):
 ImageDraw.Draw(sheet).text((x,y),msg,font=ImageFont.load_default(size=n),fill='#e1edff')
caption(24,18,'SHIELDBEARER    /    Body layers only',30)
caption(24,64,'Offline comparison   /   Head and weapons excluded   /   No animation playback',20)
for j,name in enumerate(['Hit','Attack','Hostile casting','Casting']):
 x=24+j*402;caption(x,111,name)
 for i,ims in enumerate([priorViews,afterViews]):
  y=164+514*i;caption(x,y,['Original body','Task026 reload'][i],20)
  pic=ims[j].crop(ims[j].getbbox());w,h=pic.size;size=min(380/w,453/h)
  pic=flat(pic).resize((round(w*size),round(h*size)),Image.Resampling.LANCZOS)
  sheet.paste(pic,(x+(380-pic.width)//2,y+39+(453-pic.height)//2))
sheet.save(out/'actions.png')
