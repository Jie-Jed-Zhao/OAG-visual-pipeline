"""Summarize a specific verified Stage A operation. No installation writes."""
from task053_install import *
from datetime import datetime
require(len(sys.argv)==2,'Specify deployment directory name')
run=art/sys.argv[1]
require(run.parent==art and run.name.startswith('deploy-'),'Run path')
m=read(manifest);op=read(run/'operation.json');rb=read(run/'readback.json')
require(op['manifest']==w.digest(manifest) and op['pins']==m['pins']==pins(),'Proof')
require(op['before']==m['before'] and op['before']['installed']==A and op['destination']==T,'Start')
after=rb['after']
require(rb['pid']!=op['pid'] and after['installed']==T and after['state']=='T' and after['backup']==A and after['companion']==comp and after['saves']==op['before']['saves'],'Readback')
require(journal(run,T)==rb['events'],'Events')
for i,n in enumerate(A):
 intent=read(run/f'{i}-intent.json');done=read(run/f'{i}-done.json')
 require(intent['name']==done['name']==n and intent['before']==A[n] and intent['after']==done['sha256']==T[n],'Journal')
paths=[art/m['trial']/'before.json',engine,root/'reports/task052/summary.json',Path(__file__),manifest,run/'operation.json',run/'readback.json',art/m['trial']/'tests.log',root/'scripts/task053_install.py',root/'docs/task053.md']
summaryA=dict(task='053',stage='A',status='DEPLOYED — WAITING FOR HUMAN IN-GAME VALIDATION',checkpoint='CP015',head=head,
 startUTC=m['start'],deployedReadbackUTC=rb['utc'],elapsedSeconds=round((datetime.fromisoformat(rb['utc'])-datetime.fromisoformat(m['start'])).total_seconds()),
 authorization='Task053 explicit Stage A only',humanInterventions=0,gameLaunched=False,paidUSD=0,
 offline=dict(task052='PASS',MB09='PASS',slots=98,checkpointSlots=42,produced=54,remaining=44),revision='Task052 r2',writerPID=op['pid'],readerPID=rb['pid'],
 stageB='pending explicit instruction',inGameObservations=[],batch=m['trial'],operation=run.name,expected=pins(),before=op['before'],after=after,
 independentProcess=True,savesUnchanged=True,events=rb['events'],proof=m['proof'],tests=18,
 rehearsal=dict(partialAfter=3,fullDeploy=True,fullRestore=True,unknownRejected=m['unknownRejected'],unrelatedPreserved=m['unrelatedPreserved'],mockInventoryChangePreserved=m['changedMockInventoryPreserved']),
 bound={str(p.relative_to(root)):w.digest(p) for p in paths})
persist(root/'reports/task053/summary.json',summaryA)
print(summaryA['elapsedSeconds'],after['saves'])

