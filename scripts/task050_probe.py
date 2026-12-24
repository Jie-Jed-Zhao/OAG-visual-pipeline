from task050_base import *
import re
load(parent);style(3)
for aid in sorted(set(r['atlas'] for r in read(rep/'mapping.json')['records'].values())):
 ks=[k for k,r in read(rep/'mapping.json')['records'].items() if r['atlas']==aid]
 tex=o('S2:'+str(read(rep/'mapping.json')['records'][ks[0]]['texture'])).read()
 print(aid,len(ks),len(o('S2:'+str(aid)).read().m_RenderDataMap),tex.m_Width,tex.m_Height)
hits={};heads=[ref('F',i) for i in range(1,15)]
for a in ('S2','S1','R'):
 file=files[a];ix=0 if a=='S2' else next((i for i,x in enumerate(file.externals,1) if x.path.lower().endswith('sharedassets2.assets')),None)
 print(a,ix,flush=True)
 if ix is None:continue
 lookup={struct.pack('<iq',ix,int(k[3:])):k for k in [*allowed,*heads,'S2:3266',rootid('F',14)]}
 regex=re.compile(b'|'.join(map(re.escape,lookup)))
 for pid,obj in file.objects.items():
  if obj.type.name in ('Texture2D','AudioClip','Mesh'):continue
  for m in regex.finditer(obj.get_raw_data()):
   if m.start()%4==0:hits.setdefault(lookup[m.group()],[]).append([a+':'+str(pid),obj.type.name,m.start()])
print([(k,len(v),v[:5]) for k,v in hits.items() if k in heads[-2:]+['S2:1716','S2:3266']],flush=True)
dump(out/'refs.json',hits)
k='S2:1855';im=get(k)[0];head=alpha(cached('S1:1796')).resize(im.size);bm=alpha(im);mesh=mask(k)
for y in range(419,523,4):
 print(y,max(x for x in range(450,580) if head.getpixel((x,y))>=128),*[next((x for x in range(510,590) if a.getpixel((x,y))>=128),None) for a in [bm,mesh]])
grid([('MB09',still('Shield',23,7,9).crop((570,480,760,700)),'#17ef92'),('mesh',mesh.convert('RGB').crop((449,378,599,551)),'black')],300,348,2,out/'joint.png')
print({i:set(k.split('/')[0] for k in x) for i,x in read(rep/'mapping.json')['branches'].items()})
