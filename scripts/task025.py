"""Task025. Local only. Gemini requests are separate, never part of a rerun."""
from pathlib import Path
from PIL import ImageFilter,ImageOps,ImageStat
import sys
src=Path(__file__).with_name('task024_assemble.py')
code=src.read_text('utf-8-sig').split('results={};panels={}')[0]
assert "out=root/'artifacts/task024'" in code
exec(compile(code.replace("out=root/'artifacts/task024'","out=root/'artifacts/task025'"),str(src),'exec'))
(out/'.gitignore').write_text('*\n')
hair=d['Hair']
boxes={'portrait':(102,200,1202,1300),'battle':(596,159,1520,1391)}
def flat(im):
 bg=Image.new('RGB',im.size,'#394863');bg.paste(im,mask=im.getchannel('A'));return bg
if '--prepare' in sys.argv:
 for mode,fn in zip(boxes,[portrait,battle]):
  a=fn(hair)[0]
  assert not diff(a,Image.open(root/f'artifacts/task024/save_{mode}_A.png'))
  flat(a.crop(boxes[mode])).save(out/(mode+'-ref.png'))
 for k,v in records.items():print(k,v['texture'],v['size'],v['bbox'])
 sys.exit()


import etcpak,shutil,collections,zlib

orig=streams.copy()
face=root/'artifacts/task021/candidate-v2'/streams['S2'].name
assert digest(face)==read('reports/task021/validation-v2.json')['candidate_sha256']
def art(mode,size):
 box=boxes[mode];x,y,w,h=box
 meta=json.loads((out/(mode+'-v1.json')).read_text())
 assert digest(out/(mode+'-ref.png'))==meta['reference']['sha256']
 assert digest(out/(mode+'-v1.png'))==meta['image']['sha256']
 res=Image.new('RGB',size)
 res.paste(Image.open(out/(mode+'-v1.png')).convert('RGB').resize((w-x,h-y),Image.Resampling.LANCZOS),(x,y))
 return res
def channel(pic):return pic.getchannel('A')
def darken(pic):
 return ImageOps.colorize(pic.convert('L'),'#070d21','#ffffff','#586d9d',midpoint=150)
def safe(pic):
 return channel(pic).point(lambda x:255 if x>=160 else 0)
def transfer(k,im,paint,visibility):
 # Opaque original ink, hidden surfaces and multiply tint remain independent.
 ishair=k in ['S2:1929','S2:2184','S2:2469','S2:1077']
 lum=im.convert('L')
 base=Image.blend(im.convert('RGB'),darken(im),.47)
 if ishair:
  base=im.convert('RGB')
  paint=Image.blend(paint.convert('RGB'),paint.convert('L').convert('RGB'),.60)
 mask=ImageChops.multiply(visibility,lum.point(lambda v:min(245,max(0,(v-13)*6))))
 painted=Image.composite(paint.convert('RGB'),base,mask)
 painted.putalpha(channel(im))
 return painted
raster0=raster
captured=[]
def capture(panel,im,src,dst,triangles):
 layer=Image.new('RGBA',panel.size)
 raster0(layer,im,src,dst,triangles)
 captured.append((src,dst,triangles,channel(layer)))
 panel.alpha_composite(layer)
A,pl=portrait(hair)
raster=capture
C,bl=battle(hair)
raster=raster0
for mode,im in [('portrait',A),('battle',C)]:
 assert not diff(im,Image.open(root/f'artifacts/task024/save_{mode}_A.png'))
baseline=pixels.copy()
targets={}
P=art('portrait',A.size)
above=Image.new('L',A.size)
for k,c in reversed(pl):
 im=get(k)[0]
 if k in ('S2:2184','S2:1929','R:3709'):
  vis=ImageOps.invert(above).filter(ImageFilter.MinFilter(5))
  targets[k]=transfer(k,im,P,vis)
 if k!='S2:2249':
  above=ImageChops.lighter(above,channel(im).resize(A.size))
B=art('battle',C.size)
above=Image.new('L',C.size)
for (k,v,*_), (src,dst,tris,opacity) in reversed(list(zip(bl,captured,strict=True))):
 if k in body['skinned'] or k in weapons or v in ('S2:2469','S2:1077'):
  im=get(v)[0];mapped=Image.new('RGBA',im.size)
  tmp=B.copy();tmp.putalpha(ImageChops.subtract(opacity,above))
  raster0(mapped,tmp,dst,src,tris)
  targets[v]=transfer(v,im,mapped,channel(mapped))
 if v!='S2:2334':above=ImageChops.lighter(above,opacity)
assert len(targets)==24
del captured
for k,im in targets.items():
 im.save(out/(k.replace(':','_')+'.png'))
oldget=get
streams['S2']=face
def proposed(k):
 im,s,m=oldget(k)
 return targets.get(k,im),s,m
get=proposed
preview=render(hair)
get=oldget
for mode,(im,_) in zip(boxes,preview):
 flat(im.crop(boxes[mode])).save(out/(mode+'-draft.png'))
streams.update(orig)
textures.clear()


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
  desired.paste(im,(x,y),mask);active.paste(255,(x,y,x+im.width,y+im.height),mask)
 protected=Image.new('L',base.size)
 for k in neighbours[a,tid]:
  m=meshmask(k,base.size);bbox=m.getbbox()
  if bbox:protected.paste(255,mask=m)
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
   start=pos+i*16+8
   old=bytes(blob[start:start+8]);new=data[i*16+8:i*16+16]
   if old==new:continue
   patches.append((start,old,new));blob[start:start+8]=new;count+=1
  decoded=Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(bytes(blob[pos:pos+mw*mh]),mw,mh),'raw','BGRA')
  with orig[a].open('rb') as f:f.seek(pos);prior=f.read(mw*mh)
  prev=Image.frombytes('RGBA',size,texture2ddecoder.decode_bc3(prior,mw,mh),'raw','BGRA')
  assert not diff(channel(prev),channel(decoded))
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
 if a=='S2':
  for p,current,old in read('artifacts/task021/candidate-v2/inverse-original.json')['offset_current_restore']:
   assert blob[p]==old
   patches.append((p,bytes([old]),bytes([current])));blob[p]=current
  assert sha(blob)==digest(face)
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
changed=sorted(k for k in baseline if baseline[k]!=pixels[k])
print('changed',len(changed),'missing',set(targets)-set(changed))
assert set(changed)==set(targets)|{'S2:2130','S2:1896','S2:2197','S2:2364'}
for mode,(im,ls),prior in zip(boxes,final,(pl,bl)):
 assert ls==prior
 flat(im.crop(boxes[mode])).save(out/(mode+'-final.png'))


loaded=pixels.copy()
def heat(x,y,gain):
 delta=ImageChops.difference(flat(x),flat(y))
 r,g,b=delta.split()
 peak=ImageChops.lighter(r,ImageChops.lighter(g,b))
 return ImageOps.colorize(peak.point(lambda v:min(255,gain*v)),'#101723','#ffbd64')
def label(im,x,y,s,size=24,c='#f4f7fb'):
 ImageDraw.Draw(im).text((x,y),s,font=ImageFont.load_default(size=size),fill=c)
def board(w,h,title,sub):
 sheet=Image.new('RGB',(w,h),'#111d30')
 label(sheet,28,22,title,32);label(sheet,28,70,sub,21,'#afc8e0')
 return sheet
gold='#ffd28b'
review={}
for mode,(im,ls),old,(draft,_) in zip(boxes,final,[A,C],preview):
 im.save(out/(mode+'-rgba.png'))
 x,y,r,b=boxes[mode];w=r-x;h=b-y
 sheet=board(w*2+84,h+190,'SHIELDBEARER     /     '+('PORTRAIT' if mode=='portrait' else 'BATTLE    +    IDLE'),'111    /    Hair23    +    Face01    +    Beard01    /    Offline reconstruction')
 for i,pic in enumerate([old,im]):
  xx=28+i*(w+28)
  label(sheet,xx,116,['A    Original','B    Silver & gold    /    BC3 reload'][i],26,gold if i else '#f4f7fb')
  sheet.paste(flat(pic.crop(boxes[mode])),(xx,160))
 sheet.save(out/(mode+'-AB.png'))
 review[mode]=dict(layers=ls,changedBox=diff(old,im),draftToReloadMAE=ImageStat.Stat(ImageChops.difference(flat(im),flat(draft)),channel(im)).mean)
sheet=board(1824,1850,'DETAILS     /     01','Original     /     Integrated candidate     /     Absolute difference, 3x gain')
for i,s in enumerate(['A    Original','B    Reloaded','Change map']):label(sheet,24+i*600,122,s,25,gold if i else '#ffffff')
for j,(a,b,box,desc) in enumerate([(A,final[0][0],(340,212,768,693),'Hair23    /    Face01'),(A,final[0][0],(324,645,1116,1173),'Plate edges    /    shield motif'),(C,final[1][0],(874,200,1224,550),'Idle    /    head and collar')]):
 top=[170,902,1360][j]
 if j==2:box=(845,203,1285,533)
 width=576;height=round(width*(box[3]-box[1])/(box[2]-box[0]))
 label(sheet,24,top,desc,20,'#abc4de')
 for i,pic in enumerate([flat(a),flat(b),heat(a,b,3)]):
  sheet.paste(pic.crop(box).resize((width,height),Image.Resampling.LANCZOS),(24+i*600,top+34))
sheet.save(out/'details.png')
sheet=board(1824,1500,'INSPECTION     /     02','Detail loss after block compression    /    Identical geometry and sampling in each column')
for i,s in enumerate(['Art before encoding','BC3 reload','Compression error    /    10x']):label(sheet,24+i*600,122,s,25,gold if i==1 else '#ffffff')
for j,(idx,box,title) in enumerate([(0,(754,789,1104,1019),'Shield    /    fine ornament'),(1,(1134,540,1474,770),'Battle shield    /    reduced detail'),(1,(604,745,949,971),'Gauntlet    /    sword grip')]):
 a,b=preview[idx][0],final[idx][0];top=172+433*j
 label(sheet,24,top,title,20,'#abc4de')
 for i,pic in enumerate([flat(a),flat(b),heat(a,b,10)]):
  sheet.paste(pic.crop(box).resize((576,round(576*(box[3]-box[1])/(box[2]-box[0]))),Image.Resampling.LANCZOS),(24+i*600,top+32))
sheet.save(out/'compression.png')
probes={}
for key in ['hair','eye','base','shade']:
 prev=colors[key];colors[key]=(95,46,125,255)
 probes[key]=[diff(v[0],w[0]) for v,w in zip(final,render(hair))]
 assert all(probes[key])
 colors[key]=prev
assert digest(save)==before
(out/'verification.json').write_text(json.dumps(dict(sourceRenderer=digest(Path(__file__).with_name('task024_assemble.py')),saveUnchanged=True,streams=hashes,encoding=stats,changed=changed,baseline=baseline,reloaded=loaded,checks=probes,views=review,skin=skinlog,art={m:digest(out/(m+'-v1.png')) for m in boxes}),indent=2))
print('verified',len(loaded),len(changed),sum(map(len,neighbours.values())),flush=True)
