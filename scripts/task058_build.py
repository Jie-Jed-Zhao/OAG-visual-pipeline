from task058_plan import *
a=read(out/'allow.json')
q=src('029')
exec(q[q.index('def sha('):q.index('def build(')])
def metadata(put):
 atlas=o('S2:7042').read()
 for k,p in a['slots'].items():
  s=o(k).read();rd=s.m_RD;at=dict(atlas.m_RenderDataMap)[s.m_RenderDataKey]
  x,y,X,Y=p['rect'];w=X-x;h=Y-y;l,b=p['origin']
  rect(rd.textureRect,l,b,w,h);xy(rd.textureRectOffset,l,b)
  rect(at.textureRect,x,y,w,h);xy(at.textureRectOffset,l,b);xy(at.atlasRectOffset,x-l,y-b)
  at.uvTransform.y=512+x-l;at.uvTransform.w=512+y-b
  vd=rd.m_VertexData;data=bytearray(vd.m_DataSize)
  assert vd.m_Channels[0].dimension==3 and vd.m_Channels[0].offset==0 and s.m_Pivot.x==s.m_Pivot.y==.5
  corners=[(l,b),(l,b+h),(l+w,b+h),(l+w,b)]
  for j in range(vd.m_VertexCount):
   u,v=corners[j%4];struct.pack_into('<fff',data,j*12,(u-512)/s.m_PixelsToUnits,(v-512)/s.m_PixelsToUnits,0)
  vd.m_DataSize=bytes(data);rd.m_IndexBuffer=list(struct.pack('<6H',0,1,2,2,3,0))+[0]*(len(rd.m_IndexBuffer)-12)
  sub,=rd.m_SubMeshes;sub.vertexCount=4;sub.indexCount=6
  put(s)
 put(atlas)
def decode(raw,w,h):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(raw,w,h),'raw','BGRA')
def regions(t):
 tex=o(t).read();sz=tex.m_Width,tex.m_Height
 guard=Image.new('L',sz);active=guard.copy();full=guard.copy()
 for entry in a['entries'][t]:
  if not set(entry['users'])&set(a['groups'][t]):guard.paste(255,entry['rect'])
 for k in a['groups'][t]:
  box=a['slots'].get(k,a['before'][k])['rect']
  if k in a.get('halo',{}):box=a['halo'][k]
  active.paste(255,box)
  if k not in a['rgb']:full.paste(255,box)
 assert not ImageChops.multiply(active,guard).getbbox()
 return active,full,guard
def blocks(t):
 active,full,guard=regions(t)
 w,h=active.size;pos=o(t).read().m_StreamData.offset
 for level in a['levels']:
  mw,mh=w>>level,h>>level;sz=mw//4,mh//4
  def down(im,size):return im.resize(size,Image.Resampling.BOX).point(lambda v:255 if v else 0)
  blocked=down(down(guard,(mw,mh)).filter(ImageFilter.MaxFilter(3)),sz)
  valid=ImageChops.subtract(down(active,sz),blocked)
  yield pos,mw,mh,valid.tobytes(),down(full,sz).tobytes()
  pos+=mw*mh
def encode(t,patches):
 tex=o(t).read();w,h=tex.m_Width,tex.m_Height;st=tex.m_StreamData
 assert tex.m_TextureFormat==12 and st.path==orig[t[:2]].name and tex.m_MipCount>=5
 with (pkg/st.path).open('rb') as f:f.seek(st.offset);raw=f.read(st.size)
 canvas=decode(raw[:w*h],w,h)
 for k in a['groups'][t]:
  if k in a.get('halo',{}):canvas.paste((0,0,0,0),a['halo'][k])
  slot=a['slots'].get(k)
  x,y,X,Y=slot['rect'] if slot else a['before'][k]['rect']
  l,b=slot['origin'] if slot else [u-v for u,v in zip([x,y],a['before'][k]['translation'])]
  tile=ImageOps.flip(art(k)).crop((l,b,l+X-x,b+Y-y))
  if k in a['rgb']:
   canvas.paste(tile,(x,y),alpha(tile).point(lambda v:255 if v else 0))
  else:
   rgb=tile.convert('RGB');edge=rgb.filter(ImageFilter.MaxFilter(5));edge.paste(rgb,mask=alpha(tile).point(lambda v:255 if v else 0))
   edge.putalpha(alpha(tile));canvas.paste(edge,(x,y))
 stats=[]
 for pos,mw,mh,valid,full in blocks(t):
  resized=canvas.resize((mw,mh),Image.Resampling.BOX)
  bc=etcpak.compress_bc3(resized.tobytes(),mw,mh)
  fixed=0
  if 'colorCorrection' in a:
   from task058_color import refine
   bc,fixed=refine(resized,bc,mw,mh,valid)
  before=raw[pos-st.offset:pos-st.offset+mw*mh];after=bytearray(before);counts=[0,0]
  assert len(before)==len(bc)==mw*mh
  for j,ok in enumerate(valid):
   if not ok:continue
   l=j*16+(0 if full[j] else 8);r=(j+1)*16
   if before[l:r]==bc[l:r]:continue
   patches.append((pos+l,bc[l:r]));after[l:r]=bc[l:r];counts[bool(full[j])]+=1
  decoded=decode(bytes(after),mw,mh)
  stats.append(dict(refined=fixed,offset=pos,rgb=counts[0],bc3=counts[1],alphaMAE=ImageStat.Stat(ImageChops.difference(alpha(resized),alpha(decoded))).mean[0]))
 return stats
if __name__=='__main__':
 assert not dest.exists()
 verify(pkg,D);init()
 assert a['parent']==D and all(digest(out/idfile(k))==h for k,h in a['design'].items())
 report=dict(files={},allow=digest(out/'allow.json'),textures={})
 package=dest;changes={'S1':[],'S2':[]};meta=[]
 def put(obj):
  ob=obj.object_reader;raw=ob.get_raw_data();obj.save();assert len(ob.data)==len(raw)
  meta.append((ob.byte_start,ob.data))
 for t in a['groups']:report['textures'][t]=encode(t,changes[t[:2]])
 metadata(put)
 log('预编码通过，开始写独立候选。若中断先核对 build.json 与 package。')
 package.mkdir()
 for idx in ('S1','S2'):
  commit_copy(pkg/orig[idx].name,changes[idx])
  if idx=='S2':commit_copy(pkg/'sharedassets2.assets',meta)
 for n in D.keys()-report['files'].keys():
  shutil.copyfile(pkg/n,dest/n);report['files'][n]=dict(before=D[n],candidate=D[n],restored=D[n])
 assert {n:v['restored'] for n,v in report['files'].items()}==D
 verify(dest,{n:v['candidate'] for n,v in report['files'].items()})
 dump(out/'build.json',report);log('候选产出，下一步独立 audit。')


