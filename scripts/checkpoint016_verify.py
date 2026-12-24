"""CP016 read-only verification from project root. No save access or deployment."""
from pathlib import Path as P
import hashlib,json
if not __debug__:raise RuntimeError('Assertions required')
def read(p):return json.loads(P(p).read_bytes())
def sha(p):
 with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(folder,items):
 for n,h in items.items():
  path=P(folder)/n
  assert sha(path)==h,path
parent='c72c136809cefcd3947ee0e6ba6d3e817eba803f'
prev='reports/checkpoint015/evidence.json'
assert sha(prev)=='b118d54fd358ee28b8e2fe96a72373533695b9b241a93a2b56e84888c6aeac93'
c=read(prev);check('.',c['reportsSHA256'])
reports=[f'reports/task0{i}/summary.json' for i in range(50,55)]+['reports/task053/stage-b.json']
m,n,t,a,x,b=map(read,reports)
A,C,V,T=c['originalSHA256'],c['task048r2SHA256'],m['candidate'],t['candidate']
e=a['expected']
assert all(r['head']==parent for r in [m,t,a,x,b])
assert T['sharedassets1.assets.resS']=='1eac68cf2eeff3acc0ce480d20619b2780b9ffef9209fc3de19da023303db300'
assert A==e['original']==m['original']==t['installation']
assert C==m['parent']==m['restored']==t['cp015']==t['recovery']['CP015']
assert V==t['parent']==t['recovery']['050']
assert T==e['target']==x['candidate'] and t['package']==e['package']==x['baseline']
assert (m['selected'],t['selected'])==('r1','r2')
assert list(c['verifiedFolders'])[:2]==[e['destination'],e['backup']]
paths={e['destination']:A,e['backup']:A,'artifacts/task048/r2/package':C,'artifacts/task050/package':V,'artifacts/task052/r2/package':T}
for folder,items in paths.items():
 assert len(items)==5 and items.keys()==A.keys()
 check(folder,items);print(folder,'5/5',flush=True)
assert e['companion']==c['companionSHA256']
check(e['destination'],{'resources.assets':e['companion']})
for r in [m,n,t,a,x,b]:check('.',r['bound'])
for r in [n['baseline'],n['after']]:
 assert r['head']==parent and r['r1']==V and r['CP015']==C and r['A']==A
check('.',n['images']);check('artifacts/task054/review',x['images'])
for r,d in [(m,P('artifacts/task050')),(t,P('artifacts/task052/r2'))]:
 assert P(r['package'])==(d/'package').resolve()
 check(d/'review',r['images'])
 build=read(d/'build.json');audit=read(d/'audit.json')
 assert audit['candidate']==r['candidate'] and build['allow']==sha(d/'allow.json')
 assert set(build['files'])==set(A)
 for name,v in build['files'].items():
  assert v['before']==v['restored']==r['parent'][name] and v['candidate']==r['candidate'][name]
  if v['candidate']!=v['before']:assert sha(d/(name+'.undo'))==v['undo']
 if r is m:
  assert audit['build']==sha(d/'build.json') and audit['recovery']['parent']==C and set(audit['actual'])==set(m['actual'])
 else:
  rec=read(d/'recovery.json')
  assert rec['candidate']==T and rec['r1']==V and rec['CP015']==C
  assert rec['build']==sha(d/'build.json') and audit['recovery']==sha(d/'recovery.json')
  assert audit['checked']==t['checked']==2612 and audit['battle']==t['battle']==340
  assert set(audit['increment'])==set(t['increment'])=={'S1:2101','S1:2303'}
  assert set(audit['cumulative'])==set(t['cumulative'])==set(m['actual'])|set(t['increment']) and len(t['cumulative'])==44
base=P('artifacts/task053');manifest=read(base/'recovery.json')
assert manifest['pins']==e and manifest['proof']==a['proof']
check('scripts',a['proof']['engine']['helpers'])
for r,run,src,dest in [(a,base/a['operation'],A,T),(b,P(b['run']),T,A)]:
 o=read(run/'operation.json');z=read(run/'readback.json')
 assert o['pid']==r['writerPID']!=r['readerPID']==z['pid']
 assert o['pins']==e and o['before']==r['before'] and z['after']==r['after']
 assert o['before']['installed']==src and o['destination']==z['after']['installed']==dest
 assert r['before']['saves']==r['after']['saves']
 for snap in (r['before'],r['after']):assert snap['backup']==A and snap['companion']==e['companion']
 assert z['events']==r['events'] and len(z['events'])==16
 check(run,z['events'])
coverage={};mapping=m['mapping'];unique=set()
inventory=read('reports/task047/coverage.json')['inventory']
for k,expected in zip(['MF','FF','MH','FH','MB'],[(14,14,0),(14,14,0),(27,8,19),(29,11,18),(14,7,7)]):
 row=read('reports/task050/coverage.json')['counts'][k];prior=c['coverage'][k]
 old=set(row['cp015']);added=set(row['added']);left=set(row['remaining'])
 assert old==set(prior['ids']) and added|left==set(prior['todo']) and not added&left
 assert (row['total'],len(old|added),len(left))==expected
 for slot in added:
  name=k+slot[2:].zfill(2)
  assert mapping[name]==inventory[slot]['static']
  unique.update(mapping[name])
 coverage[k]=dict(total=row['total'],included=len(old|added),remaining=len(left),ids=sorted(old|added),todo=sorted(left))
assert len(unique)==41 and unique|{'S2:1855'}==set(m['actual']) and len(m['actual'])==42
for i in ['13','14']:
 assert mapping['MF'+i]==mapping['FF'+i]
 check('artifacts/task054',read('reports/task054/'+i+'-A.json')['files'])
print('Bindings, journals, coverage and recovery OK')
freeze=read('reports/checkpoint016/evidence.json')
assert freeze['parent']==parent and freeze['checkpoint']=='CP016'
assert freeze['coverage']==coverage and freeze['verifiedFolders']==list(paths)
assert freeze['companionSHA256']==e['companion']
assert [A,C,V,T]==[freeze[k+'SHA256'] for k in ['original','cp015','task050','task052r2']]
assert freeze['human']['selected']=={'F13':'A','F14':'A'}
assert freeze['recovery']==[a['operation'],b['run']]
check('.',freeze['reportsSHA256'])
print('CP016 verified: Task052 r2, original A, backup, companion, 28/28 Face, 54/98 total')
