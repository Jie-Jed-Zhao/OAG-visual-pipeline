from task047_base import *
study=out
shifts={}
if '--v2' in sys.argv:
 out=study/'v2'
 for i,delta in [(21,(-9,-18)),(35,(-13,-19)),(44,(-7,-14))]:
  for k in ids('F','H',i)[:5 if i==44 else 3]:
   if k:shifts[k]=delta
batch={'MF':[4,7,9],'FF':[4,7,9],'MH':[2,5,7],'FH':[2,7,21,34,35,44],'MB':[7,8]}
def entries():
 for tag,nums in batch.items():
  for i in nums:yield tag,i,ids(*tag,i)
def dynamic(t,i):return trees[rootid(t,i)]['renderers']
def role(t,i,z,k):
 if t=='B':return 'hair'
 if t=='H':
  if z in (100,110):return 'shade'
  if z in (0,120,130 if i==21 else 131):return 'hair'
 if t=='F' and z==(111 if i==9 else 112) and k not in ('S2:2424','S2:2525','S2:2495'):return 'eye'
roles=read('artifacts/task035/roles.json')
for tag,i,ks in entries():
 for u,k in dynamic(tag[1],i).items():roles[u]=role(tag[1],i,o(u).read().m_SortingOrder,k)
if __name__=='__main__':
 inventory={};reverse=collections.defaultdict(list)
 for tag in batch:
  g,t=tag
  for i in range(1,48 if t=='H' else 15):
   r=rows[ref(t,i)]
   ks=list(filter(None,r[g]))
   if not ks:continue
   q=list(filter(None,dynamic(t,i).values()))
   name=tag+str(i)
   inventory[name]=dict(static=ks,battle=q,root=rootid(t,i),gender=r.get('gender'),selected=i in batch[tag])
   for k in ks+q:reverse[k].append(name)
 def scan(p):
  switch(p);res={}
  for k in sorted(reverse,key=lambda k:inv['sprites'][k][2]):
   if len(textures)>4:textures.clear()
   try:get(k);res[k]=pixels[k]
   except Exception as e:print(k,type(e))
  return res
 pre=scan(game);post=scan(cp)
 for name,v in inventory.items():
  for key in ('static','battle'):
   v[key+'Changed']=[k for k in v[key] if pre.get(k)!=post.get(k)]
 counts={}
 for tag in batch:
  vs={k:v for k,v in inventory.items() if k.startswith(tag)}
  counts[tag]=dict(total=len(vs),produced=[k for k,v in vs.items() if v['staticChanged']],remaining=[k for k,v in vs.items() if not v['staticChanged']],sharedBattleOnly=[k for k,v in vs.items() if not v['staticChanged'] and v['battleChanged']])
 print(counts)
 extra={k:v for k,v in rows.items() if v['category'] in ('Face','Hair','Beard','Head') and not any(ref(t,i)==k for t in 'FHB' for i in range(1,48 if t=='H' else 15))}
 print([(k,v['name']) for k,v in extra.items()])
 dump(rep/'coverage.json',dict(counts=counts,batch=batch,inventory=inventory,shared={k:v for k,v in reverse.items() if len(v)>1},other=extra,unread=sorted(reverse.keys()-(pre.keys()&post.keys()))))
