"""Build the two S2 files over CP012. All other CP012 files are exact copies."""
from task035_base import *
verify(cp,proof['jointSHA256']);use(cp)
def painted(k):return Image.open(out/('paint-'+idfile(k))).convert('RGBA')
targets={};positions={}
for tag,i,ks in entries():
 if tag[1]=='F':
  y=8
  for k in ks:
   if not k:continue
   b=painted(k).getbbox()
   positions[k]=(8,y);y+=b[3]-b[1]+15
  print(tag,i,y,flush=True)
 else:
  for k in ks:
   if k:targets[k]=painted(k)
positions.update({'S2:1560':(4,3),'S2:2247':(4,52),'S2:1271':(136,52),'S2:2124':(4,101)})
for k in read(out/'dynamic.json'):targets[k]=painted(k)
for k,im in targets.items():assert im.size==get(k)[0].size
q=(here/'task032_build.py').read_text('utf-8-sig')
def safe(im):return alpha(im)
exec(q[q.index('cp26='):q.index("for a in ['R','S2']:")])
a='S2';blob=bytearray(streams[a].read_bytes());patches=[];additions[a]=[]
for (idx,tid),ks in groups.items():
 assert idx==a
 encode(a,tid,ks,blob,patches)
 st=o(f'{a}:{tid}').read().m_StreamData
 additions[a].append((st.offset,bytes(blob[st.offset:st.offset+st.size])))
del blob
def shift_mesh(put):
 byAtlas={}
 for k,(x,v) in shifts.items():
  y=-v;s=o(k).read();rd=s.m_RD;aid=records[k]['atlas']
  if aid not in byAtlas:byAtlas[aid]=o(f'S2:{aid}').read()
  at=dict(byAtlas[aid].m_RenderDataMap)[s.m_RenderDataKey]
  for pt in (rd.textureRect,rd.textureRectOffset,at.textureRectOffset):
   pt.x+=x;pt.y+=y
  at.atlasRectOffset.x-=x;at.atlasRectOffset.y-=y
  at.uvTransform.y-=x;at.uvTransform.w-=y
  vd=rd.m_VertexData;data=bytearray(vd.m_DataSize)
  assert vd.m_Channels[0].dimension==3 and vd.m_Channels[0].offset==0
  for j in range(vd.m_VertexCount):
   p,q,z=struct.unpack_from('<fff',data,j*12)
   assert z==0
   struct.pack_into('<ff',data,j*12,p+x/s.m_PixelsToUnits,q+y/s.m_PixelsToUnits)
  vd.m_DataSize=bytes(data);put(s)
 for atlas in byAtlas.values():put(atlas)
keys=list(positions);slots=list(positions.values());targets={k:painted(k) for k in keys}
oldmasks={k:mask(k) for k in keys}
assert set(records[k]['atlas'] for k in keys).isdisjoint(records[k]['atlas'] for k in shifts)
exec(q[q.index("q=(here/'task029"):q.index('exec(codec)')])
exec(codec.replace(' for aid,ks in groups.items():',' shift_mesh(put)\n for aid,ks in groups.items():'))
build('S2')
report.update(shifts=shifts,batch=batch,dynamic=read(out/'dynamic.json'))
for n,h in proof['jointSHA256'].items():
 if n in report['files']:continue
 shutil.copyfile(cp/n,package/n);assert digest(package/n)==h
 report['files'][n]=dict(before=h,candidate=h,restored=h)
assert {n:v['before'] for n,v in report['files'].items()}==proof['jointSHA256']
(out/'build.json').write_text(json.dumps(report,indent=2))
print('build OK')
