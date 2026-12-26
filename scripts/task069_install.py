"""Task069 host operations. Stage B restore requires separate Human authorization."""
from task069_swap import *
from task069_assets import inspect6
def snapshot():
 checkManifest();guard()
 d=hashes(live);print('installed',d,flush=True);known(d)
 return d
def preflight(run,start,deploy):
 free=space();health=guard();checkManifest()
 if deploy:
  proof=read(rep/'rehearsal.json')
  assert proof['original']==A and proof['candidate']==T and proof['engine']==digest(root/'scripts/task069_swap.py')
  assert proof['manifest']==digest(work/'recovery.json') and len(proof['simulated'])==64
  assert verifyT()==T
  assert not any(game.glob('*.tmp'))
 assert originals()==A and snapshot()==start
 for p in live.values():exclusive(p)
 ss=saves()
 record(run/'preflight.json',installed=start,classes=identity(start),exclusiveReadWriteDelete=True,free=free,original=A,candidate=T,saves=ss,tool=digest(Path(__file__)),**health)
 return ss
def child(run):
 subprocess.run([sys.executable,'-B',__file__,'readback',run.name],check=True)
 rb=read(run/'readback.json')
 assert rb['pid']!=os.getpid() and rb['installed']==read(run/'operation.json')['goal'] and rb['savesUnchanged']
 return rb
def readback(run):
 op=read(run/'operation.json');dest=op['goal'];assert dest in (T,A)
 d=snapshot();assert d==dest
 orig=originals();assets=None;source=None
 if dest==T:
  source=verifyT();assets=inspect6(game)
 for j,n in enumerate(op['sequence']):
  assert read(run/f'{j}-done.json')['sha256']==read(run/f'{j}-intent.json')['new']==d[n]
 ss=saves();same=ss==read(run/'preflight.json')['saves']
 guard()
 record(run/'readback.json',pid=os.getpid(),installed=d,classes=identity(d),installedIdentity=sig(d),backup=orig,package=source,assets=assets,saves=ss,savesUnchanged=same)
 assert same
def report(run,rb,status):
 result=dict(status=status,run=str(run),installed=rb['installed'],identity=rb['installedIdentity'],original=A,fullPackage=T,originalBackup=strings(back),candidateIdentity=pin,official='CP016',commit=head,offlineAccepted=True,humanRuntimeVerified=False,savesUnchanged=rb['savesUnchanged'],readback=digest(run/'readback.json'),manifest=digest(work/'recovery.json'),rehearsal=digest(rep/'rehearsal.json'),resources=len((rb['assets'] or {}).get('verified',{})),parentPID=os.getpid(),readerPID=rb['pid'])
 record(run/'result.json',**result)
 record(rep/('summary.json' if status=='STAGE_A_VERIFIED' else run.name+'.json'),**result)
 print(status,run.name,flush=True)
def recoverable(run,d):
 assert known(d)=='mixed'
 op=read(run/'operation.json');assert op['before']==A and op['goal']==T
 seenOriginal=False
 for i,n in enumerate(names):
  if d[n]==A[n]:
   assert not (run/f'{i}-done.json').exists() and token(game/n)==op['initialTokens'][n]
   seenOriginal=True
  else:
   intent=read(run/f'{i}-intent.json')
   assert not seenOriginal and intent['name']==n and intent['new']==T[n] and intent['stagedToken']==token(game/n)
def execute(mode,prior=None):
 deploy=mode=='deploy'
 if deploy:
  assert not list(work.glob('deploy-*')) and not (rep/'summary.json').exists()
  start=A
 elif mode=='restore':
  assert read(rep/'summary.json')['status']=='STAGE_A_VERIFIED'
  start=T
 else:
  assert mode=='safety' and prior.parent==work and prior.name.startswith('deploy-')
  start=snapshot();recoverable(prior,start)
 run=batch(mode);print(run,flush=True)
 record(run/'start.json',type=mode,previous=str(prior),journal=run.name,expected=start)
 ss=preflight(run,start,deploy)
 if mode=='safety':recoverable(prior,start)
 def check():
  guard();assert saves()==ss
 try:
  transition(game,run,start,T if deploy else A,check)
  rb=child(run)
 except BaseException as ex:
  actual=hashes(live)
  record(run/'failure.json',error=repr(ex),actual=actual,classes=identity(actual))
  print('STOP',actual,flush=True)
  if deploy and known(actual)=='mixed':execute('safety',run)
  raise
 report(run,rb,'STAGE_A_VERIFIED' if deploy else 'ORIGINAL_A_VERIFIED')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode in ('readback','safety'):
  name=sys.argv[2];assert re.fullmatch('(deploy|restore|safety)-[0-9a-f]{32}',name)
  if mode=='readback':readback(work/name)
  else:execute(mode,work/name)
 elif mode in ('deploy','restore'):execute(mode)
 elif mode=='status':
  d=hashes(live);print(d,identity(d));print(known(d));guard();originals()
 else:raise ValueError(mode)
