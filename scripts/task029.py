from pathlib import Path
initial=Path('scripts/task027.py').read_text('utf-8-sig').split('raster0=raster')[0].replace("out=root/'artifacts/task027'","out=root/'artifacts/task029'")
exec(initial)
P,pl=portrait(hair)
assert not diff(P,Image.open(prior/'portrait-rgba.png'))
import UnityPy
inputs=out;out=inputs/'final';out.mkdir(exist_ok=True)
package=out/'package';package.mkdir(exist_ok=True)
keys=[k for k,c in pl if k!='R:3709']
keys+=['S2:2001','S2:1204','S2:2152','S2:1442']
slots=[(16,608),(1280,16),(1632,16),(16,896),(1280,432),(16,240),(16,320),(16,16),(16,400),(400,888),(16,16),(16,336)]+[(16,240),(16,320),(16,16),(16,400)]
targets={k:Image.open(inputs/('fit-'+k.replace(':','_')+'.png')).convert('RGBA') for k in keys}
streams.update(orig);textures.clear()
for a in ['R','S2']:assert digest(orig[a])==expected['streams'][a]['original']
assert digest(orig['S1'])==read('artifacts/task028/verification.json')['files'][orig['S1'].name]['before']
old={k:get(k)[0] for k in keys}
oldmasks={k:mask(k) for k in keys}
limited={k:im.copy() for k,im in targets.items()}
for k,im in limited.items():im.putalpha(ImageChops.multiply(alpha(im),oldmasks[k]))

def compose(parts,layers=pl):
 im=Image.new('RGBA',P.size)
 for k,c in layers:
  if k:im.alpha_composite(tint(parts[k] if k in parts else get(k)[0],c).resize(im.size,Image.Resampling.LANCZOS))
 return im
box=(345,211,835,726)
def savehead(im,name):flat(im.crop(box)).save(out/(name+'.png'))
report={'slots':{},'files':{},'atlas':{},'estimateNZD':0}
def sha(x):return hashlib.sha256(x).hexdigest()
def commit_copy(path,changes):
 data=bytearray(path.read_bytes());before=sha(data);end=0;delta=bytearray()
 for off,b in sorted(changes):
  assert off>=end and off+len(b)<=len(data)
  end=off+len(b);delta+=struct.pack('<QI',off,len(b))+data[off:end];data[off:end]=b
 dest=package/path.name;dest.write_bytes(data);assert digest(dest)==sha(data)
 deltafile=out/(path.name+'.undo');deltafile.write_bytes(zlib.compress(delta))
 back=bytearray(dest.read_bytes());undo=zlib.decompress(deltafile.read_bytes());pos=0
 while pos<len(undo):
  off,n=struct.unpack_from('<QI',undo,pos);pos+=12;back[off:off+n]=undo[pos:pos+n];pos+=n
 assert sha(back)==before==digest(path)
 report['files'][path.name]=dict(before=before,candidate=sha(data),restored=sha(back),undo=digest(deltafile),ranges=len(changes))
 return dest
def rect(r,x,y,w,h):r.x=x;r.y=y;r.width=w;r.height=h
def xy(p,x,y):p.x=x;p.y=y
def build(a):
 meta=[];streams_delta=[];groups=collections.defaultdict(list)
 for k in keys:
  if k.startswith(a):groups[records[k]['atlas']].append(k)
 def put(q):
  ob=q.object_reader;raw=ob.get_raw_data();q.save();assert len(ob.data)==len(raw)
  meta.append((ob.byte_start,ob.data))
 for aid,ks in groups.items():
  atlas=o(f'{a}:{aid}').read();tid=records[ks[0]]['texture']
  tex=o(f'{a}:{tid}').read();st=tex.m_StreamData;w=tex.m_Width;h=tex.m_Height
  assert st.path==streams[a].name and tex.m_TextureFormat==12
  with streams[a].open('rb') as f:f.seek(st.offset);raw=f.read(st.size)
  def decode(data,w,h):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(data[:w*h],w,h),'raw','BGRA')
  canvas=decode(raw,w,h);guard=Image.new('L',(w,h));active=guard.copy()
  used=[o(k).read().m_RenderDataKey for k in ks]
  other=0
  for key,rd in atlas.m_RenderDataMap:
   assert rd.texture.m_PathID==tid
   if key not in used:
    other+=1;r=rd.textureRect
    ImageDraw.Draw(guard).rectangle((int(r.x),int(r.y),math.ceil(r.x+r.width),math.ceil(r.y+r.height)),255)
  if not other:canvas=Image.new("RGBA",(w,h))
  for k in ks:
   s=o(k).read();rd=s.m_RD;at=next(v for key,v in atlas.m_RenderDataMap if key==s.m_RenderDataKey)
   im=targets[k];n=im.width;x,y=slots[keys.index(k)]
   l,t,r,b=im.getbbox();l-=4;t-=4;r+=4;b+=4
   ww=r-l;hh=b-t;bottom=n-b;slot=(x,y,x+ww,y+hh)
   assert x+ww<=w and y+hh<=h and not guard.crop(slot).getbbox() and not active.crop(slot).getbbox(),(k,slot)
   tile=im.crop((l,t,r,b)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
   # Spread edge RGB underneath transparency before BC3 encoding.
   rgb=tile.convert('RGB');filled=rgb.filter(ImageFilter.MaxFilter(5))
   filled.paste(rgb,mask=alpha(tile).point(lambda v:255 if v else 0));filled.putalpha(alpha(tile))
   assert not guard.crop((x-2,y-2,x+ww+2,y+hh+2)).getbbox()
   canvas.paste(filled,(x,y));active.paste(255,slot)
   rect(rd.textureRect,l,bottom,ww,hh);xy(rd.textureRectOffset,l,bottom)
   rect(at.textureRect,x,y,ww,hh);xy(at.textureRectOffset,l,bottom);xy(at.atlasRectOffset,x-l,y-bottom)
   at.uvTransform.y=n/2+x-l;at.uvTransform.w=n/2+y-bottom
   vd=rd.m_VertexData;data=bytearray(vd.m_DataSize)
   assert vd.m_Channels[0].dimension==3 and s.m_PixelsToUnits==100 and s.m_Pivot.x==s.m_Pivot.y==.5
   corners=[(l,bottom),(l,n-t),(r,n-t),(r,bottom)]
   for i in range(vd.m_VertexCount):
    vx,vy=corners[i%4];struct.pack_into('<fff',data,i*12,(vx-n/2)/100,(vy-n/2)/100,0)
   vd.m_DataSize=bytes(data)
   rd.m_IndexBuffer=list(struct.pack('<6H',0,1,2,2,3,0))+[0]*(len(rd.m_IndexBuffer)-12)
   sub,=rd.m_SubMeshes;sub.indexCount=6;sub.vertexCount=4
   put(s)
   report['slots'][k]=dict(before=records[k]['bbox'],after=im.getbbox(),slot=slot,atlas=aid,oldVertices=vd.m_VertexCount,activeVertices=4,outsideOldMesh=sum(ImageChops.subtract(alpha(im),oldmasks[k]).histogram()[128:]))
  put(atlas)
  assert not ImageChops.multiply(active,guard).getbbox()
  pos=0;counts=[]
  print(aid,tid,w,h,flush=True)
  for level in range(tex.m_MipCount):
   mw,mh=max(4,w>>level),max(4,h>>level);z=(mw//4,mh//4)
   usedblocks=active.resize(z,Image.Resampling.BOX).point(lambda v:255 if v else 0)
   protected=guard.resize((mw,mh),Image.Resampling.BOX).filter(ImageFilter.MaxFilter(3))
   blocked=protected.resize(z,Image.Resampling.BOX).point(lambda v:255 if v else 0)
   if other and level>=5 and guard.getbbox():blocked=Image.new('L',z,255)
   if not other:usedblocks=Image.new('L',z,255)
   allowed=ImageChops.subtract(usedblocks,blocked)
   tile=canvas.resize((mw,mh),Image.Resampling.BOX)
   data=etcpak.compress_bc3(tile.tobytes(),mw,mh);prev=raw[pos:pos+mw*mh];new=bytearray(prev)
   for i,v in enumerate(allowed.tobytes()):
    if v:new[i*16:i*16+16]=data[i*16:i*16+16]
   assert not ImageChops.multiply(ImageChops.difference(decode(bytes(new),mw,mh),decode(prev,mw,mh)).convert('RGB').convert('L'),protected).getbbox()
   assert all(new[i*16:i*16+16]==prev[i*16:i*16+16] for i,v in enumerate(blocked.tobytes()) if v)
   streams_delta.append((st.offset+pos,bytes(new)));pos+=mw*mh;counts.append(allowed.histogram()[255])
  assert pos==st.size,(pos,st.size)
  report['atlas'][str(aid)]=dict(texture=tid,neighbours=other,blocks=counts)
 path=game/('sharedassets'+a[1]+'.assets')
 dst=commit_copy(path,meta);streams[a]=commit_copy(streams[a],streams_delta)
 files[a]=UnityPy.load(dst.read_bytes()).file
 print(a,report['atlas'],flush=True)
# Only CP009 static armor texture 234. No other CP009 stream dependency.
st=o('R:234').read().m_StreamData
assert records['R:3709']['texture']==234 and st.path==orig['R'].name
with (prior/'package'/orig['R'].name).open('rb') as f:f.seek(st.offset);armor=f.read(st.size)
streams['R']=commit_copy(orig['R'],[(st.offset,armor)])
assert not diff(get('R:3709')[0],Image.open(inputs/'R_3709.png'))
report['armor']=[st.offset,st.size,sha(armor)]
for a in ['S1','S2']:build(a)
textures.clear();pixels.clear()
final,log=portrait(hair);assert log==pl
final.save(out/'portrait.png');savehead(final,'reloaded')
for i,k in enumerate(keys):
 im,s,m=get(k);r=report['slots'][k];r['reloaded']=im.getbbox()
 assert all(abs(u-v)<=2 for u,v in zip(r['reloaded'],r['after'])),(k,r)
 assert len(list(m.get_triangles())[0])==2 and im.getbbox()
 r['alphaMAE']=ImageStat.Stat(ImageChops.difference(alpha(im),alpha(targets[k])).crop(r['after'])).mean[0]
 im.crop(im.getbbox()).save(out/f'layer{i}.png')
assert digest(prior/'package'/orig['R'].name)==expected['streams']['R']['candidate'] and digest(prior/'package'/orig['S2'].name)==expected['streams']['S2']['candidate']
(out/'verification.json').write_text(json.dumps(report,indent=2))
# Read new objects only. Each swap uses CP009 keys from the catalogue.
from copy import deepcopy
def swap(face='S2:7468',hairid='S2:7509',beard=True):
 layers=list(pl)
 if hairid:
  hh=rows[hairid]['M']
  layers[0]=(hh[-1],'hair');layers[4]=(hh[0],'shade')
  layers[-2:]=[(hh[1],'hair'),(hh[2],None)]
 else:
  for i in [0,4,11,12]:layers[i]=(None,None)
 layers[6:10]=list(zip(rows[face]['M'][1:],[None,'eye',None,None]))
 if not beard:layers[10]=(None,None)
 return compose({},layers)
assert not diff(swap(),final)
assert not diff(compose(targets),Image.open(inputs/'B.png'))
for name,facekey,hkey,bkey in [('pair','S2:7469','S2:7487','S2:7446'),('goatee','S2:7468',hair,'S2:7447'),('unadapted','S2:7470','S2:7490','S2:7447')]:
 h=rows[hkey]['M'];fl=rows[facekey]['M'];bd=rows[bkey]['M']
 ls=list(pl);ls[0]=(h[-1],'hair');ls[4]=(h[0],'shade');ls[-2:]=[(h[1],'hair'),(h[2],None)]
 ls[6:10]=list(zip(fl[1:],[None,'eye',None,None]));ls[10]=(bd[0],'hair')
 savehead(compose({},ls),name)
for name,params in [('shaved',dict(beard=False)),('otherhair',dict(hairid='S2:7487')),('otherface',dict(face='S2:7469')),('bald',dict(hairid=None,beard=False))]:
 test=swap(**params);assert diff(test,final);savehead(test,name)
backup=colors.copy();report['probes']={}
for key in backup:
 colors[key]=(55,46,95,255)
 report['probes'][key]=diff(final,swap());assert report['probes'][key]
 colors.update(backup)
colors.update(base=(162,111,79,255),shade=(129,74,54,255),hair=(55,41,67,255),eye=(50,176,241,255))
savehead(swap(),'tint')
colors.update(backup)
report['cropMAE']=ImageStat.Stat(ImageChops.difference(flat(final.crop(box)),flat(compose(targets).crop(box)))).mean
(out/'verification.json').write_text(json.dumps(report,indent=2))
print(report['estimateNZD'],report['cropMAE'])
