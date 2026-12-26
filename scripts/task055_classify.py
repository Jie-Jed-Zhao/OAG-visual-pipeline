from task055_plan import *
roles.update({'S2:6130':'hair','S2:6211':'hair'})
def classify():
 m=read(rep/'map.json');data=m['inventory']
 assert not m['unread']
 allks=[k for v in data.values() if v['selected'] for k in v['static']]
 assert len(allks)==len(set(allks))==41
 links={};eligible=[];prior=[];other=[]
 for i in sorted(set(sum(batch.values(),[]))):
  r=rootid('H',i)
  a,b=[data[g+'H'+str(i)] for g in 'MF']
  assert a['battle']==b['battle'] and a['battleChanged']==b['battleChanged']
  raw=o(r).read().m_Component[1].component.deref().get_raw_data()
  refs=[f'S2:{pid}' for file,pid in struct.iter_unpack('<iq',raw[36:]) if pid]
  links[i]=dict(root=r,refs=refs,consumers=[w for w,row in rows.items() if r in row.get('roots',[])],renderers={})
  for u,k in dynamic('H',i).items():
   rr=o(u).read();assert rr.m_Sprite.m_PathID==int(k[3:])
   assert (u in refs)==(roles[u] in ('shade','hair'))
   uses=[(t,x) for t,tr0 in trees.items() for x,y in tr0.get('renderers',{}).items() if y==k]
   if roles[u]=='hair':
    if k in a['battleChanged']:prior.append(k)
    else:
     assert uses==[(r,u)] and a['selected'] and b['selected'] and links[i]['consumers']==[ref('H',i)]
     assert set(m['shared'][k])=={'MH'+str(i),'FH'+str(i)}
     eligible.append(k)
   else:
    assert k not in a['battleChanged'];other.append(k)
   links[i]['renderers'][u]=dict(sprite=k,role=roles[u],order=rr.m_SortingOrder,uses=uses)
 assert len(set(eligible))==5 and 'S2:1054' in prior
 return dict(parent=C,links=links,eligible=eligible,prior=prior,other=other,static=allks,map=digest(rep/'map.json'))
if __name__=='__main__':
 switch(cp);d0=classify();dump(out/'classification.json',d0)
 print(d0['eligible'],d0['prior'],d0['other'])
 log('first.png 男女 H06/09 首件通过。保留遮眼和后束。分类完成，CP016 已处理 '+str(d0['prior'])+' 禁止重染。待处理 '+str(d0['eligible'])+'。下一步 art。')
