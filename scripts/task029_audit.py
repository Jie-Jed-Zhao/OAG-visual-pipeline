"""Check packaged binary ranges against the frozen original backup."""
from task029_install import backup,art,pkg,original,companion
from pathlib import Path
import UnityPy,json,hashlib
assert __debug__
v=json.loads((art/'final/verification.json').read_text())
evidence={}
for index,name,tids in [('R','resources.assets',[234]),('S1','sharedassets1.assets',[59]),('S2','sharedassets2.assets',[101,110,117,119])]:
 path=backup/name if index!='R' else companion
 old=UnityPy.load(path.read_bytes()).file
 wanted={int(k.split(':')[1]) for k in v['slots'] if k.startswith(index+':')}
 atlas={r['atlas'] for k,r in v['slots'].items() if k.startswith(index+':')}
 if index!='R':
  new=UnityPy.load((pkg/name).read_bytes()).file
  assert new.objects.keys()==old.objects.keys()
  changed={i for i,o in old.objects.items() if o.get_raw_data()!=new.objects[i].get_raw_data()}
  assert changed==wanted|atlas
  for i in atlas:
   x=old.objects[i].read();y=new.objects[i].read()
   assert len(x.m_RenderDataMap)==len(y.m_RenderDataMap)
   for (k,r),(kk,rr) in zip(x.m_RenderDataMap,y.m_RenderDataMap):
    assert k==kk
    if not any(k==old.objects[j].read().m_RenderDataKey for j in wanted):
     assert repr(r)==repr(rr)
 stream=name+'.resS';ranges=[]
 for i in tids:
  t=old.objects[i].read();st=t.m_StreamData
  assert st.path==stream
  ranges.append((st.offset,st.offset+st.size,t.m_Name))
 with (pkg/stream).open('rb') as a,(backup/stream).open('rb') as b:
  pos=0
  for start,end,title in sorted(ranges)+[((pkg/stream).stat().st_size,(pkg/stream).stat().st_size,'')]:
   assert start>=pos
   while pos<start:
    n=min(2**22,start-pos);assert a.read(n)==b.read(n);pos+=n
   a.seek(end);b.seek(end);pos=end
  assert not a.read() and not b.read()
 evidence[index]=dict(sprites=sorted(wanted),atlases=sorted(atlas),allowedTextures=ranges)
 print(index,ranges,flush=True)
(art/'final/scope.json').write_text(json.dumps(evidence,indent=2))
