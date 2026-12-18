"""Offline ShieldBearer specimen. No game code or writes to installation/save."""
from task024_save import folder,roster,loadfiles,root,inv,game,read,obj
import struct,hashlib,json,math

from PIL import Image,ImageDraw,ImageFont,ImageChops
import texture2ddecoder
from UnityPy.helpers.MeshHelper import MeshHandler
if not __debug__:raise RuntimeError('Assertions required')
out=root/'artifacts/task024';out.mkdir(exist_ok=True)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
save=folder/'111.save';before=digest(save)
files=loadfiles()
d=dict(roster(files))[636]
assert d['recruited'] and d['Gender']==1 and not any(d[k] for k in ('UserPortraitFilePath','CustomPortraitID','FaceExtras'))
assert [d[k] for k in ('CharacterClass','Hair','Face','Beard','weapon','SkinColor')]==['S1:44433','S2:7509','S2:7468','S2:7446','S2:8965','PALE']
def o(k):return obj(files,k)
rows=inv['rows'];trees=inv['trees'];body=trees['S1:3876']
streams={k:game/n for k,n in [('S1','sharedassets1.assets.resS'),('S2','sharedassets2.assets.resS'),('R','resources.assets.resS')]}
paths=[streams['S2'],root/'artifacts/task022/package'/streams['S2'].name]
ev=read('reports/task022/validation.json')
assert list(map(digest,paths))==[ev['inputs'][0],ev['candidate']]
pixels={};records={};textures={}
def sprite(index, pid):
    obj = files[index].objects[pid]
    s = obj.read()
    rd = s.m_RD
    if s.m_SpriteAtlas:
        atlas = s.m_SpriteAtlas.deref_parse_as_object()
        rd = next(v for k, v in atlas.m_RenderDataMap if k == s.m_RenderDataKey)
    tid = rd.texture.m_PathID
    assert not rd.texture.m_FileID and not ((rd.settingsRaw >> 2) & 15)
    key = str(streams[index]), tid
    if key not in textures:
        t = rd.texture.deref_parse_as_object()
        stream = t.m_StreamData
        assert t.m_TextureFormat == 12 and stream.path == streams[index].name
        with streams[index].open('rb') as file:
            file.seek(stream.offset)
            raw = file.read(stream.size)
        pixels = texture2ddecoder.decode_bc3(raw, t.m_Width, t.m_Height)
        textures[key] = Image.frombytes('RGBA', (t.m_Width, t.m_Height), pixels, 'raw', 'BGRA')
    width, height = round(s.m_Rect.width), round(s.m_Rect.height)
    x = round(rd.uvTransform.y - width*s.m_Pivot.x)
    y = round(rd.uvTransform.w - height*s.m_Pivot.y)
    image = textures[key].crop((x, y, x+width, y+height))
    mesh = MeshHandler(s.m_RD, obj.version)
    mesh.process()
    vertices = [(vx*s.m_PixelsToUnits + width*s.m_Pivot.x,
                 vy*s.m_PixelsToUnits + height*s.m_Pivot.y) for vx, vy, _ in mesh.m_Vertices]
    mask = Image.new('L', image.size)
    draw = ImageDraw.Draw(mask)
    for group in mesh.get_triangles():
        for tri in group:
            draw.polygon([vertices[i] for i in tri], fill=255)
    image=Image.composite(image,Image.new('RGBA',image.size),mask)
    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    records[f"{index}:{pid}"] = dict(file=index, name=s.m_Name, texture=tid, atlas=s.m_SpriteAtlas.m_PathID,
                        size=image.size, translation=[x,y], bbox=image.getbbox())
    return image,s,mesh


def rgb(vals):return tuple(round(x*255) for x in vals[:3])+(255,)
b=o('R:18774').get_raw_data()
assert b[6224:6228]==b'PALE'
colors={'base':rgb(struct.unpack_from('<4f',b,6228)),'shade':rgb(struct.unpack_from('<4f',b,6244)),'hair':rgb(d['HairColor']),'eye':rgb(d['EyeColor'])}
weapon=o(d['weapon']).get_raw_data()
assert struct.unpack_from('<iiqiqiiq',weapon,480)==(2,0,1484,0,1774,1,0,1390)
weapons={'S1:40508':'S2:1484','S1:41382':'S2:1774','S1:41568':'S2:1390'}
def get(k):
 a,i=k.split(':')
 im,s,m=sprite(a,int(i))
 pixels[k]=hashlib.sha256(im.tobytes()).hexdigest()
 return im,s,m
def tint(im,c):return ImageChops.multiply(im,Image.new('RGBA',im.size,colors[c])) if c else im
def portrait(h):
 hair=rows[h]['M'];base,shade,line=rows['S2:11439']['M'][:3]
 layers=[(hair[-1],'hair'),('R:3709',None),(base,'base'),(shade,'shade'),(hair[0],'shade'),(line,None),('S2:2130',None),('S2:1896','eye'),('S2:2197',None),('S2:1438',None),('S2:1422','hair'),(hair[1],'hair'),(hair[2],None)]
 im=Image.new('RGBA',(1300,1300))
 for k,c in layers:
  if k:im.alpha_composite(tint(get(k)[0],c).resize(im.size,Image.Resampling.LANCZOS))
 return im,layers
# Complex coordinates represent planar rotations and uniform scale.
def local(tr):
 q=tr.m_LocalRotation;p=tr.m_LocalPosition;s=tr.m_LocalScale
 assert abs(q.x)+abs(q.y)<1e-4 and abs(s.x-s.y)<1e-4,(tr.m_GameObject.deref_parse_as_object().m_Name,q,s)
 return complex(q.w,q.z)**2*s.x,complex(p.x,p.y)
def combine(a,b):return a[0]*b[0],a[0]*b[1]+a[1]
def world(tr):
 if not tr.m_Father.m_PathID:return (1,0)
 return combine(world(tr.m_Father.deref_parse_as_object()),local(tr))
def tr(go):return go.m_Component[0].component.deref_parse_as_object()
mount=world(tr(o('S1:14613').read()))
assert mount==world(tr(o('S1:7837').read()))
S=3
def screen(p):return complex(360+p.real*100,475-p.imag*100)*S
def uv(s,p):return complex((s.m_Pivot.x*s.m_Rect.width+p.real*s.m_PixelsToUnits),((1-s.m_Pivot.y)*s.m_Rect.height-p.imag*s.m_PixelsToUnits))
skinlog={}
def skin(k,go,s,mesh):
 raw=go.m_Component[2].component.deref().get_raw_data()
 n=struct.unpack_from('<i',raw,44)[0];assert n==len(s.m_RD.m_Bindpose)
 ids=[struct.unpack_from('<iq',raw,48+12*i) for i in range(n)]
 mats=[]
 for (f,i),m in zip(ids,s.m_RD.m_Bindpose):
  assert f==0
  mats.append((world(o('S1:'+str(i)).read()),m))
 points=[];errors=[]
 for (x,y,_),weights,bones in zip(mesh.m_Vertices,mesh.m_BoneWeights,mesh.m_BoneIndices):
  assert abs(sum(weights)-1)<.001
  p=0j
  for w,index in zip(weights,bones):
   if not w:continue
   (rot,pos),m=mats[index]
   p+=w*(rot*complex(m.e00*x+m.e01*y+m.e03,m.e10*x+m.e11*y+m.e13)+pos)
  points.append(screen(p))
  a,b=world(tr(go));errors.append(abs(p-(a*complex(x,y)+b))*100)
 assert len(points)==len(mesh.m_Vertices)
 skinlog[k]=dict(bones=ids,vertices=len(points),maxDisplacement=max(errors))
 return points
def raster(panel,im,src,dst,triangles):
 # Pillow inverse affine per triangle in premultiplied color.
 im=im.convert('RGBa')
 left,top=math.floor(min(p.real for p in dst)),math.floor(min(p.imag for p in dst))
 layer=Image.new('RGBa',(math.ceil(max(p.real for p in dst))-left+2,math.ceil(max(p.imag for p in dst))-top+2))
 for i,j,k in triangles:
  u,v=dst[j]-dst[i],dst[k]-dst[i];a,b=src[j]-src[i],src[k]-src[i]
  det=u.real*v.imag-u.imag*v.real
  if abs(det)<1e-6:continue
  dx=(a*v.imag-b*u.imag)/det;dy=(b*u.real-a*v.real)/det
  pts=[dst[n] for n in (i,j,k)]
  x=math.floor(min(p.real for p in pts));y=math.floor(min(p.imag for p in pts))
  size=(math.ceil(max(p.real for p in pts))-x+1,math.ceil(max(p.imag for p in pts))-y+1)
  off=src[i]+dx*(x-dst[i].real)+dy*(y-dst[i].imag)
  patch=im.transform(size,Image.Transform.AFFINE,(dx.real,dy.real,off.real,dx.imag,dy.imag,off.imag),Image.Resampling.BILINEAR)
  mask=Image.new('L',size);ImageDraw.Draw(mask).polygon([(p.real-x,p.imag-y) for p in pts],255)
  layer.paste(patch,(x-left,y-top),mask)
 panel.alpha_composite(layer.convert('RGBA'),(left,top))
def battle(h,state='Idle'):
 assert state=='Idle'
 items=[]
 for k,v in body['renderers'].items():
  if v and ('/Armor_05_Idle/' in body['paths'][k] or '/Head_Template/' in body['paths'][k]):
   items.append((k,weapons.get(k,v)))
 for g in (rows[h]['roots'][0],'S2:2769'):items.extend(trees[g]['renderers'].items())
 items.extend(('S2:'+str(x['renderer']),'S2:'+str(x['sprite'])) for x in read('reports/task021/mapping.json')['states'][state])
 items.sort(key=lambda x:o(x[0]).read().m_SortingOrder)
 panel=Image.new('RGBA',(720*S,600*S));log=[]
 for k,v in items:
  r=o(k).read();go=r.m_GameObject.deref_parse_as_object();a,b=world(tr(go))
  if k.startswith('S2'):a,b=combine(mount,(a,b))
  assert not r.m_FlipX and not r.m_FlipY
  color={'R:1730':'base','R:4639':'shade','S2:2364':'eye','S2:968':'eye','S2:2331':'shade','S2:2505':'shade','S2:2469':'hair','S2:1077':'hair','S2:1098':'hair','S2:1067':'hair'}.get(v)
  im,s,m=get(v);im=tint(im,color)
  verts=[complex(x,y) for x,y,_ in m.m_Vertices]
  src=[uv(s,p) for p in verts]
  dst=skin(k,go,s,m) if k in body['skinned'] else [screen(a*p+b) for p in verts]
  assert len(dst)>0 and all(0<p.real<panel.width and 0<p.imag<panel.height for p in dst)
  raster(panel,im,src,dst,[tri for group in m.get_triangles() for tri in group])
  log.append([k,v,r.m_SortingOrder,color,round(b.real,4),round(b.imag,4)])
 return panel,log
# Verify the hair color and shade slots from the two HairMonoB records.
for k,slots in [('S2:11577',[6190,5908,6161,0]),('S2:11185',[6199,6090,0])]:
 raw=o(k).get_raw_data()
 assert [struct.unpack_from('<iq',raw,p) for p in range(36,len(raw),12)]==[(0,i) for i in slots]
def diff(a,b):
 return ImageChops.difference(a,b).getbbox(alpha_only=False)
def union(boxes):
 return tuple(f(v) for f,v in zip([min,min,max,max],zip(*boxes)))
def pad(box,n):
 x,y,w,h=box;return x-n,y-n,w+n,h+n
def render(h):
 return [portrait(h),battle(h)]
results={};panels={}
for label,h in [('save','S2:7509'),('experiment','S2:7487')]:
 pairs=[];hashes=[]
 for i,path in enumerate(paths):
  streams['S2']=path;textures.clear();pixels.clear()
  pairs.append(render(h));hashes.append(pixels.copy())
 assert hashes[0].keys()==hashes[1].keys()
 changed=sorted(k for k in hashes[0] if hashes[0][k]!=hashes[1][k])
 expected=['S2:2130','S2:1896','S2:2197','S2:2364']
 if label=='experiment':expected+=['S2:1308','S2:1098']
 print(label,changed,flush=True)
 assert changed==sorted(expected)
 result=results[label]=dict(hair=h,changed=changed,hashes=hashes)
 for mode,(a,la),(b,lb) in zip(['portrait','battle'],*pairs):
  assert la==lb
  box=diff(a,b);assert box
  delta=ImageChops.difference(a,b)
  peak=ImageChops.lighter(ImageChops.lighter(delta.getchannel(0),delta.getchannel(1)),ImageChops.lighter(delta.getchannel(2),delta.getchannel(3)))
  result[mode]=dict(layers=la,box=box,size=a.size,pixelsChanged=a.width*a.height-peak.histogram()[0],peak=peak.getextrema()[1])
  print(mode,box,a.getbbox(),result[mode]['pixelsChanged'])
  panels[label,mode]=(a,b,peak)
  for tag,im in zip('AB',[a,b]):im.save(out/f'{label}_{mode}_{tag}.png')
# Perturb one input at a time; these tests do not feed the review images.
probes={}
for key in ('hair','eye','base','shade'):
 prev=colors[key];colors[key]=(80,40,150,255)
 probes[key]=[diff(panels['save',mode][1],im) for mode,(im,_) in zip(['portrait','battle'],render('S2:7509'))]
 assert all(probes[key]),key
 colors[key]=prev
assert len(skinlog)==16 and before==digest(save)
print('probes',probes)
# Matched framing across both configurations, no per-image auto scaling.
ink='#101a27';bg='#304359';white='#f0f5fa';teal='#78e3ce';muted='#b1c5d9'
def text(im,xy,s,size,color=white):
 ImageDraw.Draw(im).text(xy,s,font=ImageFont.load_default(size=size),fill=color)
def tile(im,box,size):
 pic=im.crop(box)
 if pic.mode=='RGBA':
  base=Image.new('RGB',pic.size,bg);base.paste(pic,mask=pic.getchannel('A'));pic=base
 return pic.resize(size,Image.Resampling.LANCZOS)
def heat(peak):
 return ImageChops.multiply(Image.new('RGB',peak.size,'#ffb252'),peak.point(lambda p:min(255,p*8)).convert('RGB'))
for label,title in [('save','111   /   Hair23   +   Face01   +   Beard01'),('experiment','OFFLINE VARIANT   /   Hair_01   +   Face01   +   Beard01')]:
 for mode,box in [('portrait',(113,180,1193,1300)),('battle',(580,150,1540,1430))]:
  a,b,peak=panels[label,mode]
  for img in (a,b):
   bounds=img.getbbox()
   assert bounds[0]>=box[0] and bounds[1]>=box[1] and bounds[2]<=box[2] and bounds[3]<=box[3]
  w=box[2]-box[0];height=box[3]-box[1]
  sheet=Image.new('RGB',(2*w+72,height+188),ink)
  text(sheet,(24,19),'SHIELDBEARER    /    '+('PORTRAIT' if mode=='portrait' else 'BATTLE    /    IDLE POSE'),34)
  text(sheet,(24,65),title,24,muted)
  for i,pic in enumerate((a,b)):
   x=24+(w+24)*i
   text(sheet,(x,111),['A    Original','B    M2   /   '+('Face01' if label=='save' else 'Hair_01 + Face01')][i],28,[white,teal][i])
   sheet.paste(tile(pic,box,(w,height)),(x,158))
  sheet.save(out/f'{label}_{mode}.png')
 sheet=Image.new('RGB',(1860,1440),ink)
 text(sheet,(24,18),title,30)
 for i,s in enumerate(['A    Original','B    M2','Pixel difference    /    x8 gain']):text(sheet,(24+i*612,74),s,26,[white,teal,'#ffb252'][i])
 for j,(mode,box) in enumerate([('portrait',(450,405,750,705)),('battle',(970,330,1190,550))] if label=='save' else [('portrait',(270,170,870,770)),('battle',(850,175,1260,585))]):
  y=122+j*655
  text(sheet,(24,y),['Portrait','Battle   /   Idle'][j],22,muted)
  a,b,peak=panels[label,mode]
  for i,pic in enumerate([a,b,heat(peak)]):sheet.paste(tile(pic,box,(588,588)),(24+612*i,y+35))
 sheet.save(out/f'{label}_detail.png')
# Inspection of potentially ambiguous overlaps, including a skinning counterfactual.
idle=panels['save','battle'][0]
skinned=body['skinned'];body['skinned']=[]
rigid,_=battle('S2:7509');body['skinned']=skinned
assert diff(idle,rigid)
sheet=Image.new('RGB',(1656,1098),ink)
text(sheet,(24,18),'IDLE    /    Assembly check     +     rigid control',31)
for i,(pic,box,title) in enumerate([(idle,(608,176,1508,1376),'A   /   weighted mesh'),(rigid,(608,176,1508,1376),'Control   /   weights disabled')]):
 x=24+i*540;text(sheet,(x,79),title,22,teal if i==0 else muted);sheet.paste(tile(pic,box,(516,688)),(x,121))
for i,(box,title) in enumerate([((600,741,930,981),'Sword grip'),((1060,466,1390,706),'Collar and shield')]):
 y=79+i*432;text(sheet,(1104,y),title,22,muted);sheet.paste(tile(idle,box,(528,384)),(1104,y+42))
text(sheet,(24,945),'CONTROL ONLY    /    Identical bones and weapons. Body sprites use their object transforms without skinning.',23,muted)
text(sheet,(24,1005),'16 weighted renderers    /    Max vertex displacement %.2f px at 100 px per unit'%max(v['maxDisplacement'] for v in skinlog.values()),25,white)
sheet.save(out/'assembly_check.png')
assert before==digest(save)
(out/'evidence.json').write_text(json.dumps(dict(saveUnchanged=True,appearance=d,colors=colors,skin=skinlog,probes=probes,results=results,records=records,streams=[ev['inputs'][0],ev['candidate']],controlBox=diff(idle,rigid)),indent=2),encoding='utf8')
print('verified')

for mode in ['battle','portrait']:
 im=panels['save',mode][0].copy();im.thumbnail((640,640));im.save(out/(mode+'_check.png'))
