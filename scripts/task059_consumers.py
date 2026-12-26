from task059_audit import *
import re
init(parent/'package')
expected={k:inventory[n]['row'] for n in names for k in inventory[n]['static'] if k}
expected.update({v['sprite']:u for n in names for u,v in inventory[n]['battle'].items()})
keys=set(expected)|{inventory[n]['row'] for n in names}|{inventory[n]['root'] for n in names}
hits=collections.defaultdict(list)
for index,f in files.items():
 indices=[0] if index=='S2' else [j for j,x in enumerate(f.externals,1) if Path(x.path).name=='sharedassets2.assets']
 for idx in indices:
  pattern=re.compile(re.escape(struct.pack('<i',idx))+b'(..\x00{6})',re.S)
  for pid,obj0 in f.objects.items():
   typ=obj0.type.name
   if typ not in ('MonoBehaviour','SpriteRenderer','MeshRenderer','AnimationClip','GameObject'):continue
   raw=obj0.get_raw_data()
   for h in re.finditer(b'(?='+pattern.pattern+b')',raw,re.S):
    if h.start()%4:continue
    k='S2:'+str(int.from_bytes(h[1],'little'))
    if k in keys:hits[k].append([index+':'+str(pid),typ,h.start()])
extra={k:v for k,v in hits.items() if k not in expected or [item[0] for item in v]!=[expected[k]]}
print('missing',expected.keys()-hits.keys(),'extra',len(extra),list(extra.items())[:8])
print('other',[(k,v) for k,v in extra.items() if k in expected][:5])
bind(rep/'consumers.json',dict(parent=P,candidate=F,expected=expected,alignedCandidates=hits))
