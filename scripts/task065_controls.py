from task065_audit import *
def control():
 m=read(logdir/'map.json')['inventory'];refs={};data={}
 for row in m.values():
  for label in ['row','renderer','root','component']:
   k=row[label];data[k]=sha(o(k).get_raw_data())
  if row['logical'] in ['MB'+str(i) for i in nums]:refs[int(row['row'][3:])]=[]
 for idx,f in files.items():
  for fid in ([0] if idx=='S2' else [j+1 for j,x in enumerate(f.externals) if Path(x.path).name=='sharedassets2.assets']):
   pat=re.compile(b'(?=('+b'|'.join(re.escape(struct.pack('<iq',fid,x)) for x in refs)+b'))')
   for pid,obj in f.objects.items():
    if obj.type.name!='MonoBehaviour':continue
    for hit in pat.finditer(obj.get_raw_data()):
     if hit.start()%4==0:refs[struct.unpack('<iq',hit[1])[1]].append([idx+':'+str(pid),hit.start()])
 atlas=o('S2:7012').read()
 controls={str(k):sha(str(v).encode()) for k,v in atlas.m_RenderDataMap if k not in [o(x).read().m_RenderDataKey for x in a['slots']]}
 return dict(graph=data,logicalRefs=refs,controls=controls,mage=sha(o(robe).get_raw_data()))
if __name__=='__main__':
 load6(pkg);pre=control();load6(target);post=control();print(pre['logicalRefs'],len(pre['controls']),len(pre['graph']))
 assert pre==post
 put(logdir/'controls.json',dict(parent=F,candidate=candidate,**post))
 mark('consumer and atlas controls',[logdir/'controls.json'],'finish.py','offline only')
