from task070_review import *
audit=read(work/'audit.json');rc=read(work/'recovery.json');rv=read(reports/'review.json')
assert all(v['candidate']==candidate for v in [audit,rc,rv,read(reports/'mips.json'),read(reports/'after.json')])
assert audit['actual']==audit['alpha']==sorted(bald)==sorted(a['mapping']) and not audit['changedBattle']
assert audit['allow']==b['allow']==digest(work/'allow.json') and audit['build']==digest(work/'build.json')
assert rc['stages']['068']==F and rc['stages']['CP016']==read('reports/task068/before.json')['CP016']
assert len(rc['stages'])==10 and rc['companion064toOriginal']==host.A['resources.assets']
assert {k for k in F if F[k]!=candidate[k]}=={'sharedassets1.assets','sharedassets1.assets.resS'}
assert b'Ran 18 tests' in (reports/'regression.txt').read_bytes()
for l in (reports/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['files'])
verify(target,candidate);load6(target)
gap=holes(head(bald));print('bald only',gap)
gear=alpha(cached('R:3709'));positions=[(748,679),(497,692)]
assert not gap and all(gear.getpixel(p)==alpha(portrait(1)).getpixel(p) for p in positions)
cv=read('reports/task068/coverage.json')
sig=host.sig(candidate)
put(reports/'coverage.json',dict(fullPackage=candidate,inventory=cv['inventory'],totals=cv['totals'],official=cv['official'],separateBaldState=dict(selection=a['selection'],sprites=bald,status='offline corrected, pending Human',faces=rv['faces'],beards=rv['beards'],headOnlyHoles=gap,existingEquipmentPixels=positions)))
h=hashes([*here.glob('task070_*.py'),*work.glob('*.json'),*work.glob('*.undo'),*(work/'native').glob('*.png'),*review.glob('*.png'),work/'heads.png',*[p for p in reports.glob('*.json') if p.stem not in ('summary','resume')],reports/'regression.txt',root/'reports/task068/summary.json',root/'reports/task069/stageB.json'])
verify(root,h)
put(reports/'summary.json',dict(package='artifacts/task070/package',parentIdentity=identity,parent=F,identitySHA256=sig,fullPackage=candidate,candidate=candidate,actual=audit['actual'],mesh=a['meta'],normalPreserved=normal,checked=audit['checked'],battle=audit['battle'],changedBattle=[],regression=18,reverse=list(rc['stages']),installation=host.A,official='CP016',totals=cv['totals'],baldSeparate=True,review=rv['files'],humanAccepted=False,gameVerified=False,deployed=False,SHA256=h))
mark('offline verified',[reports/'summary.json'],'base.py','verification only; Human review pending')
put(reports/'resume.json',dict(identity=sig,artwork='artifacts/task070/native',complete='offline verified',pending='Human review, UI order and runtime unverified',verify='.venv/Scripts/python.exe -B scripts/task070_base.py'))
print(sig)
