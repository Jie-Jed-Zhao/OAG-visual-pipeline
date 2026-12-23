"""Read-only CP015 check from project root. No game process or save access."""
if not __debug__:
 raise RuntimeError("Assertions required")
from pathlib import Path as P
import json,hashlib
def read(p):return json.loads(P(p).read_bytes())
freeze=read('reports/checkpoint015/evidence.json')
c,v,t,a,b,h=map(read,['reports/checkpoint014/evidence.json','reports/task047/summary.json','reports/task048/summary.json','reports/task049/summary.json','reports/task049/stage-b.json','reports/task047/coverage.json'])

def sha(p):
 with P(p).open('rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def check(folder,items):
 for n,digest in items.items():
  p=P(folder)/n
  assert sha(p)==digest,p
parent='d4f1e1cb1da41654f8229f5dd9f4bde62f3751f4'
check('.',freeze['reportsSHA256'])
assert freeze['parent']==parent
assert all(i['head']==parent for i in [v,t,a,b])
e=a['expected'];A=c['originalSHA256'];C=c['jointSHA256'];V=v['candidate'];T=t['candidate']
assert [A,C,V,T]==[freeze[k+'SHA256'] for k in ('original','cp014','task047v2','task048r2')]
assert A==e['original'] and C==v['parent']==t['cp014']==t['recovery']['checkpoint']==v['restored']
assert V==t['parent']==t['recovery']['parent'] and T==e['target'] and t['selected']=='r2'
assert sha('reports/checkpoint014/evidence.json')==a['proof']['cp']
check('scripts',a['proof']['helpers'])
assert sha('artifacts/task045/resources.assets.resS.undo')==c['jointUndoSHA256']
for s in [v,t,a,b]:check('.',s['bound'])
for s,path in [(v,'artifacts/task047/v2'),(t,'artifacts/task048/r2')]:
 d=P(path)
 assert P(s['package'])==(d/'package').resolve()
 audit,build,plates=[read(d/(k+'.json')) for k in ['audit','build','plates']]
 check(d,plates.get('inputs',{}));check(d/'review',s['images'])
 assert plates['candidate']==audit['candidate']==s['candidate'] and audit['build']==sha(d/'build.json')
 assert build['allow']==sha(d/'allow.json')
 for n,i in build['files'].items():
  assert i['before']==i['restored']==s['parent'][n] and i['candidate']==s['candidate'][n]
  if i['candidate']!=i['before']:assert sha(d/(n+'.undo'))==i['undo']
assert set(t['cumulative'])==set(read('artifacts/task047/v2/audit.json')['actual']) and len(t['cumulative'])==71
assert len(t['actual'])==24 and len(t['incrementalAllowed'])==26 and t['checked']==2193
m=read('artifacts/task049/recovery.json')
assert m['pins']==e and m['proof']==a['proof']
for s,run,src,dest in [(a,P('artifacts/task049')/a['operation'],A,T),(b,P(b['operation']),T,A)]:
 o=read(run/'operation.json');r=read(run/'readback.json')
 assert o['pid']!=r['pid'] and o['pins']==e and o['before']==s['before'] and r['after']==s['after']
 assert o['before']['installed']==src and o['destination']==r['after']['installed']==dest
 assert s['before']['saves']==s['after']['saves']
 for i in [s['before'],s['after']]:assert i['backup']==A and i['companion']==c['companionSHA256']==e['companion']
 assert r['events']==s['events'] and len(r['events'])==16
 check(run,r['events'])
coverage={}
for k,expected in zip(['MF','FF','MH','FH','MB'],[(14,8,6),(14,8,6),(27,8,19),(29,11,18),(14,7,7)]):
 row=h['counts'][k];slots={n:i for n,i in h['inventory'].items() if n.startswith(k) and i['static']}
 prev={n for n,i in slots.items() if i['staticChanged']}
 new={n for n,i in slots.items() if set(i['batchChanged'])&set(i['static'])}
 assert prev==set(row['checkpointIncluded']) and new==set(row['pending']) and not prev&new
 left=slots.keys()-prev-new
 assert left==set(row['unprocessedAfter']) and (len(slots),len(prev|new),len(left))==expected
 coverage[k]=dict(total=len(slots),included=len(prev|new),remaining=len(left),ids=sorted(prev|new),todo=sorted(left))
assert h['inventory']['FH5']['batchChanged']==['S2:1054'] and 'FH5' in coverage['FH']['todo']
assert coverage==freeze['coverage']
assert e['companion']==freeze['companionSHA256']
assert read('artifacts/task048/r2/plates.json')['audit']==sha('artifacts/task048/r2/audit.json')
assert read('artifacts/task048/r2/plates.json')['build']==sha('artifacts/task048/r2/build.json')
mixed=read('artifacts/task047/v2/mixed.json')
assert mixed['candidate']==V and mixed['image']==sha('artifacts/task047/v2/mixed.png')
print('bindings OK',flush=True)
paths={e['destination']:A,e['backup']:A,'artifacts/task048/r2/package':T,'artifacts/task047/v2/package':V,'artifacts/task045/package':C}
assert list(paths)==list(freeze['verifiedFolders'])
for folder,items in paths.items():
 assert len(items)==5
 check(folder,items);print(P(folder).parts[-3:],5,flush=True)
check(e['destination'],{'resources.assets':e['companion']})
print('CP015 verified: A, backup, T, v2, CP014, companion, coverage and evidence')
