from task062_audit import *
from datetime import datetime as DT
assert read(work/'audit.json')['candidate']==candidate and read(work/'audit.json')['allow']==b['allow']==digest(work/'allow.json')
for p in [work/'recovery.json',logdir/'mips.json',logdir/'detail.json',logdir/'review.json']:assert read(p)['candidate']==candidate
checks=read(logdir/'review.json');assert len(checks['files'])==12
assert sum(checks['results']['FH32']['mae'])<sum(checks['results']['FH32']['versusD'])/5
assert all(not v['outside'] for v in read(logdir/'detail.json')['alignment'].values())
assert checks['results']['FH36']['openPixels'][1]>3700
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
assert all(digest(work/idfile(k))==h for k,h in a['design'].items())
r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04*.py','-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(logdir/'regression.txt').write_bytes(r.stdout)
assert r.returncode==0 and b'Ran 18 tests' in r.stdout and r.stdout.strip().endswith(b'OK')
print('18 tests passed',flush=True)
after=protect();assert after==read(logdir/'before.json')
check();verify(root,read('reports/task059/summary.json')['SHA256'])
put(logdir/'after.json',dict(**after,candidate=candidate))
priorcov=read('reports/task059/coverage.json')
assert priorcov['candidate']==F and sorted(inventory)==sorted(sum(priorcov['allHair'].values(),[]))
put(logdir/'coverage.json',dict(parent=F,candidate=candidate,totals=priorcov['totals'],allHair=priorcov['allHair'],remainingBeard=priorcov['remainingBeard'],changed=checks['changed'],pendingHuman=True,gameVerified=False,official='CP016 54/98'))
start=read(logdir/'selection.json')['start'];end=now()
files0=[*work.glob('*.json'),*work.glob('*.undo'),*logdir.glob('*.json'),logdir/'regression.txt',*here.glob('task062_*.py'),*map(lambda k:work/idfile(k),a['design']),*map(lambda p:root/p,checks['files']),work/'survey.png',work/'jaw.png',work/'join.png',work/'tails.png']
h=hashes([p for p in files0 if p!=logdir/'summary.json'])
z=dict(startUTC=start,endUTC=end,secondsToChecks=round((DT.fromisoformat(end)-DT.fromisoformat(start)).total_seconds()),USD=0,quota=None,parent=F,candidate=candidate,package='artifacts/task062/package',status='produced, internally verified offline',humanAccepted=False,checkpoint=False,gameVerified=False,deployed=False,official='CP016',selection=sel,attachment=joins,lights=a['lights'],preserveGlow=sorted(set(a['priorGroups']['glow'])-a['lights'].keys()),weak=a['priorGroups']['weakGlow'],accessory=['FH44'],embedded=a['priorGroups']['noSlot'],changed=checks['changed'],mapping=a['mapping'],totals=priorcov['totals'],fingerprints=2612,battle=340,changedBattle=0,geometry=a['meta'],textures=len(a['groups']),regression=18,reverse=['059 5/5','058r3 5/5','055 5/5','CP016 5/5'],protected=True,review=['03','01','02','04','05a','05b','05c','06','08','07a','07b','09'],runtime='MH04 distant mip, low mips, middle order, equipment, tint, menus, character references and battle pending',SHA256=h)
verify(root,h)
put(logdir/'summary.json',z)
mark('offline verified; verification only',[logdir/'summary.json',logdir/'after.json',logdir/'coverage.json',logdir/'regression.txt'],'base.py','pending Human acceptance. No deployment.')
print('complete',z['secondsToChecks'],len(h),digest(logdir/'summary.json'))
