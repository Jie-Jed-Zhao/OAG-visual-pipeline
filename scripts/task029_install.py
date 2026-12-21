"""Five-file static-only experiment. No game launches or save writes."""
import task026_install as prev
import sys,shutil,json,uuid,contextlib,io
w=prev.w;game=prev.game;art=w.ROOT/'artifacts/task029';pkg=art/'final/package'
logs=art/'installation';backup=logs/'original';trial=logs/'rehearsal'
manifest=logs/'recovery-final.json'
require=prev.require;closed=prev.closed;verify=prev.verify
original={'sharedassets1.assets':'66c8b6d9209c1cfc06c7aa31992e8a0cec69015df1d98aa271699d2f069b8ecf',
'sharedassets2.assets':w.COMPANION,'sharedassets2.assets.resS':w.ORIGINAL,
'sharedassets1.assets.resS':'d95c53a3e42d67bdc01a1f9f760f1b098388751f4c9b6e5f83ec81a39ca0441d',
'resources.assets.resS':prev.original[0]}
companion=game/'resources.assets'
def state(folder):
 verify(companion,prev.companions[0]);closed()
 for n in original:w.no_reparse(folder/n)
 return {n:w.digest(folder/n) for n in original}
def check(folder,table):
 for n,h in table.items():verify(folder/n,h)
def swap(folder,n,reverse=False):
 w.TARGET=folder/n;w.ASSETS=companion;w.COMPANION=prev.companions[0];w.GAME=folder
 w.SIZE=(backup/n).stat().st_size;w.closed=closed;w.REP=logs
 with contextlib.redirect_stdout(io.StringIO()):
  if reverse:w.replace(backup/n,candidate[n],original[n],'restore29')
  else:w.replace(pkg/n,original[n],candidate[n],'deploy29')
 try:print('restored' if reverse else 'installed',n,flush=True)
 except (OSError,ValueError) as exc:w.warn_io('swap progress failed',exc)
def restore(folder):
 closed();live=state(folder)
 require(all(live[n] in (original[n],candidate[n]) for n in original),'Unknown resource state, stop')
 check(backup,original)
 for n in reversed(original):
  if live[n]!=original[n]:swap(folder,n,True)
 require(state(folder)==original,'Restore failed')
def deploy(folder,fail=False):
 require(state(folder)==original,'Installation not original')
 check(backup,original);check(pkg,candidate)
 try:
  for i,n in enumerate(original):
   swap(folder,n)
   if fail and i==2:raise InterruptedError('partial29')
  require(state(folder)==candidate,'Deployment mismatch')
 except BaseException:
  restore(folder);raise
def record(label):
 hashes=state(game)
 (logs/(label+'-'+uuid.uuid4().hex+'.json')).write_text(json.dumps(dict(files=hashes,saves=prev.savehash()),indent=2))
 print(label,'original' if hashes==original else 'candidate' if hashes==candidate else 'MIXED')
if __name__=='__main__':
 mode=sys.argv[1];require(mode in ('prepare','deploy','restore','check'),'Unknown mode')
 closed()
 for path in [game,art,backup,trial,pkg,manifest]:w.no_reparse(path)
 if mode=='prepare':
  require(state(game)==original,'Unexpected installed baseline')
  q=json.loads((art/'final/verification.json').read_text())
  require(len(q['slots'])==16 and max(q['cropMAE'])<5 and len(q['probes'])==4,'Build verification incomplete')
  require({n:d['before'] for n,d in q['files'].items()}==original,'Build baseline mismatch')
  candidate={n:d['candidate'] for n,d in q['files'].items()}
  require(all(candidate[n]!=original[n] for n in original),'Empty change')
  check(pkg,candidate)
  for f in [backup,trial]:
   f.mkdir(parents=True,exist_ok=True)
   for n,h in original.items():
    w.no_reparse(f/n)
    if not (f/n).exists():shutil.copyfile(game/n,f/n)
    verify(f/n,h)
  print('backup OK',flush=True)
  try:deploy(trial,True)
  except InterruptedError as e:require(str(e)=='partial29','Unexpected interruption')
  else:raise RuntimeError('Failure injection missing')
  require(state(trial)==original,'Partial rollback failed')
  print('partial recovery OK',flush=True)
  deploy(trial);restore(trial)
  require(state(game)==original,'Installation changed')
  manifest.write_text(json.dumps(dict(original=original,candidate=candidate,partial=3,complete=True),indent=2))
  record(mode)
 else:
  data=json.loads(manifest.read_text());candidate=data['candidate']
  require(data['original']==original and set(candidate)==set(original) and data['partial']==3 and data['complete'],'Bad manifest')
  if mode=='deploy':record('before');deploy(game)
  if mode=='restore':restore(game)
  record(mode)
