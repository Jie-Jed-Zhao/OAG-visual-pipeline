"""Reload and independently verify CP013 reconstruction and decoded native sprites."""
import task043_render as r
import sys
if __name__=='__main__':
 r.init('r1')
 from task043_render import *
 assert re.fullmatch('v[0-9]+',sys.argv[1])
 dest=out/sys.argv[1];pkg=dest/'package';build=read(dest/'build.json')
 expected=proof['jointSHA256'];filesig={n:v['candidate'] for n,v in build['files'].items()}
 verify(pkg,filesig);assert set(filesig)==set(expected)
 use(cp);targets=set(build['targets'])
 assert targets==set(ab['parts']['body']+['R:3120'])-{'R:1931','R:4121'}
 tex={inv['sprites'][k][2] for k in targets}
 spans=[]
 for k in tex:
  t=o(k).read();p=t.m_StreamData.offset
  for mip in range(min(5,t.m_MipCount)):
   end=p+(t.m_Width>>mip)*(t.m_Height>>mip)
   spans.append((p,end));p=end
 name='resources.assets.resS';undo=dest/(name+'.undo')
 assert digest(undo)==build['files'][name]['undo']
 data=zlib.decompress(undo.read_bytes());buf=bytearray((pkg/name).read_bytes())
 j=end=0
 while j<len(data):
  off,n=struct.unpack_from('<QI',data,j);j+=12
  assert n==8 and off>=end and any(lo<=off and off+8<=hi and (off-lo)%16==8 for lo,hi in spans)
  buf[off:off+8]=data[j:j+8];j+=8;end=off+8
 assert j==len(data) and hashlib.sha256(buf).hexdigest()==expected[name]
 assert all(filesig[k]==h for k,h in expected.items() if k!=name)
 del buf
 protected=read('artifacts/task040/review.json')['protected']
 assert len(protected)==120
 checks={k for k,v in inv['sprites'].items() if v[2] in tex}
 checks.update(protected)
 for key in ['S1:44431','S1:44433','S1:44426']:
  for g in rows[key]['roots']:checks.update(trees[g]['parts']['body'])
  checks.update(k for k in rows[key]['M']+rows[key]['F'] if k)
 checks.update(bow.values())
 # Resolve each atlas once per package. The historical reader otherwise parses
 # the full render data map for each sprite during this broader audit.
 reader=a.code
 reader=reader[reader.index('def sprite('):reader.index('def rgb(')]
 reader=reader.replace('atlas = s.m_SpriteAtlas.deref_parse_as_object()', '''key_atlas=(index,s.m_SpriteAtlas.m_PathID)
        if key_atlas not in cache:cache[key_atlas]=s.m_SpriteAtlas.deref_parse_as_object()
        atlas=cache[key_atlas]''')
 exec(reader,vars(a))
 def sig():
  a.cache={}
  result={}
  for k in sorted(checks,key=lambda k:inv['sprites'].get(k,[None,None,k])[2]):
   if len(textures)>3:textures.clear()
   im=get(k)[0]
   result[k]=[pixels[k],hashlib.sha256(alpha(im).tobytes()).hexdigest()]
   if k in protected:assert protected[k]==pixels[k],k
  return result
 before=sig();use(pkg);after=sig()
 changed={k for k in checks if before[k]!=after[k]}
 print('checks',len(checks),'changed',len(changed),'extra',changed-targets,'missing',targets-changed,flush=True)
 assert changed==targets and all(before[k][1]==after[k][1] for k in checks)
 assert snapshot()==read(out/'start.json')
 dump(dest/'audit.json',dict(build=digest(dest/'build.json'),candidate=filesig,restored=expected,blocks=j//20,protected=len(protected),checked=len(checks),changed=sorted(changed),fingerprints=after,saveUnchanged=True))
 print('PASS')
