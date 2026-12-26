"""Readback retry only. Never invoke replacement."""
from task069_install import *
run=work/'deploy-0ecb0cbe1050450b962a417e1b2ad4c6'
op=read(run/'operation.json')
assert op['before']==A and op['goal']==T and op['manifest']==digest(work/'recovery.json')
assert read(run/'failure.json')['actual']==read(run/'complete.json')['installed']==T
assert read(run/'preflight.json')['tool']==digest(root/'scripts/task069_install.py')
for i,n in enumerate(names):
 intent=read(run/f'{i}-intent.json');done=read(run/f'{i}-done.json')
 assert intent['old']==A[n] and intent['new']==done['sha256']==T[n]
 assert token(game/n)==done['token']==intent['stagedToken']
assert not list(game.glob('*.task069-*.tmp'))
rb=child(run)
assert rb['installed']==rb['package']==T and rb['backup']==A and rb['assets']['folder']==str(game)
record(run/'reconciliation.json',failure=digest(run/'failure.json'),reason='Task024 bootstrap pinned to original metadata. Bootstrap from independently verified trial A, then load6 from actual installation.',loader=digest(root/'scripts/task069_assets.py'),replacedAgain=False,savesSincePreparation=rb['saves']==read(work/'recovery.json')['saves'])
report(run,rb,'STAGE_A_VERIFIED')
