"""Task053 only. Retain Task049 engine in its own module for historical proof."""
import sys,types
from pathlib import Path
import task049_install as old
from task049_install import t,w,root,game,backup,A,comp,read,require,persist,now
art=root/'artifacts/task053'
manifest=art/'recovery.json'
pkg=root/'artifacts/task052/r2/package'
head='c72c136809cefcd3947ee0e6ba6d3e817eba803f'
T={**old.T,'sharedassets1.assets.resS':'1eac68cf2eeff3acc0ce480d20619b2780b9ffef9209fc3de19da023303db300',
   'sharedassets2.assets':'1a0165be59b0fa509d78297613ac38db0342fca24602b45c3735fdcedae7d744',
   'sharedassets2.assets.resS':'d645bc9048efc3619a97ce922fee8525fcd8724281ccc2f9250e136f9e76ada7'}
engine=Path(old.__file__)
t.verify(engine,'4c07a2fb915e5bcff16f6299d58c12c1af9ca5032952f487d203ca9949927659')
def pins():
 return dict(task='053',original=A,target=T,backup=str(backup),package=str(pkg),destination=str(game),companion=comp)
def proof():
 # Retain all historical checks with current HEAD, then continue the chain to r2.
 history=types.FunctionType(old.proof.__code__,dict(vars(old),head=head))()
 cp=root/'reports/checkpoint015/evidence.json'
 t.verify(cp,'b118d54fd358ee28b8e2fe96a72373533695b9b241a93a2b56e84888c6aeac93')
 freeze=read(cp)
 require(freeze['originalSHA256']==A and freeze['task048r2SHA256']==old.T,'CP015')
 for name,h in freeze['reportsSHA256'].items():t.verify(root/name,h)
 for name,h in read(root/'reports/task049/summary.json')['proof']['helpers'].items():t.verify(engine.parent/name,h)
 identity=root/'reports/task052/summary.json'
 t.verify(identity,'63fffe184c1a6a37261f5476b92e5532453457edf2d6731906eee635d7549eff')
 final=read(identity);mid=read(root/'reports/task050/summary.json')
 require(final['head']==mid['head']==head and final['selected']=='r2' and Path(final['package'])==pkg and final['candidate']==T,'T53 revision')
 require(mid['selected']=='r1' and mid['parent']==old.T and mid['candidate']==final['parent']==final['recovery']['050'] and final['recovery']['CP015']==old.T,'Parents')
 for r,path in [(mid,root/'artifacts/task050'),(final,pkg.parent)]:
  for n,h in r['bound'].items():t.verify(root/n,h)
  for n,h in r['images'].items():t.verify(path/'review'/n,h)
  b=read(path/'build.json');a=read(path/'audit.json')
  require(a['candidate']==r['candidate']=={n:x['candidate'] for n,x in b['files'].items()} and b['allow']==w.digest(path/'allow.json'),'Build')
  require({n:x['before'] for n,x in b['files'].items()}==r['parent'],'Parent')
  for n,x in b['files'].items():
   if x['candidate']!=x['before']:t.verify(path/(n+'.undo'),x['undo'])
  t.check(path/'package',r['candidate'])
 rec=read(pkg.parent/'recovery.json')
 require(rec['candidate']==T and rec['r1']==mid['candidate'] and rec['CP015']==old.T and rec['build']==w.digest(pkg.parent/'build.json') and a['recovery']==w.digest(pkg.parent/'recovery.json'),'Recovery')
 require(set(T)==set(A) and all(T[n]!=A[n] and (pkg/n).stat().st_size==(backup/n).stat().st_size for n in A),'Targets')
 require(not any(game.glob('*.task017-*.tmp')),'Inspect stale staging files')
 return dict(head=head,tool=w.digest(Path(__file__)),engine=history,cp=w.digest(cp),candidate=w.digest(identity),recovery=w.digest(pkg.parent/'recovery.json'))
# Bind the pinned batch engine to this namespace, including the independent child entry point.
import os,json,hashlib,shutil,subprocess,uuid
for name in ('note','summary','saves','space','identify','snapshot','change','journal','prepare','readback','operate'):
 fn=getattr(old,name)
 globals()[name]=types.FunctionType(fn.__code__,globals(),name,fn.__defaults__)
append_note=note
def note(msg):
 append_note(msg.replace('048 r2 T','052 r2 T53'))
if __name__=='__main__':
 require(root==Path(r'__WORK_VOLUME__\OAG-Workspace')==Path.cwd(),'Workspace')
 for p in (game,backup,art,manifest,t.companion,pkg):w.no_reparse(p)
 t.closed()
 mode=sys.argv[1]
 if mode=='prepare':prepare()
 elif mode=='status':print(snapshot())
 elif mode=='deploy':operate(T)
 elif mode=='restore':
  require(read(manifest)['pins']==pins(),'Wrong restoration batch')
  operate(A)
 elif mode=='readback':
  run=art/sys.argv[2];require(run.parent==art and run.name.startswith(('deploy-','restore-')),'Invalid run')
  readback(run)
 else:raise ValueError(mode)
