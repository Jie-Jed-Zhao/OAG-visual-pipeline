"""Inspect class references in game data, without code or disassembly."""
from pathlib import Path
import json,struct,collections,re
if __name__=='__main__':
 q=Path('scripts/task023_inventory.py').read_text('utf-8-sig')
 exec(q[:q.index('managers={}')])
 table=json.loads(Path('artifacts/task043/r1/inventory.json').read_text('utf8'))
 keys={r['id']:n for n,r in table.items()}
 pattern=re.compile(b'|'.join(re.escape(struct.pack('<q',int(k.split(':')[1]))) for k in keys))
 evidence={};deps={}
 for k,t in classes.items():
  b=objs[k].get_raw_data()
  if t=='CharacterClass':
   refs=[]
   for p in range(32,len(b)-11,4):
    if 0<=integer(b,p)<=len(objs[k].assets_file.externals):
     v=ptr(k,p)
     if v in classes:refs.append((p,v,classes[v],name(v)))
   deps[name(k)]=refs
  rr=[]
  for m in pattern.finditer(b):
   p=m.start()-4
   if p>=32 and not p%4 and 0<=integer(b,p)<=len(objs[k].assets_file.externals):
    v=ptr(k,p)
    if v in keys:rr.append([p,keys[v]])
  if rr:evidence[k]=[t,name(k),rr]
 print(collections.Counter(t for t,n,r in evidence.values()))
 print(deps['RangerClass'])
 print([(t,n,r[:4]) for t,n,r in evidence.values() if len(r)>1 and any(a[1]=='Archer' for a in r)][:12])
 with Path('artifacts/task043/r1/routes.json').open('x') as f:json.dump(dict(inbound=evidence,outbound=deps),f,indent=1)
