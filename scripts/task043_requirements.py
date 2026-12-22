"""Follow only requirement objects attached to the indexed CharacterClass rows."""
from pathlib import Path
import json
if __name__=='__main__':
 q=Path('scripts/task023_inventory.py').read_text('utf-8-sig')
 exec(q[:q.index('managers={}')])
 out=Path('artifacts/task043/r1')
 db=json.loads((out/'routes.json').read_text())
 def follow(k,depth):
  result=[];b=objs[k].get_raw_data()
  for p in range(32,len(b)-11,4):
   if 0<=integer(b,p)<=len(objs[k].assets_file.externals):
    v=ptr(k,p)
    if v in classes and v!=k:
     t=classes[v]
     result.append([p,v,t,name(v),follow(v,depth-1) if depth and 'Requirement' in t else []])
  return result
 data={n:[(k,follow(k,3)) for _,k,t,_ in rr if t=='ObjectRequirements'] for n,rr in db['outbound'].items()}
 print(data['RangerClass'],data['Beastmaster'])
 print([(n,[z[3] for k,rr in r for z in rr]) for n,r in data.items() if r])
 with (out/'requirements.json').open('x') as f:json.dump(data,f,indent=1)
