from task067_audit import *
audit=read(work/'audit.json');rc=read(work/'recovery.json')
for path in (work/'audit.json',work/'recovery.json',logdir/'review.json',logdir/'mips.json',logdir/'after.json'):
 assert read(path)['candidate']==candidate
assert {n for n in F if F[n]!=candidate[n]}=={'sharedassets2.assets','sharedassets2.assets.resS'}
assert len(candidate)==6 and rc['stages']['065']==F and rc['stages']['064']==p65.F and len(rc['stages'])==8
assert audit['checked']==2693 and not audit['changedBattle'] and audit['actual']==sorted(a['mapping'])
assert set(a['mapping'].values())==set(names) and b['allow']==digest(work/'allow.json')==audit['allow']
assert b'Ran 18 tests' in (logdir/'regression.txt').read_bytes()
assert digest(logdir/'before.json')==digest(reports/'before.json')
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
cv=read(p65.logdir/'coverage.json')
reason=dict(MH01='Rear silhouette softened, two points retained; ear and lower seam connected',MH05='Ear root and far tip with shadow',MH06='Only upper ear hairline',MH08='Attached temple and lower ear edge',MH14='Short far lock moved inward with shadow, ear connected',MH38='Moved swept middle layer at far temple',FH05='Temple attached above ear, far tip and shadow',FH06='Closed triangular hole; rear ponytail already continuous',FH07='Ear attachment and nape connection')
outcomes={n:dict(status='corrected',reason=reason[n],sprites=[k for k,v in a['mapping'].items() if v==n]) for n in names}
assert len(read(reports/'screen.json')['inputs'])==56
put(reports/'coverage.json',dict(parent=F,candidate=candidate,fullPackage=candidate,inventory=cv['inventory'],totals=cv['totals'],targets=outcomes,screened=56,retained=[],deferred=[],control='MH02',FH36=cv['FH36'],FH32=cv['FH32'],mageProduction=cv['mageProduction'],official=cv['official']))
h=hashes([*here.glob('task067_*.py'),*work.glob('*.json'),*work.glob('*.undo'),*work.glob('S2_*.png'),*review.glob('*.png'),*logdir.glob('*.json'),logdir/'regression.txt',reports/'screen.json',study/'screen.png',reports/'coverage.json'])
verify(root,h)
sig=sha66(json.dumps(candidate,sort_keys=True,separators=(',',':')).encode())
put(reports/'summary.json',dict(parent=F,parentIdentity=identity,identitySHA256=sig,candidate=candidate,fullPackage=candidate,package='artifacts/task067/r3/package',revision='r3 only',official='CP016',targets=outcomes,totals=cv['totals'],fingerprints=2693,actual=audit['actual'],mesh=a['meta'],battle=340,changedBattle=[],reverse=list(rc['stages']),companionRestored=rc['companion064toOriginal'],regression=18,protected=True,humanAccepted=False,gameVerified=False,deployed=False,review=read(logdir/'review.json')['files'],time=now(),SHA256=h))
mark('r3 verified',[reports/'summary.json',reports/'coverage.json'],'base.py','verification only; Human offline review pending')
put(reports/'resume.json',dict(identity=sig,parent=identity,revision='r3',completed=names,retained=[],pending='Human review only',log='reports/task067/r3/resume.jsonl',verify='.venv/Scripts/python.exe -B scripts/task067_base.py',exclude='root package is superseded; r2 art only'))
print(sig,candidate,len(h))
