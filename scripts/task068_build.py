from task068_plan import *
import etcpak,texture2ddecoder,zlib
out=work;package=target
a=read(work/'allow.json');fit=read(logdir/'fit.json')
q=src('029');exec(q[q.index('def sha('):q.index('def build(')])
q=src('058_build');exec(q[q.index('def decode('):q.index("if __name__")])
def edits():return [meshdata(k) for k in a['meta']]
def art(k):return Image.open(work/'native'/idfile(k)).convert('RGBA')
# Local additions must not trigger re-encoding of the entire hairstyle.
originalRegions=regions
def regions(t):
 active,full,g=originalRegions(t)
 active.paste(0,(0,0,*active.size))
 for k in a['groups'][t]:
  v=a['before'][k];x,y=v['translation'];h=v['size'][1]
  mask=ImageChops.difference(get(k)[0],art(k))
  delta=Image.new('L',mask.size)
  for c in mask.split():delta=ImageChops.lighter(delta,c)
  delta=delta.point(lambda v:255 if v else 0)
  l,b,r,u=v['rect']
  active.paste(ImageOps.flip(delta).crop((l-x,b-y,r-x,u-y)),(l,b))
 return active,full,g
def meshdata(k):
 obj=o(k);s=obj.read();rd=s.m_RD;vd=rd.m_VertexData;data=bytearray(vd.m_DataSize)
 g=a['before'][k];x,y,u,v=g['rect'];i,j=g['translation'];cx,cy=[z/2 for z in g['size']]
 assert s.m_Pivot.x==s.m_Pivot.y==.5 and vd.m_Channels[0].dimension==3 and vd.m_Channels[0].offset==0
 corners=[(x,y),(x,v),(u,v),(u,y)]
 for idx in range(vd.m_VertexCount):
  l,b=corners[idx%4];struct.pack_into('<fff',data,idx*12,(l-i-cx)/s.m_PixelsToUnits,(b-j-cy)/s.m_PixelsToUnits,0)
 vd.m_DataSize=bytes(data);rd.m_IndexBuffer=list(struct.pack('<6H',0,1,2,2,3,0))+[0]*(len(rd.m_IndexBuffer)-12)
 sub,=rd.m_SubMeshes;sub.vertexCount=4;sub.indexCount=6
 raw=obj.get_raw_data();s.save();assert len(obj.data)==len(raw)
 return obj.byte_start,obj.data
if __name__=='__main__':
 assert not package.exists()
 assert a['parent']==F and all(digest(work/'native'/idfile(k))==h for k,h in a['design'].items())
 verify(pkg,F);load6(pkg);assert scan(a['groups'])==a['entries']
 report=dict(files={},textures={},allow=digest(work/'allow.json'))
 meta=[meshdata(k) for k in a['meta']];patches67=[]
 for t in a['groups']:
  report['textures'][t]=encode(t,patches67)
 print('encoded',len(patches67),flush=True)
 package.mkdir()
 commit_copy(pkg/'sharedassets2.assets.resS',patches67);commit_copy(pkg/'sharedassets2.assets',meta)
 for n in F.keys()-report['files'].keys():
  shutil.copyfile(pkg/n,package/n);report['files'][n]=dict(before=F[n],candidate=F[n],restored=F[n])
 assert {n:r['restored'] for n,r in report['files'].items()}==F
 verify(package,{n:r['candidate'] for n,r in report['files'].items()})
 put(work/'build.json',report)
 mark('built, validation pending',[work/'build.json',*work.glob('*.undo'),*package.iterdir()],'audit.py')
