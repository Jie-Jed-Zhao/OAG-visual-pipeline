from task047_plan import *
b=read(out/'build.json');a=read(out/'allow.json')
pkg=out/'package';D={n:v['candidate'] for n,v in b['files'].items()}
verify(pkg,D);verify(cp,C)
assert digest(out/'allow.json')==b['allow'] and a['parent']==C and a['roles']==roles
expected=set(a['design'])|set(shifts)
assert expected==set(b['targets'])
assert all(digest(study/idfile(k))==h for k,h in a['design'].items())
switch(cp)
texturesUsed=set(b['stats'])|{k[:3]+str(b['atlas'][str(v['atlas'])]['texture']) for k,v in b['slots'].items()}
meta=set(a['faces'])|{k[:3]+str(v['atlas']) for k,v in b['slots'].items()}
meta.update(shifts)
meta.update('S2:'+str(o(k).read().m_SpriteAtlas.m_PathID) for k in shifts)
priorAlpha={k:alpha(get(k)[0]) for k in shifts}
regions={o(k).byte_start:(k,o(k).byte_size) for k in meta}
spans={}
for k in texturesUsed:
 st=o(k).read().m_StreamData
 spans[k]=(st.offset,st.offset+st.size,st.path)
restored={};counts=collections.Counter()
for n,v in b['files'].items():
 buf=bytearray((pkg/n).read_bytes());end=0
 if 'undo' in v:
  invpath=out/(n+'.undo');assert digest(invpath)==v['undo']
  undo=zlib.decompress(invpath.read_bytes());j=0
  while j<len(undo):
   off,size=struct.unpack_from('<QI',undo,j);j+=12
   assert end<=off and off+size<=len(buf) and j+size<=len(undo)
   if n.endswith('.assets'):
    key,num=regions[off];assert size==num and n[12]==key[1]
   else:
    key,= [k for k,(start,stop,filename) in spans.items() if filename==n and start<=off and off+size<=stop]
    if key in b['stats']:
     assert size==8 and (off-spans[key][0])%16==8 and buf[off:off+8]!=undo[j:j+8]
   counts[key]+=1
   end=off+size;buf[off:end]=undo[j:j+size];j+=size
 restored[n]=hashlib.sha256(buf).hexdigest();del buf
assert restored==C and set(counts)==texturesUsed|meta
for k,v in b['stats'].items():assert counts[k]==sum(m['blocks'] for m in v['mips'])
locks=read('artifacts/task040/review.json')['protected']
old=read('artifacts/task045/audit.json')['fingerprints']
keys=set(old)|set(locks)|expected|{k for k,v in inv['sprites'].items() if v[2] in texturesUsed}
import task047_base as base0;atlas_cache=base0.atlas_cache
for idx in ('S1','S2'):
 for pid,obj0 in files[idx].objects.items():
  if obj0.type.name!='Sprite':continue
  sp=obj0.read();rd=sp.m_RD
  if sp.m_SpriteAtlas:
   at=sp.m_SpriteAtlas
   if at.m_FileID:continue
   if (idx,at.m_PathID) not in atlas_cache:atlas_cache[idx,at.m_PathID]=at.deref_parse_as_object()
   rd=dict(atlas_cache[idx,at.m_PathID].m_RenderDataMap)[sp.m_RenderDataKey]
  if not rd.texture.m_FileID and idx+':'+str(rd.texture.m_PathID) in texturesUsed:keys.add(idx+':'+str(pid))
assert expected & (locks.keys()|old.keys())=={ids('M','B',i)[0] for i in (7,8)}
def scan(folder):
 switch(folder);finger={}
 for k in sorted(keys,key=lambda k:inv['sprites'].get(k,[0,0,k])[2]):
  if len(textures)>4:textures.clear()
  im=get(k)[0];finger[k]=[pixels[k],hashlib.sha256(alpha(im).tobytes()).hexdigest()]
  if k in locks and (folder==cp or k not in expected):assert pixels[k]==locks[k],k
  if k in old and (folder==cp or k not in expected):assert finger[k]==old[k],k
 return finger
before=scan(cp);after=scan(pkg)
actual={k for k in keys if before[k]!=after[k]}
print('delta',expected-actual,actual-expected,flush=True)
assert actual==expected
error={}
for k in keys:
 if k in shifts:
  moved=ImageChops.offset(priorAlpha[k],*shifts[k])
  assert not ImageChops.difference(moved,alpha(get(k)[0])).getbbox(),k
 elif k not in a['faces']:assert before[k][1]==after[k][1],k
 else:
  im,s,m=get(k);target=Image.open(study/idfile(k))
  assert len(list(m.get_triangles())[0])==2
  assert all(abs(x-y)<=2 for x,y in zip(im.getbbox(),target.getbbox())),k
  error[k]=ImageStat.Stat(ImageChops.difference(alpha(im),alpha(target)).crop(target.getbbox())).mean[0]
  assert error[k]<8,(k,error[k])
dump(out/'audit.json',dict(build=digest(out/'build.json'),candidate=D,restored=restored,actual=sorted(actual),checked=len(keys),locks=len(locks.keys()-expected),cp014Regression=len(old.keys()-expected),priorControlsNowTargets=sorted(expected&old.keys()),alphaMAE=error,ranges=counts,fingerprints=after))
print(len(keys),len(actual),max(error.values()))


