"""Task049 only. No game launch. Use project Python -B on the Windows host."""
import os,sys,json,shutil,hashlib,subprocess,uuid
from pathlib import Path
from task045_install import t,game,backup,root,A,C,now,require
w=t.w
art=root/'artifacts/task049'
pkg=root/'artifacts/task048/r2/package'
manifest=art/'recovery.json'
T={'sharedassets1.assets':'5dbbf62079d11eb05c612aca4fd76e555ba41e4c76905be6acfef9ff2497e85d',
'sharedassets1.assets.resS':'2bc884edb7cf88161bdb8d4f3ac725b0909ece5209de29e47ceba7f4a525c60d',
'sharedassets2.assets':'4ee969ea8d5ec8cd818e00955ca38f5340b832df54b79fe58e4da6601bfc0007',
'sharedassets2.assets.resS':'6807f25c44f288d8ecca06a7cd2da0199d7cec4aa7d298d5a8a62081fd8af042',
'resources.assets.resS':'18d2077d2f4ca0d4efebf45825e93e8af41b7b190397b9f0e6f5a9683f9858a3'}
head='d4f1e1cb1da41654f8229f5dd9f4bde62f3751f4'
comp=t.prev.companions[0]
def read(p):return json.loads(p.read_bytes())
def persist(p,d):
 w.no_reparse(p)
 with p.open('x',encoding='utf8') as f:
  json.dump(d,f,indent=2,ensure_ascii=False);f.flush();os.fsync(f.fileno())
def note(msg):
 with (art/'resume.md').open('a',encoding='utf8') as f:
  f.write('\n'+now()+' '+msg+'\n');f.flush();os.fsync(f.fileno())
def summary(data):return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
def saves():
 w.no_reparse(w.SAVE);require(w.SAVE.is_dir(),'Missing save directory')
 records=[]
 for p in sorted(w.SAVE.glob('*.save')):
  w.no_reparse(p);s=p.stat();h=w.digest(p);z=p.stat()
  require((s.st_size,s.st_mtime_ns)==(z.st_size,z.st_mtime_ns),'Save activity')
  records.append((p.name,s.st_size,s.st_mtime_ns,h))
 require(records,'No save inventory')
 return dict(count=len(records),sha256=summary(records))
def space():
 sizes=[(backup/n).stat().st_size for n in A]
 free=shutil.disk_usage(game).free;local=shutil.disk_usage(root).free
 require(free>2*max(sizes)+268435456,'Staging space')
 return dict(game=free,local=local,largest=max(sizes),total=sum(sizes))
def identify(live):
 require(set(live)==set(A) and all(live[n] in (A[n],T[n]) for n in A),'Unknown installation; no replacement')
 return 'A' if live==A else 'T' if live==T else 'mixed'
def snapshot():
 t.closed();live=t.state(game);t.check(backup,A)
 return dict(installed=live,state=identify(live),backup=A,companion=w.digest(t.companion),saves=saves())
def pins():
 return dict(task='049',original=A,target=T,backup=str(backup),package=str(pkg),destination=str(game),companion=comp)
def proof():
 require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip()==head,'HEAD')
 cp=read(root/'reports/checkpoint014/evidence.json')
 require(cp['originalSHA256']==A and cp['jointSHA256']==C and cp['companionSHA256']==comp,'CP014')
 t.check(root/'artifacts/task045/package',C)
 m=read(root/'artifacts/task045/installation/recovery.json')
 require(m['proof']['A']==A and m['proof']['C']==C,'Historical manifest')
 history={}
 for i,dest in [(47,'v2'),(48,'r2')]:
  path=root/f'reports/task0{i}/summary.json';r=read(path);folder=root/f'artifacts/task0{i}'/dest
  history[str(i)]=w.digest(path)
  require(r['parent']==(C if i==47 else previous),'Wrong parent')
  previous=r['candidate']
  for n,h in r['bound'].items():t.verify(root/n,h)
  for n,h in r['images'].items():t.verify(folder/'review'/n,h)
  a=read(folder/'audit.json');b=read(folder/'build.json')
  require(a['candidate']==previous=={n:v['candidate'] for n,v in b['files'].items()} and a['build']==w.digest(folder/'build.json') and b['allow']==w.digest(folder/'allow.json'),'QA binding')
  t.check(folder/'package',previous)
 require(previous==T and r['selected']=='r2' and r['recovery']['checkpoint']==C,'Wrong revision')
 require(all((pkg/n).stat().st_size==(backup/n).stat().st_size for n in A),'Size mismatch')
 return dict(head=head,summary=history,cp=w.digest(root/'reports/checkpoint014/evidence.json'),tool=w.digest(Path(__file__)),helpers={p.name:w.digest(p) for p in map(lambda x:root/'scripts'/x,['task017_installation.py','task026_install.py','task029_install.py','task045_install.py'])})
def change(folder,dest,run,guard,partial=False):
 live=t.state(folder);identify(live);reverse=dest==A
 require(reverse or live==A,'Deployment requires original')
 t.check(backup,A)
 if not reverse:t.check(pkg,T)
 t.closed();guard()
 t.pkg=pkg;t.candidate=T;t.logs=run
 for j,n in enumerate(reversed(A) if reverse else A):
  if live[n]==dest[n]:continue
  guard();t.closed()
  persist(run/f'{j}-intent.json',dict(name=n,utc=now(),before=live[n],after=dest[n]))
  t.swap(folder,n,reverse)
  persist(run/f'{j}-done.json',dict(name=n,sha256=w.digest(folder/n),utc=now()))
  if partial and j==2:raise InterruptedError('trial only')
 require(t.state(folder)==dest,'Final state mismatch')
 guard()
def journal(run,dest):
 files=list(run.glob(('deploy29' if dest==T else 'restore29')+'-*.json'))
 records=[read(p) for p in files]
 done=[read(p) for p in run.glob('*-done.json')]
 require({x['name']:x['sha256'] for x in done}=={Path(x['target']).name:x['after_sha256'] for x in records},'Event mismatch')
 for x in records:
  n=Path(x['target']).name
  require(x['status']=='VERIFIED' and x['temporary_consumed'] and x['after_sha256']==dest[n] and x['companion_sha256']==comp,'Invalid event')
 if dest==T:require(len(records)==5 and {x['name'] for x in done}==set(T),'Incomplete journal')
 return {p.name:w.digest(p) for p in run.glob('*.json') if p.name!='readback.json'}
def prepare():
 require(not manifest.exists(),'Existing batch')
 start=now();before=snapshot();require(before['state']=='A','Not original')
 disk=space();require(disk['local']>disk['total']+2*disk['largest']+268435456,'Trial space')
 evidence=proof()
 run=art/('trial-'+uuid.uuid4().hex);run.mkdir()
 persist(run/'before.json',dict(before=before,proof=evidence,disk=disk))
 note(f'预检通过，安装及备份 A、048 r2 T 各 5/5。{run.name}/before.json。演练中，未写安装。中断先 status。')
 log=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04[26].py','-v'],cwd=root,capture_output=True)
 require(log.returncode==0 and b'Ran 18 tests' in log.stderr,'Regression failed')
 (run/'tests.log').write_bytes(log.stderr)
 trial=run/'files';trial.mkdir()
 for n in A:shutil.copyfile(backup/n,trial/n)
 sentinel=trial/'unrelated';sentinel.write_bytes(b'control')
 fake=run/'mock-inventory';fake.write_bytes(b'initial')
 def operation(mode,dest,partial=False):
  path=run/mode;path.mkdir();h=w.digest(fake)
  change(trial,dest,path,lambda:t.verify(fake,h),partial)
  return journal(path,dest)
 for mode in ['source','destination']:
  try:
   if mode=='source':t.verify(sentinel,T[next(iter(T))])
   else:identify(dict(A,**{next(iter(A)):w.digest(sentinel)}))
  except RuntimeError:pass
  else:raise RuntimeError('Unknown identity accepted')
 try:operation('interrupt',T,True)
 except InterruptedError as ex:require(str(ex)=='trial only','Unexpected interruption')
 else:raise RuntimeError('No interruption')
 mixed=t.state(trial);require(identify(mixed)=='mixed' and sum(mixed[n]==T[n] for n in A)==3,'Bad partial')
 recovery=operation('partial-recovery',A)
 deployed=operation('deploy',T)
 fake.write_bytes(b'changed during simulated gameplay')
 restored=operation('restore',A)
 require(sentinel.read_bytes()==b'control' and snapshot()==before,'Protection')
 persist(manifest,dict(start=start,utc=now(),pins=pins(),proof=evidence,before=before,disk=disk,trial=run.name,tests=w.digest(run/'tests.log'),partial=mixed,partialRecovery=recovery,deployed=deployed,restored=restored,unknownRejected=True,unrelatedPreserved=True,changedMockInventoryPreserved=True))
 note('演练及 18 测试通过，安装仍 A。见 recovery.json。下一步 deploy；中断先 status，已知混合态关闭游戏后 restore。')
 print('Prepared',run.name,flush=True)
def readback(run):
 data=read(run/'operation.json');dest=data['destination']
 require(dest in (A,T) and data['pins']==pins(),'Bad operation')
 after=snapshot()
 require(after['installed']==dest and after['companion']==comp and after['saves']==data['before']['saves'],'Independent verification failed')
 if dest==T:
  t.check(pkg,T)
  require(data['manifest']==w.digest(manifest) and read(manifest)['pins']==pins(),'Manifest mismatch')
 events=journal(run,dest);t.closed()
 persist(run/'readback.json',dict(pid=os.getpid(),utc=now(),after=after,events=events))
 print('Independent readback',after['state'],after['saves']['count'],flush=True)
def operate(dest):
 run=art/(('deploy-' if dest==T else 'restore-')+uuid.uuid4().hex);run.mkdir()
 disk=space()
 if dest==T:
  m=read(manifest)
  require(m['pins']==pins() and m['proof']==proof(),'Batch mismatch')
  trial=art/m['trial'];require(trial.parent==art and trial.name.startswith('trial-'),'Invalid trial')
  t.verify(trial/'tests.log',m['tests'])
  require(m['unknownRejected'] and m['unrelatedPreserved'] and m['changedMockInventoryPreserved'] and identify(m['partial'])=='mixed','Rehearsal')
  for label,k in [('deploy','deployed'),('restore','restored'),('partial-recovery','partialRecovery')]:
   require(journal(trial/label,T if label=='deploy' else A)==m[k],'Trial evidence mismatch')
  t.check(trial/'files',A)
 before=snapshot()
 if dest==T:require(before==m['before'] and before['installed']==A,'Protection state changed')
 persist(run/'operation.json',dict(utc=now(),pid=os.getpid(),before=before,pins=pins(),destination=dest,disk=disk,manifest=w.digest(manifest) if dest==T else None))
 note(f'{run.name} 逐项进度见 intent/done。中断先 status，未知状态停写。已知 A/T 混合态关闭游戏后执行 restore。')
 try:
  change(game,dest,run,lambda:require(saves()==before['saves'],'Saves changed'))
  subprocess.run([sys.executable,'-B',__file__,'readback',run.name],check=True)
  record=read(run/'readback.json')
  require(record['pid']!=os.getpid() and record['after']['installed']==dest,'Readback')
 except BaseException:
  if dest==T:
   state=snapshot()
   if state['state']!='A':operate(A)
  raise
 note(run.name+' 独立回读通过，'+('T 已安装，等待人工实机及后续明确恢复指令。' if dest==T else 'A 已恢复。'))
 print(run.name,flush=True)
if __name__=='__main__':
 require(root==Path(r'__WORK_VOLUME__\OAG-Workspace')==Path.cwd(),'Workspace')
 for p in (game,backup,art,manifest,t.companion,pkg):w.no_reparse(p)
 t.closed()
 mode=sys.argv[1]
 if mode=='prepare':prepare()
 elif mode=='status':print(snapshot())
 elif mode=='deploy':operate(T)
 elif mode=='restore':operate(A)
 elif mode=='readback':
  run=art/sys.argv[2];require(run.parent==art and run.name.startswith(('deploy-','restore-')),'Invalid run')
  readback(run)
 else:raise ValueError(mode)
