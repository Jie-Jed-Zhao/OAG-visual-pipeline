from task063_audit import *
for p in [work/'audit.json',work/'recovery.json',logdir/'visual.json',logdir/'mage.json',logdir/'mips.json',logdir/'edge.json']:assert read(p)['candidate']==candidate
assert digest(work/'allow.json')==b['allow']==read(work/'audit.json')['allow']
assert {k for k in F if F[k]!=candidate[k]}=={'sharedassets2.assets.resS'}
assert set(read(work/'audit.json')['actual'])=={hair['F'],hair['H']}
assert len(read(work/'recovery.json')['stages'])==5
checks=read(logdir/'visual.json')['checks']
for key in ['near','braids','jawOpen']:assert checks['062'][key]==checks['063'][key]
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
res=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04*.py','-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(logdir/'regression.txt').write_bytes(res.stdout)
assert res.returncode==0 and b'Ran 18 tests' in res.stdout and res.stdout.strip().endswith(b'OK')
print('regression passed',flush=True)
g=protect();assert g==read(logdir/'before.json')
verify(root,s62['SHA256'])
put(logdir/'after.json',dict(**g,candidate=candidate))
cv=read(prev.logdir/'coverage.json')
put(logdir/'coverage.json',dict(parent=F,candidate=candidate,totals=cv['totals'],allHair=cv['allHair'],remainingBeard=cv['remainingBeard'],changed=['FH36'],mageProduction=False,FH32='061 B unchanged',official='CP016'))
views=sorted(review.glob('*.png'));assert len(views)==9
paths=[*views,*mage.glob('*'),*work.glob('*.json'),*work.glob('*.undo'),*work.glob('S2_*.png'),*logdir.glob('*.json'),logdir/'regression.txt',*here.glob('task063_*.py'),work/'shoulder.png',work/'head.png',work/'body.png',work/'trial.png']
h=hashes([p for p in paths if p.name!='summary.json'])
verify(root,h)
z=dict(parent=F,candidate=candidate,package='artifacts/task063/package',official='CP016',accepted062='FH13 D, MH19 D, FH30 D, FH32 B, highlights, joins, FH36 near side and jaw clearance',pendingHuman=['FH36 far side','Mage direction'],humanAccepted=False,gameVerified=False,deployed=False,checkpoint=False,status='offline verified',changes=a['mapping'],totals=cv['totals'],fingerprints=2612,battleControls=340,changedBattle=0,mageProduction=False,magePreview='B preferred, experimental only',reverse=['062','059','058 r3','055','CP016'],regression=18,protected=True,externalCostUSD=0,interruption='G volume disconnected during audit, verified parent, candidate and undo before completing verification',review=hashes(views),SHA256=h)
put(logdir/'summary.json',z)
mark('offline verified; awaiting Human selection',[logdir/'summary.json',logdir/'coverage.json',logdir/'after.json',logdir/'regression.txt'],'base.py','verification only')
print(candidate,len(h))
