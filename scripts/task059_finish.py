from task059_audit import *
if __name__=='__main__':
 assert not (rep/'summary.json').exists()
 audit=read(out/'audit.json')
 for p in [out/'audit.json',out/'recovery.json',rep/'battle.json',rep/'mips.json',rep/'indirect.json',rep/'consumers.json']:assert read(p)['candidate']==F
 assert digest(out/'allow.json')==audit['allow']==b['allow'] and digest(out/'build.json')==audit['build']
 assert digest(out/'recovery.json')==audit['recovery']
 assert all(digest(out/idfile(k))==h for k,h in a['design'].items())
 assert len(read(rep/'battle.json')['frames'])==32
 views=[out/'review'/('%02d.png'%i) for i in range(1,10)]
 stage('review inspected; final regression and guards pending',names,'finish.py',views+[rep/'battle.json',rep/'mips.json'])
 cmd=[sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04*.py','-v']
 res=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
 assert b'Ran 18 tests' in res.stdout and res.stdout.strip().endswith(b'OK')
 with (rep/'regression.txt').open('wb') as f:f.write(res.stdout)
 verify(dest,F);data=guard();assert data==read(rep/'before.json')
 bind(rep/'after.json',dict(**data,candidate=F))
 h=read('reports/task058/coverage.json')
 accepted=set(h['本批'])|{g+'%02d'%int(k[2:]) for g in ('MH','FH') for k in h['正式基线'][g]['ids']}
 assert len(accepted)==30 and set(inventory)-accepted==set(names)
 assert set(audit['actual'])==set().union(*(selected(n).keys() for n in names))
 covered={g:sorted(n for n in inventory if n.startswith(g)) for g in ('MH','FH')}
 assert list(map(len,covered.values()))==[27,29]
 coverage=dict(candidate=F,parent=P,official='CP016 54/98',humanOffline='058 r3 65/98',acceptedHair=sorted(accepted),produced=names,verified=names,humanPending=names,allHair=covered,remainingHair=[],remainingBeard=h['正式基线']['MB']['todo'],totals=dict(MH='27/27',FH='29/29',hair='56/56',general='91/98'),audit=digest(out/'audit.json'))
 bind(rep/'coverage.json',coverage)
 paths=[*views,*out.glob('*.json'),*out.glob('*.undo'),*rep.glob('*.json'),rep/'regression.txt',*here.glob('task059_*.py'),out/'first.png',parent/'audit.json',root/'reports/task058/acceptance.json',root/'reports/task058/coverage.json',root/'reports/checkpoint016/evidence.json']
 end=now();start=json.loads((rep/'resume.jsonl').read_text().splitlines()[0])['stage'].split()[1]
 duration=round((datetime.datetime.fromisoformat(end)-datetime.datetime.fromisoformat(start)).total_seconds())
 issues=['FH41 / MH46 / MH37 original skin slits retained; see 09','MH04 distant mip5+ unresolved','runtime menu, filtering, poses and animations unverified']
 summary59=dict(status='Offline verified, pending Human acceptance',humanAccepted=False,gameVerified=False,checkpoint=False,official='CP016',parent=P,candidate=F,package='artifacts/task059/package',totals=coverage['totals'],completed=names,deferredHair=[],references=[len(m['static']),len(m['battle'])],changedStatic=len(audit['changedStatic']),changedBattle=len(audit['changedBattle']),textures=len(a['groups']),fingerprints=audit['checked'],battleControls=audit['battle'],sharedChanges=[],indirect={'FH13':'RecruitPriest','MH39':'TestShield'},material='056 C 40% once, 030 battle',exceptions=['MH47 shaved middle uses no extra strokes'],geometryChanges=0,firstArticle=['MH14','MH19','MH33','MH37','FH27','FH43'],retained=26,artRework=0,previewCorrections=['include middle','place middle above head outline'],auditFix='fallback sort for unindexed Sprite IDs',regression=18,reverse=['r3 5/5','055 5/5','CP016 5/5'],protection='A and backup 5/5, companion matched before and after',externalCalls=0,USD=0,humanInterventions=0,startUTC=start,endUTC=end,secondsToFinalChecks=duration,limitations=issues,reviewOrder=[3,4,6,9,5,7,8,1,2],SHA256={p.relative_to(root).as_posix():digest(p) for p in paths})
 bind(rep/'summary.json',summary59)
 stage('verified offline; Human review pending. Verification only',names,'base.py',[rep/'summary.json'],issues)
 print(duration,digest(rep/'summary.json'))
