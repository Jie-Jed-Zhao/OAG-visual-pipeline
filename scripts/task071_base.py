"""Task071 only. Read-only game preflight and independent original protection."""
import os,sys,uuid,re,json,datetime,hashlib,shutil,subprocess
from pathlib import Path
from task026_install import w,require,closed
if not __debug__:raise RuntimeError('Assertions required')
root=Path(r'__WORK_VOLUME__\OAG-Workspace')
game=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
assert root==Path.cwd()==w.ROOT and game==w.GAME
work=root/'artifacts/task071';rep=root/'reports/task071';pkg=root/'artifacts/task070/package'
old=root/'artifacts/task029/installation/original'
comp='resources.assets'
names=[v+x for v in ('resources.assets','sharedassets1.assets','sharedassets2.assets') for x in ('','.resS')]
def read(p):return json.loads(Path(p).read_bytes())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def record(p,**data):
 w.no_reparse(p)
 with p.open('x',encoding='utf8') as f:
  json.dump(dict(utc=now(),**data),f,indent=1,ensure_ascii=False);f.flush();os.fsync(f.fileno())
def digest(p):
 w.no_reparse(p)
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sig(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def copy(src,dst,h):
 for p in (src,dst):w.no_reparse(p)
 with src.open('rb') as r,dst.open('xb') as f:
  shutil.copyfileobj(r,f,4194304);f.flush();os.fsync(f.fileno())
 assert dst.stat().st_nlink==1 and digest(dst)==h
def saves():
 w.no_reparse(w.SAVE);rows=[]
 for p in sorted(w.SAVE.glob('*.save')):
  w.no_reparse(p);s=p.stat();h=digest(p);z=p.stat()
  assert (s.st_size,s.st_mtime_ns)==(z.st_size,z.st_mtime_ns)
  rows.append((p.name,s.st_size,s.st_mtime_ns,h))
 assert rows
 return dict(count=len(rows),sha256=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest())
def paths(folder):return {n:folder/n for n in names}
live=paths(game);sources=paths(pkg);back=paths(old);back[comp]=root/'artifacts/task069'/'original'/comp
def strings(d):return {n:str(p) for n,p in d.items()}
def hashes(d):return {n:digest(p) if p.exists() else 'MISSING' for n,p in d.items()}
def identity(d):
 assert set(d)==set(names)
 return {n:'MISSING' if h=='MISSING' else 'IDENTICAL_IN_BOTH' if A[n]==T[n]==h else 'ORIGINAL' if h==A[n] else 'CANDIDATE' if h==T[n] else 'UNKNOWN' for n,h in d.items()}
def known(d):
 c=identity(d);require(not set(c.values())&{'UNKNOWN','MISSING'},str(c))
 return 'A' if d==A else 'T' if d==T else 'mixed'
def guard():
 closed();acf=game.parents[2]/'appmanifest_2026000.acf'
 fields=dict(re.findall(r'"(\w+)"\s+"([^"]*)"',acf.read_text(encoding='utf8')))
 assert fields['installdir']==game.parent.name and fields['StateFlags']=='4' and fields['buildid']==fields['TargetBuildID']=='22403730'
 assert fields['UpdateResult']=='0' and fields['BytesToStage']==fields['BytesStaged'] and fields['BytesToDownload']==fields['BytesDownloaded']
 assert not any((acf.parent/'downloading/2026000').glob('*'))
 assert (game.parent/'Our Adventuring Guild.exe').is_file()
 for p in live.values():
  w.no_reparse(p);assert p.resolve(strict=True)==p and p.stat().st_nlink==1
 return dict(gameClosed=True,steamUpdateDetected=False,steam={k:fields[k] for k in ('buildid','StateFlags','UpdateResult','BytesToDownload','BytesDownloaded','BytesToStage','BytesStaged')})
def space():
 d=shutil.disk_usage(game).free;g=shutil.disk_usage(root).free
 assert d>3_000_000_000 and g>4_000_000_000
 return dict(D=d,G=g)
def originals():
 assert all(p.stat().st_nlink==1 for p in back.values())
 h=hashes(back);assert h==A
 return h
def verifyT():
 h=hashes(sources);assert h==T and sig(h)==pin
 return h
pin='1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11'
head='fddfb318183a0ac4dcbad9d7975c30fa378f8c66'
cp=read('reports/checkpoint016/evidence.json')
A={**cp['originalSHA256'],comp:cp['companionSHA256']}
summary=read('reports/task070/summary.json');T=summary['fullPackage']
assert sig(T)==pin==summary['identitySHA256'] and set(A)==set(names)==set(T)
assert A[comp]=='8da30d4d44fb862b659125a345e8b74e6bfb8ade138c71d50d9adc32a3961cd1'
def prepare():
 state=guard();free=space()
 assert not any(game.glob('*.tmp')) and not work.exists() and not rep.exists()
 assert subprocess.check_output(['git','-c','safe.directory=__WORK_VOLUME__/OAG-Workspace','rev-parse','HEAD']).decode().strip()==head
 prev=root/'artifacts/task069'
 m=read(prev/'recovery.json');b=read('reports/task069/stageB.json')['result']
 assert b['status']=='ORIGINAL_A_VERIFIED' and b['installed']==m['original']==A
 assert m['backup']==strings(back) and m['destination']==strings(live) and digest(prev/'recovery.json')==b['manifest']
 assert digest(Path(b['run'])/'readback.json')==b['readback']
 for op in prev.iterdir():
  if op.name.startswith(('deploy-','restore-','safety-')):assert (op/'result.json').is_file()
 assert summary['package']=='artifacts/task070/package'
 for p,h in summary['SHA256'].items():assert digest(root/p)==h,p
 audit=read(pkg.parent/'audit.json');rc=read(pkg.parent/'recovery.json')
 assert audit['candidate']==rc['candidate']==T and rc['companion064toOriginal']==A[comp]
 assert set(audit['actual'])=={'S1:1556','S1:1751','S1:2171'} and not audit['changedBattle']
 actual=hashes(live);assert actual==A
 originals();verifyT();guard()
 work.mkdir();rep.mkdir();(work/'.gitignore').write_text('*\n')
 record(rep/'acceptance.json',humanOffline=True,runtime=False,accepted='070 bald correction, same character without hair',prior='069 conditional on unchanged resources')
 record(rep/'initial.json',installed=actual,classification=identity(actual),free=free,**state)
 record(work/'recovery.json',original=A,originalIdentity=sig(A),backup=strings(back),destination=strings(live),candidate=T,source=strings(sources),identity=pin,head=head,summary070=digest(root/'reports/task070/summary.json'),saves=saves(),originalIndependent=True,priorManifest=b['manifest'])
 print('verified',sig(A),pin)
if __name__=='__main__':
 assert sys.argv[1]=='prepare'
 prepare()
