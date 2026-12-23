"""Read actual evidence and candidate bytes. Never deploy or run historical writers."""
from task047_plan import *
assert shifts
before=read(study/'before.json')
assert baseline()==before['history']
p=read(out/'plates.json');D=p['candidate'];verify(out/'package',D)
for n,h in p['inputs'].items():
 assert digest(out/n)==h
 if n not in ('allow.json','build.json'):assert read(out/n)['candidate']==D
for n,h in p['images'].items():assert digest(out/'review'/n)==h
assert len(p['images'])==7
mixed=read(out/'mixed.json');assert mixed['candidate']==D and mixed['image']==digest(out/'mixed.png')
a=read(out/'audit.json');b=read(out/'build.json');allow=read(out/'allow.json')
assert a['build']==digest(out/'build.json') and b['allow']==digest(out/'allow.json')
assert a['restored']==allow['parent']==C and allow['shifts']=={k:list(v) for k,v in shifts.items()}
assert {n:v['candidate'] for n,v in b['files'].items()}==D
for n,v in b['files'].items():
 assert v['before']==v['restored']==C[n]
 if 'undo' in v:assert digest(out/(n+'.undo'))==v['undo']
assert all(digest(study/idfile(k))==h for k,h in allow['design'].items())
assembly=read(out/'assembly.json')
for n,h in assembly['frames'].items():assert digest(out/'frames'/n)==h
assert len(assembly['items'])==71
assert set(a['actual'])==set(b['targets'])==set(allow['design'])|set(shifts)
assert 'Ran 18 tests' in (study/'tests.log').read_text('utf16') and (study/'tests.log').read_text('utf16').strip().endswith('OK')
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
assert head=='d4f1e1cb1da41654f8229f5dd9f4bde62f3751f4'
status=subprocess.check_output(['git','status','--short']).decode()
delta=set(status.splitlines())^set(before['status'].splitlines())
assert all('task047' in n for n in delta),delta
paths=[study/n for n in ['before.json','first.png','draft.png','fit.json','fit.png','audit.json','plates.json','tests.log']]+[out/n for n in ['plates.json','mixed.json','fit.png']]+[rep/'coverage.json']+list((root/'scripts').glob('task047_*.py'))
bound={str(path.relative_to(root)):digest(path) for path in paths}
end=now();start=before['start']
events={str(f.relative_to(study)):datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat() for f in [study/'first.png',study/'draft.png',study/'build.json',study/'audit.json',study/'plates.json',out/'build.json',out/'audit.json',out/'plates.json',out/'mixed.json']}
summary=dict(task='047',stage='M3-2',status='offline pending Human review',checkpoint='CP014',head=head,gitStatusChanges=sorted(delta),parent=C,candidate=D,restored=a['restored'],installedBefore=before['original'],installedAfter=proof['originalSHA256'],historyUnchanged=True,savesRead=0,deployed=False,
 batch=batch,logicalIDs=12,completedIDs=12,portraitVariants=17,acceptedThisTask=0,firstPackageUnchangedVariants=14,firstArticleRevised=['MF7','FH34'],packageRework=['FH21','FH35','FH44'],deferredIDs=[],limitations=['H09 + MF07 fringe','MF07 + B04 lip clearance','F12 control lacks casting branch','FH05 fallback shares battle H05','no runtime verification'],
 sprites=dict(static=len(allow['static']),battle=len(allow['battle']),positionOnly=len(set(shifts)-allow['design'].keys()),checked=a['checked'],actual=a['actual'],regression=a['cp014Regression'],priorControlsNowTargets=a['priorControlsNowTargets'],blocks=sum(m['blocks'] for v in b['stats'].values() for m in v['mips'])),testsPassed=18,assemblies=dict(primary=18,posePairs=71,supplementaryIdle=4),
 gemini=dict(requests=0,pending=0,uncertain=0,accepted=0,rejected=0,usd=0,remainingTaskUSD=1.5),humanRequests=0,
 startedUTC=start,verifiedUTC=end,elapsedSecondsToVerification=round((datetime.datetime.fromisoformat(end)-datetime.datetime.fromisoformat(start)).total_seconds()),eventsUTC=events,package=str(out/'package'),review=str(out/'review'),images=p['images'],bound=bound)
print(summary['elapsedSecondsToVerification'],summary['sprites']['blocks'],delta)
if (rep/'summary.json').exists():
 old=read(rep/'summary.json')
 for k in ('verifiedUTC','elapsedSecondsToVerification','gitStatusChanges'):old[k]=summary[k]
 assert old==summary
else:dump(rep/'summary.json',summary)
