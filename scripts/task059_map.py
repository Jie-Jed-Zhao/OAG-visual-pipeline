from task059_base import *
def mapping():
 old=read('reports/task055/map.json')['inventory'];result={};staticIDs=set();battleIDs=set()
 for i in range(1,48):
  ref0=ref('H',i);r=rows[ref0];raw=o(ref0).get_raw_data()
  def ptr(k):return struct.pack('<iq',6 if k and k.startswith('S1:') else 0,int(k[3:]) if k else 0)
  p=raw.index(ptr(rootid('H',i)))+12
  pieces=[]
  for g,(nf,nb) in zip('MF',[r['frontBack'][:2],r['frontBack'][2:]]):
   ks=r[g];n=g+'H%02d'%i
   block=struct.pack('<i',nf)+b''.join(map(ptr,ks[:nf]))+ptr(ks[nf])+struct.pack('<i',nb)+b''.join(map(ptr,ks[nf+1:]))
   pieces.append([block[:4+nf*12],block[4+nf*12:16+nf*12],block[16+nf*12:]])
   if not any(ks):continue
   v=old[g+'H'+str(i)]
   assert v['static']==list(filter(None,ks)) and v['battle']==list(filter(None,dynamic('H',i).values()))
   assert (n in names)==(not v['staticChanged'] and not v['selected'])
   rt=rootid('H',i);go=o(rt).read();b=go.m_Component[1].component.deref().get_raw_data()
   count=struct.unpack_from('<i',b,32)[0];rr=[f'S2:{x}' for f,x in struct.iter_unpack('<iq',b[36:]) if x]
   render={}
   for u,k in dynamic('H',i).items():
    sp=o(u).read();z=sp.m_SortingOrder
    assert sp.m_Sprite.m_PathID==int(k[3:])
    role0=('hair' if z in (0,1,102) or z>=120 else 'shade') if u in rr else None
    render[u]=dict(sprite=k,order=z,tint=role0,uses=[t for t,tr0 in trees.items() if k in tr0.get('renderers',{}).values()])
   result[n]=dict(row=ref0,gender=r['gender'],root=rt,consumers=[w for w,x in rows.items() if rt in x.get('roots',[])],static=ks,battle=render,tintRefs=rr,count=count)
   if n in names:
    assert not v['battleChanged']
    staticIDs.update(v['static']);battleIDs.update(v['battle'])
    print(n,count,rr,[(u,inv['sprites'][v0['sprite']][0]) for u,v0 in render.items()],flush=True)
  block=b''.join(x for pair in zip(*pieces) for x in pair)
  assert raw[p:p+len(block)]==block,(i,raw[p:].hex(),block.hex())
  p+=len(block)
  assert r['gender']==struct.unpack_from('<i',raw,p+4)[0]
 assert len(result)==56
 for n,d0 in result.items():
  if n not in names:assert not staticIDs.intersection(d0['static']) and not battleIDs.intersection(v['sprite'] for v in d0['battle'].values())
 uses={k:[(w,g) for w,x in rows.items() for g in 'MF' if k in x.get(g,[])] for k in sorted(staticIDs)}
 print(len(staticIDs),len(battleIDs),[v for v in uses.values() if len(v)!=1],flush=True)
 return dict(parent=P,inventory=result,uses=uses,static=sorted(staticIDs),battle=sorted(battleIDs))
if __name__=='__main__':
 init(parent/'package');m=mapping();bind(rep/'map.json',m)
 print(inv.keys(),len(set(m['static']+m['battle'])-read(parent/'audit.json')['fingerprints'].keys()))



