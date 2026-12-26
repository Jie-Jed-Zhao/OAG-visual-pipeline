from task055_plan import *
switch(cp)
for i in sorted(set(sum(batch.values(),[]))):
 go=o(rootid('H',i)).read()
 raw=go.m_Component[1].component.deref().get_raw_data()
 refs=[f'S2:{pid}' for file,pid in struct.iter_unpack('<iq',raw[36:]) if pid]
 print(i,refs,read(rep/'map.json')['inventory']['MH'+str(i)]['battleChanged'])
 for u,k in dynamic('H',i).items():
  if u in refs:print(k,get(k)[0].getbbox(),roles.get(u))
for tag,i,ks in entries():
 for k in ks[1::3]:
  if k:
   im=get(k)[0];print(tag,i,k,im.size,im.getbbox(),records[k]['texture'],records[k]['translation'])
   textures.clear()
print([(r,u,k) for r,t in trees.items() for u,k in t.get('renderers',{}).items() if k in {v for i in (6,8,9) for v in dynamic('H',i).values()}])
print(rows[ref('H',5)])
