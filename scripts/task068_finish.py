from task068_audit import *
audit=read(work/'audit.json');rc=read(work/'recovery.json')
for path in (work/'audit.json',work/'recovery.json',logdir/'review.json',logdir/'mips.json',logdir/'after.json'):
 assert read(path)['candidate']==candidate
assert {n for n in F if F[n]!=candidate[n]}=={'sharedassets2.assets.resS'}
assert len(candidate)==6 and rc['stages']['067r3']==F and rc['stages']['065']==p67.F and rc['stages']['064']==p65.F and len(rc['stages'])==9
assert audit['checked']==2693 and not audit['changedBattle'] and audit['actual']==sorted(a['mapping'])
assert set(a['mapping'].values())==set(names) and b['allow']==digest(work/'allow.json')==audit['allow']
assert b'Ran 18 tests' in (logdir/'regression.txt').read_bytes()
assert read(logdir/'after.json')==dict(**read(logdir/'before.json'),candidate=candidate)
verify(target,candidate)
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
cv=read(p65.logdir/'coverage.json')
reason=dict(MH18='Lower spiked root with shallow ear arch',MH24='Fit swept temple around upper ear',FH01='Bridge triangular gap above ear',MH07='Continue shaded hair root around ear rim')
outcomes={n:dict(status='corrected',reason=reason[n],sprites=[k for k,v in a['mapping'].items() if v==n]) for n in names}
assert not a['meta'] and len(a['mapping'])==4
for n in names:assert not read(logdir/'review.json')['measurements']['068'][n]['ear']
assert read(logdir/'before.json')['CP016']==rc['stages']['CP016']
put(reports/'coverage.json',dict(parent=F,candidate=candidate,fullPackage=candidate,inventory=cv['inventory'],totals=cv['totals'],targets=outcomes,retained=[],deferred=[],control='MH02',FH36=dict(status='Human accepted as-is',production='Task063 retained',history='064 B and D excluded; hint closed',pending=False),FH32=cv['FH32'],mageProduction=cv['mageProduction'],official=cv['official']))
h=hashes([*here.glob('task068_*.py'),*work.glob('*.json'),*work.glob('*.undo'),*(work/'native').glob('S2_*.png'),*review.glob('*.png'),*[p for p in logdir.glob('*.json') if p.stem not in ('resume','summary')],logdir/'regression.txt',p67.reports/'summary.json',reports/'coverage.json'])
verify(root,h)
sig=sha66(json.dumps(candidate,sort_keys=True,separators=(',',':')).encode())
put(reports/'summary.json',dict(parent=F,parentIdentity=identity,identitySHA256=sig,candidate=candidate,fullPackage=candidate,package='artifacts/task068/package',revision='068',official='CP016',targets=outcomes,totals=cv['totals'],fingerprints=2693,actual=audit['actual'],mesh=a['meta'],battle=340,changedBattle=[],reverse=list(rc['stages']),companionRestored=rc['companion064toOriginal'],regression=18,protected=True,humanAccepted=False,gameVerified=False,deployed=False,review=read(logdir/'review.json')['files'],time=now(),SHA256=h))
mark('068 verified',[reports/'summary.json',reports/'coverage.json'],'base.py','verification only; Human offline review pending')
put(reports/'resume.json',dict(identity=sig,parent=identity,revision='068',completed=names,retained=[],pending='Human review only',log='reports/task068/resume.jsonl',verify='.venv/Scripts/python.exe -B scripts/task068_base.py',exclude='root PNG drafts; native/ is final'))
print(sig,candidate,len(h))
