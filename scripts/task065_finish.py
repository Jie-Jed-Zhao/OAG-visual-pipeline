from task065_audit import *
audit=read(work/'audit.json');cv=read(p64.logdir/'coverage.json');rec=read(work/'recovery.json')
for p in (work/'audit.json',work/'recovery.json',logdir/'review.json',logdir/'mips.json',logdir/'after.json',logdir/'controls.json'):assert read(p)['candidate']==candidate
assert len(candidate)==6 and {n for n in F if F[n]!=candidate[n]}=={'sharedassets2.assets','sharedassets2.assets.resS'}
assert rec['stages']['064']==F and rec['companion064toOriginal']==proof['companionSHA256']
assert audit['checked']==2693 and len(audit['actual'])==14 and len(audit['changedBattle'])==7
assert digest(work/'allow.json')==audit['allow']==b['allow'] and digest(work/'build.json')==audit['build']
for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
rev=read(logdir/'review.json');assert len(rev['files'])==8 and len(rev['poses'])==16
assert b'Ran 18 tests' in (logdir/'regression.txt').read_bytes()
extra={}
for folder in (pkg,target):
 load6(folder)
 for k in ('S2:7836','S2:8022'):
  raw=o(k).get_raw_data();assert raw[760:772]==struct.pack('<iq',0,7455) if k=='S2:7836' else b'HairsDB' in raw
  record=dict(hash=sha(raw),labels=[t.decode() for t in re.findall(b'[ -~]{3,}',raw)[:3]])
  if k in extra:assert extra[k]==record
  extra[k]=record
logical={**cv['allHair'],**{g:[g+f'{i:02d}' for i in range(1,15)] for g in ('MF','FF','MB')}}
for g,ns in logical.items():
 for n in ns:
  ks=list(filter(None,ids(*g,int(n[2:]))))
  assert ks and set(ks)<=audit['fingerprints'].keys(),n
assert len(set(sum(logical.values(),[])))==98
totals={k:f'{len(v)}/{len(v)}' for k,v in logical.items()}|dict(general='98/98',hair='56/56')
hint=dict(status='deferred by Human',production='Task063 via Task064',preferred='Task064 B inward translation',reason='D may be top-light relative to the braid',preserve=['near side','lower jaw opening','braid continuity'],inspect=['upper and lower thickness together','slight forward posture'],trigger='after full human review before corrective packaging')
put(logdir/'coverage.json',dict(parent=F,candidate=candidate,fullPackage=candidate,totals=totals,inventory=logical,allHair=cv['allHair'],remainingBeard=[],added=list(map(mb,nums)),official='CP016 54/98',FH36=hint,FH32='061 B unchanged',mageProduction='accepted offline Task064 B unchanged'))
paths=[*review.glob('*.png'),*work.glob('*.json'),*work.glob('*.undo'),*work.glob('*.png'),*logdir.glob('*.json'),logdir/'regression.txt',*here.glob('task065_*.py')]
h=hashes([p for p in paths if p.name!='summary.json']);verify(root,h)
identity=sha(json.dumps(candidate,sort_keys=True,separators=(',',':')).encode())
z=dict(parent=F,candidate=candidate,fullPackage=candidate,identitySHA256=identity,package='artifacts/task065/package',official='CP016 54/98',pendingHuman=list(map(mb,nums)),humanAccepted=False,gameVerified=False,deployed=False,checkpoint=False,status='offline verified',changes=a['mapping'],totals=totals,fingerprints=2693,battleControls=340,changedBattle=7,static=7,consumerObjects=56,indirect=extra,sharedEffect='MB10 row also referenced at S2:7836 offset 760, runtime unknown',FH36=hint,mage='B accepted offline unchanged',reverse=list(rec['stages']),companionRestored=True,regression=18,protected=True,externalCostUSD=0,externalCalls=0,humanInterventions=0,firstArticle=[5,12,13],firstDraftKept=0,rework='5/6 jaw, 11/12 chin, 10/13/14 mouth and 14 far wing',firstPackageKept=7,deferredBeards=[],startNZ='2026-12-26T14:50:54+13:00',verifiedUTC=now(),review=rev['files'],SHA256=h)
put(logdir/'summary.json',z);mark('offline verified',[logdir/'summary.json'],'base.py','verify only, await Human review; no deployment')
print(identity,len(h),z['verifiedUTC'])
