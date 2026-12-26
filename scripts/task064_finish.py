from task064_audit import *
comp=b['companion']['candidate'];full=candidate|{'resources.assets':comp}
audit=read(work/'audit.json')
for p in [work/'audit.json',work/'recovery.json',logdir/'review.json',logdir/'fidelity.json',logdir/'mips.json']:assert read(p)['candidate']==candidate
assert digest(work/'allow.json')==b['allow']==audit['allow'] and a['dependencies']==digest(logdir/'dependencies.json')
assert {k for k in F if F[k]!=candidate[k]}=={'resources.assets.resS'} and audit['actual']==[robe]
assert len(read(work/'recovery.json')['stages'])==6 and audit['checked']==2693
for n in inventory:
 for k in inventory[n]['static']:
  if k:assert k in audit['fingerprints'] and k!=robe
assert len(read(logdir/'review.json')['files'])==7
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
res=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04*.py','-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(logdir/'regression.txt').write_bytes(res.stdout)
assert res.returncode==0 and b'Ran 18 tests' in res.stdout and res.stdout.strip().endswith(b'OK')
print('regression passed',flush=True)
g=protect();assert g==read(logdir/'before.json');verify(root,s63['SHA256'])
put(logdir/'after.json',dict(**g,candidate=candidate,companion64=comp))
cv=read(prev63.logdir/'coverage.json')
put(logdir/'coverage.json',dict(parent=F,candidate=candidate,companion=comp,totals=cv['totals'],allHair=cv['allHair'],remainingBeard=cv['remainingBeard'],changed=[robe],mageProduction='063 B',FH36='063 unchanged, BCD experimental',FH32='061 B unchanged',official='CP016'))
paths=[*review.glob('*.png'),*exp64.glob('*.png'),*work.glob('*.json'),*work.glob('*.undo'),*work.glob('*.png'),*logdir.glob('*.json'),logdir/'regression.txt',*here.glob('task064_*.py')]
h=hashes([p for p in paths if p.name!='summary.json']);verify(root,h)
z=dict(parent=F,candidate=candidate,requiredCompanion=comp,fullPackage=full,package='artifacts/task064/package',official='CP016',humanSelection='063 Mage B, not C',pendingHuman=['FH36 A-D','Mage B production'],humanAccepted=False,gameVerified=False,deployed=False,checkpoint=False,status='offline verified',changes=a['mapping'],totals=cv['totals'],fingerprints=2693,extended=81,battleControls=340,changedBattle=0,mageProduction=True,hairProduction=False,reverse=['063','062','059','058 r3','055','CP016'],companionRestored=True,regression=18,protected=True,externalCostUSD=0,review=read(logdir/'review.json')['files'],SHA256=h)
put(logdir/'summary.json',z)
mark('offline verified; pending Human selection',[logdir/'summary.json',logdir/'coverage.json',logdir/'after.json',logdir/'regression.txt'],'base.py','verification only; six files including companion required')
print(full,len(h))
