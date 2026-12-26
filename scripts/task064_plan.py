from task064_base import *
import re
def scanR(groups):
 q=src('058_plan');env=globals().copy()
 exec(q[q.index('def scan('):q.index('def art(')].replace("['S1','S2']","['R']"),env)
 return env['scan'](groups)
def consumers():
 hits=[]
 for idx,f in files.items():
  ids=[0] if idx=='R' else [i+1 for i,x in enumerate(f.externals) if Path(x.path).name=='resources.assets']
  for pid,obj in f.objects.items():
   if obj.type.name not in ('MonoBehaviour','SpriteRenderer','AnimationClip','GameObject','MeshRenderer','SpriteAtlas','Material','RawImage'):continue
   data=obj.get_raw_data()
   for i in ids:
    for code in [3001,223]:
     ptr=struct.pack('<iq',i,code);p=data.find(ptr)
     while p>=0:
      if p%4==0:hits.append([str(code),idx+':'+str(pid),obj.type.name,p])
      p=data.find(ptr,p+1)
 return hits
def prepare():
 init(pkg);g=geo(robe);org,s,mesh=get(robe);im=Image.open(work/idfile(robe)).convert('RGBA')
 assert im.tobytes()==alternatives()['B'].tobytes() and im.size==org.size==(1300,1300)
 prod=org.copy();box0=(681,600,952,840);prod.paste(im.crop(box0),box0)
 print('near abs',ImageStat.Stat(ImageChops.difference(im.convert('RGB'),org.convert('RGB')).crop((0,0,680,1300)),alpha(org).crop((0,0,680,1300))).mean)
 prod.save(work/'native.png')
 assert set(mesh.m_UV0)=={(0.,0.)} and g['pivot']==[.5,.5] and g['ppu']==100
 raw=o(robe).get_raw_data();vd=bytes(s.m_RD.m_VertexData.m_DataSize);offset=raw.index(vd);assert raw.count(vd)==1
 coords=[(x*100+650,y*100+650) for x,y,z in mesh.m_Vertices]
 shifts={3:20,4:20,5:20,6:20,7:19,8:19,10:6,11:4}
 moved=coords.copy();patch=[]
 for i,dx in shifts.items():
  x,y=coords[i];val=struct.unpack_from('<f',vd,12*i)[0]
  assert abs(x-650-100*val)<1e-4
  new=struct.pack('<f',val+dx/100);patch.append([o(robe).byte_start+offset+12*i,new.hex()])
  moved[i]=(struct.unpack('<f',new)[0]*100+650,y)
 mask=Image.new('L',im.size)
 for group in mesh.get_triangles():
  for tri in group:
   def cross(v):
    (x,y),(u,w),(l,b)=[v[i] for i in tri];return (u-x)*(b-y)-(l-x)*(w-y)
   assert cross(moved)*cross(coords)>0,(tri,cross(moved),cross(coords))
   ImageDraw.Draw(mask).polygon([moved[i] for i in tri],255)
 def miss(m):
  d=ImageChops.subtract(alpha(prod),m)
  return [d.getbbox(),sum(d.histogram()[128:]),sum(d.histogram()[16:])]
 fit=dict(before=miss(meshmask(robe)),after=miss(ImageOps.flip(mask)),triangleWinding=True,shifts=shifts,vertexCount=len(coords))
 print(fit,flush=True)
 t='R:223';groups={t:[robe]};entries=scanR(groups)
 print(len(entries[t]))
 hits=consumers();print(len(hits))
 assert sum(e['users']==[robe] for e in entries[t])==1
 assert all(not overlap(g['rect'],e['rect']) for e in entries[t] if robe not in e['users'])
 assert [k for k,v in rows.items() if robe in str(v)]==['S1:44428']
 tex=o(t).read()
 extra={k for v in rows.values() for j in ['M','F'] for k in (v.get(j) or []) if isinstance(k,str) and k in inv['sprites']}
 extra.update(k for e in entries[t] for k in e['users'])
 extra.update(k for k in costume if k)
 extra.update(k for k,v in inv['sprites'].items() if k.startswith('R:') and 'Armor_' in v[0])
 controls={};baseline=read(old/'audit.json')['fingerprints']
 for k in order(extra):
  if k in baseline:controls[k]=baseline[k];continue
  if len(textures)>4:textures.clear()
  tile=get(k)[0];controls[k]=[pixels[k],hashlib.sha256(alpha(tile).tobytes()).hexdigest()]
 print('extra',len(extra),len(extra-baseline.keys()))
 put(logdir/'dependencies.json',dict(controls=controls,hits=hits,slots=costume,fit=fit,texture=[tex.m_Width,tex.m_Height,tex.m_TextureFormat,tex.m_MipCount],consumerHash=digestBytes(o('S1:44428').get_raw_data())))
 assert fit['after'][2]==0
 put(work/'allow.json',dict(parent=F,companion=proof['companionSHA256'],mapping={robe:['Mage','garment','063 B only']},groups=groups,before={robe:g},entries=entries,design={robe:digest(work/'native.png')},meta=[robe],patch=patch,slots={},rgb=[],levels=list(range(5)),colorCorrection=digest(here/'task058_color.py'),dependencies=digest(logdir/'dependencies.json')))
 mark('Mage B native and preflight',[work/'native.png',work/'allow.json',logdir/'dependencies.json'],'build.py')
def digestBytes(v):return hashlib.sha256(v).hexdigest()
if __name__=='__main__':prepare()
