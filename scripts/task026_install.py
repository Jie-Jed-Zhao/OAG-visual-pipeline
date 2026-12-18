"""Task026 only. Explicit modes. Original backups and frozen hashes suffice for restore."""
import sys, json, shutil, uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import task017_installation as w
root=w.ROOT;art=root/'artifacts/task026';logs=art/'installation';backup=logs/'original'
game=w.GAME
names=['resources.assets.resS','sharedassets2.assets.resS']
original=['eff175045c53a300587ffb4a6a581f29dc320c7a668817e2e23e7d4d5a83ddf6',w.ORIGINAL]
companions=['8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1',w.COMPANION]
def require(ok,msg):
 if not ok:raise RuntimeError(msg)
def closed():
 require(not [p for p in w.processes() if p['name']=='our adventuring guild.exe'],'Game active')
def verify(p,h):
 w.no_reparse(p);require(w.digest(p)==h,'Hash mismatch '+str(p))
def state(folder):
 for i,n in enumerate(names):verify(folder/n[:-5],companions[i])
 return [w.digest(folder/n) for n in names]
def savehash():
 return {p.name:w.digest(p) for p in w.SAVE.glob('*.save')}
def record(label,data):
 (logs/(label+'-'+uuid.uuid4().hex+'.json')).write_text(json.dumps(data,indent=2))
def swap(folder,i,deploy):
 n=names[i];w.GAME=folder;w.TARGET=folder/n;w.ASSETS=folder/n[:-5];w.COMPANION=companions[i]
 w.SIZE=(backup/n).stat().st_size;w.closed=closed;w.REP=logs
 if deploy:w.replace(art/'package'/n,original[i],candidate[i],'deploy26')
 else:w.replace(backup/n,candidate[i],original[i],'restore26')
def restore(folder):
 live=state(folder)
 require(all(x in (original[i],candidate[i]) for i,x in enumerate(live)),'Unknown state. Stop.')
 for i in reversed(range(2)):
  if live[i]!=original[i]:swap(folder,i,False)
 require(state(folder)==original,'Original pair not restored')
def deploy(folder,fail=False):
 require(state(folder)==original,'Expected originals')
 try:
  swap(folder,0,True)
  if fail:raise InterruptedError('simulated')
  swap(folder,1,True)
  require(state(folder)==candidate,'Pair failed')
 except Exception:
  restore(folder);raise
if __name__=='__main__':
 mode=sys.argv[1];require(mode in ('prepare','deploy','restore','check'),'Invalid mode')
 closed();w.no_reparse(art);w.no_reparse(game)
 for n in names:w.no_reparse(game/n)
 manifest=logs/'recovery.json'
 if mode=='prepare':
  require(state(game)==original,'Original baseline mismatch')
  backup.mkdir(exist_ok=True,parents=True)
  v=json.loads((art/'verification.json').read_text())['streams']
  candidate=[v[x]['candidate'] for x in ('R','S2')]
  trial=logs/'rehearsal';trial.mkdir(exist_ok=True)
  for i,n in enumerate(names):
   if not (backup/n).exists():shutil.copyfile(game/n,backup/n)
   verify(backup/n,original[i]);verify(art/'package'/n,candidate[i])
   for f in (n,n[:-5]):shutil.copyfile(game/f,trial/f)
  try:deploy(trial,True)
  except InterruptedError as exc:require(str(exc)=='simulated','Unexpected interruption')
  else:raise RuntimeError('Expected simulated failure')
  require(state(trial)==original,'Partial rollback failed')
  deploy(trial);restore(trial)
  require(state(game)==original,'Baseline changed')
  manifest.write_text(json.dumps(dict(candidate=candidate,original=original,partialRollback=True,fullRollback=True),indent=2))
  print('Rehearsals passed',candidate)
 else:
  candidate=json.loads(manifest.read_text())['candidate']
  for i,n in enumerate(names):verify(backup/n,original[i])
  if mode=='deploy':
   for i,n in enumerate(names):verify(art/'package'/n,candidate[i])
   record('before',dict(saves=savehash(),hashes=state(game)))
   deploy(game)
  if mode=='restore':restore(game)
  hashes=state(game);record('after-'+mode,dict(saves=savehash(),hashes=hashes))
  print('Installed',hashes)
