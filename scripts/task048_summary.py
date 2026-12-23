from task048_base import *
assert out.name=='r2'
pre=read(study/'baseline.json');verified=history();assert verified==pre['verified']
a=read(out/'audit.json');b=read(out/'build.json');p=read(out/'plates.json');links=read(out/'allow.json')
D=a['candidate'];verify(out/'package',D)
assert D==p['candidate']=={n:r['candidate'] for n,r in b['files'].items()}
assert a['build']==p['build']==digest(out/'build.json') and p['audit']==digest(out/'audit.json')
assert a['allow']==b['allow']==digest(out/'allow.json') and links['mapping']==mapping
assert all(digest(out/idfile(k))==h for k,h in links['wing'].items())
assert all(digest(study/'paint'/idfile(k))==h for k,h in links['design'].items())
assert a['recovery']['parent']==P and a['recovery']['checkpoint']==C
for n,r in b['files'].items():
 if 'undo' in r:assert digest(out/(n+'.undo'))==r['undo']
assert len(p['images'])==5
for n,h in p['images'].items():assert digest(out/'review'/n)==h
test=(study/'tests.log').read_text('utf16');assert 'Ran 18 tests' in test and test.strip().endswith('OK')
checks=read(out/'contact.json')
assert checks['candidate']==D and checks['image']==digest(out/'contact.png')
for i in ('7','8'):
 c=checks['checks'][i];assert not c['gaps'] and not any(c['lipOverlap'].values())
assert set(a['actual'])|set(a['unchanged'])==allowed and set(a['cumulative'])==set(read(v/'audit.json')['actual'])
cov=read('reports/task047/coverage.json')['inventory']
accepted=['FF09','MH02','MH05','MH07','FH02','FH07','FH21','FH34','FH35','FH44']
for n in accepted+['FH05']:
 r=cov[n[:2]+str(int(n[2:]))]
 assert not (set(r['static']+r['battle'])&allowed)
assert 'S2:1054' in a['sharedBattle']
paths=[out/n for n in ('build.json','allow.json','audit.json','plates.json','contact.json','contact.png')]+[rep/'mapping.json']+[study/n for n in ('baseline.json','seam.json','seam.png','first.png','study.png','refine.png','tests.log','audit.json','plates.json')]+list((root/'scripts').glob('task048_*.py'))
bound={str(path.relative_to(root)):digest(path) for path in paths}
events={str(path.relative_to(study)):datetime.datetime.fromtimestamp(path.stat().st_mtime,datetime.timezone.utc).isoformat() for path in paths if study in path.parents}
end=now()
summary=dict(task='048',status='READY FOR HUMAN ART REVIEW',stage='M3-3',checkpoint='CP014',head=verified['head'],selected='r2',package=str(out/'package'),parent=P,cp014=C,candidate=D,installedBefore=pre['verified']['installed'],installedAfter=verified['installed'],historyVerified=True,savesRead=0,deployed=False,inGameVerified=False,
 human047=dict(accepted=accepted,rework=names,face='1/6',hair='9/9',beard='0/2',external='10/17',internalRetention='14/17'),pending048=names,producedStaticBefore=42,producedStaticAfter=42,
 incrementalAllowed=sorted(allowed),actual=a['actual'],unchanged=a['unchanged'],cumulativeAllowed=read(v/'audit.json')['actual'],cumulative=a['cumulative'],checked=a['checked'],objects=a['objects'],battleProtected=a['sharedBattle'],recovery=a['recovery'],testsPassed=18,identicalBattleFrames=len(p['battle']),seam=p['gaps'],review=str(out/'review'),images=p['images'],bound=bound,
 corrections=dict(MF04='flattened lid, reserved mouth',FF04='lower opening, restrained lip',MF09='thin tense brow and asymmetric lip',MF07='tighter iris, serrated grin',FF07='steep brow, paired fangs',MB07='far wing taper',MB08='far cheek contact and trimmed tip'),
 warnings=['MB09 existing far gap','MB03/04 over MF07 upper lip','MH09 over far eye'],rework=['F07 calibration','FF04 lid and MF07 mouth refinement','r2 upper beard contact'],gemini=dict(requests=0,accepted=0,rejected=0,pending=0,uncertain=0,usd=0,remainingUSD=1),humanInterventions=0,startUTC=pre['start'],verificationUTC=end,elapsedSeconds=round((datetime.datetime.fromisoformat(end)-datetime.datetime.fromisoformat(pre['start'])).total_seconds()),eventsUTC=events)
dest=rep/'summary.json'
if dest.exists():
 previous=read(dest)
 for n in ('verificationUTC','elapsedSeconds'):summary[n]=previous[n]
 assert previous==summary
else:dump(dest,summary)
print(summary['elapsedSeconds'],len(a['sharedBattle']),p['gaps'])
