"""Verify offline rollback and roster coverage; no writes to either package."""
from task035_base import *
data=read(out/'build.json')
result={'rows':{},'reconstructed':{},'roots':{}}
for n,rec in data['files'].items():
 buf=bytearray((out/'package'/n).read_bytes());assert hashlib.sha256(buf).hexdigest()==rec['candidate']
 if 'undo' in rec:
  path=out/(n+'.undo');assert digest(path)==rec['undo']
  delta=zlib.decompress(path.read_bytes());p=0
  while p<len(delta):
   start,size=struct.unpack_from('<QI',delta,p);p+=12
   buf[start:start+size]=delta[p:p+size];p+=size
  assert p==len(delta)
 h=hashlib.sha256(buf).hexdigest()
 assert h==digest(cp/n)==proof['jointSHA256'][n]==rec['before']
 result['reconstructed'][n]=h
 del buf
verify(game,proof['originalSHA256'])
slot=folder/'111.save';start=digest(slot);party=[q for _,q in roster(files) if q['recruited']]
assert digest(slot)==start
result['recruited']=len(party)
covered=set()
for tag,i,ks in entries():
 g,t=tag;target=ref(t,i)
 seen=[j for j,d0 in enumerate(party) if d0['Gender']==int(g=='M') and d0[{'F':'Face','H':'Hair','B':'Beard'}[t]]==target]
 covered.update(seen)
 rt=rootid(t,i)
 active=set(trees[rt]['renderers'].values())
 result['rows'][tag+str(i)]=dict(name=rows[target]['name'],id=target,count=len(seen),layers=ks,combatRoot=rt,combatChanges=sorted(active.intersection(data['dynamic'])),bothPortraitSlots=all(any(rows[target][sex]) for sex in 'MF'))
result['recruitsUsingNewSlot']=len(covered)
for k in data['dynamic']:result['roots'][k]=[t for t,node in trees.items() if k in node['renderers'].values()]
print(len(party),len(covered),[(k,v['count'],len(v['combatChanges'])) for k,v in result['rows'].items()])
(out/'audit.json').write_text(json.dumps(result,indent=2))
