from task062_base import *
import re
init(pkg)
db=read(logdir/'survey.json')
emap={'FH01':[102,125,254],'FH02':[100,126,247],'MH02':[100,126,247],'FH16':[112,142,251],'FH21':[115,146,171],'FH27':[113,143,244],'MH10':[115,139,246],'FH09':[131,247],'MH09':[131,247],'FH08':[132,159,248],'MH06':[114,246,264],'FH06':[114,246,264]}
soft='MH14 FH11 FH22 FH05 MH05 FH07 MH07 FH35 MH28'.split()
lights={n:'E' for n in [*emap,'FH13','FH17','FH36','MH19']}|{n:'C' for n in soft+['FH30']}
mapping={};groups=collections.defaultdict(list);before={}
for n in inventory:
 changes={}
 if n in sel:
  for s in ('R' if n in ('FH36','FH32') else 'FRS'):changes[s]='061 '+sel[n]
 if n in joins and n!='FH13':changes['M' if n=='MH39' else 'F']='060 ear only' if n=='MH06' else '060 join'
 if n in lights:
  assert n in db
  changes['H']=lights[n]+(' long/rigid arc with tapered modulation' if lights[n]=='E' else ' softened short or segmented accent')
 for s,v in changes.items():
  k=keys(n)[s];assert k not in mapping and k.startswith('S2:')
  assert [u for u in inventory if k in keys(u).values()]==[n]
  mapping[k]=[n,s,v];g=before[k]=geo(k);groups['S2:'+str(g['texture'])].append(k)
entries=scan(groups)
audit=read(old/'audit.json')['fingerprints']
for t,items in entries.items():
 for k in groups[t]:
  assert sum(e['users']==[k] for e in items)==1
  assert all(not overlap(before[k]['rect'],e['rect']) for e in items if k not in e['users'])
expected={k:inventory[n]['row'] for k,(n,s,v) in mapping.items()}
hits=collections.defaultdict(list)
q=src('059_consumers')
exec(q[q.index('for index,f'):q.index('extra=')].replace('k in keys','k in expected'))
extra={k:hits[k] for k in expected if [item[0] for item in hits[k]]!=[expected[k]]}
print('extra',extra,'missing fp',set(mapping)-audit.keys(),flush=True)
put(logdir/'consumers.json',dict(parent=F,expected=expected,hits=hits,extra=extra))
assert not extra and set(mapping)<=audit.keys()
plan=dict(parent=F,mapping=mapping,groups=groups,before=before,entries=entries,lights=lights,modulation=emap,preserved=sorted(set(inventory)-lights.keys()),priorGroups=read(rep/'summary.json')['glowGroups'],slots={},rgb=[],levels=list(range(5)),colorCorrection=digest(here/'task058_color.py'))
put(logdir/'plan.json',plan)
mark('preflight and consumers',[logdir/'plan.json',logdir/'consumers.json'],'art.py')
print(len(mapping),len(groups),len(lights))
