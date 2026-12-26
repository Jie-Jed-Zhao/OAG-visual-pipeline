from task071_base import *
import ctypes as ct,itertools
def exclusive(p):
 k=ct.WinDLL('kernel32',use_last_error=True)
 fn=k.CreateFileW;fn.restype=ct.c_void_p
 h=fn(str(p),0xc0010000,0,None,3,0,None) # existing only, read/write/delete access, zero sharing
 if h==ct.c_void_p(-1).value:raise ct.WinError(ct.get_last_error())
 assert k.CloseHandle(ct.c_void_p(h))
def token(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]
def tokens(folder):return {n:token(folder/n) for n in names}
def batch(label):
 run=work/(label+'-'+uuid.uuid4().hex);run.mkdir();return run
def checkManifest():
 m=read(work/'recovery.json')
 assert m['original']==A and m['backup']==strings(back) and m['destination']==strings(live)
 assert m['identity']==pin and m['candidate']==T and m['source']==strings(sources)
 assert m['summary070']==digest(root/'reports/task070/summary.json')
def transition(folder,run,start,dest,check,interrupt=False):
 assert folder in (game,work/'trial') and run.parent==work
 assert known(start)=='A' if dest==T else dest==A and known(start) in ('mixed','T')
 expected=start.copy();ids=tokens(folder)
 order=[n for n in (names if dest==T else names[::-1]) if start[n]!=dest[n]]
 src=sources if dest==T else back
 check();assert hashes(paths(folder))==start
 record(run/'operation.json',operation=run.name,folder=str(folder),before=start,goal=dest,sequence=order,initialTokens=ids,manifest=digest(work/'recovery.json'))
 temps={}
 for n in order:
  check();tmp=folder/(n+'.task071-'+run.name+'.tmp')
  record(run/(n+'.stage.json'),temporary=str(tmp),source=str(src[n]),expected=dest[n])
  copy(src[n],tmp,dest[n]);temps[n]=tmp
 assert hashes(paths(folder))==start and tokens(folder)==ids
 for i,n in enumerate(order):
  p=folder/n;tmp=temps[n]
  assert digest(tmp)==dest[n] and digest(p)==start[n]
  check();assert tokens(folder)==ids
  exclusive(p)
  record(run/f'{i}-intent.json',name=n,old=start[n],new=dest[n],stagedToken=token(tmp),destination=str(p))
  check();assert tokens(folder)==ids
  os.replace(tmp,p)
  if interrupt and i==0:
   assert folder==work/'trial'
   raise InterruptedError('isolated companion without done')
  got=digest(p);assert got==dest[n]
  ids[n]=token(p);expected[n]=got
  record(run/f'{i}-done.json',name=n,sha256=got,token=ids[n],state=expected.copy())
  print(run.name,n,got,flush=True)
 assert hashes(paths(folder))==dest
 record(run/'complete.json',installed=dest,identity=sig(dest))
def rehearsal():
 checkManifest();originals();verifyT()
 cases=[]
 for bits in itertools.product([0,1],repeat=6):
  d={n:(A,T)[v][n] for n,v in zip(names,bits)}
  assert list(identity(d).values())==[['ORIGINAL','CANDIDATE'][v] for v in bits]
  assert known(d)==('A' if not any(bits) else 'T' if all(bits) else 'mixed')
  cases.append(dict(bits=bits,state=known(d)))
 for n in names:
  for bad in ['MISSING','0'*64]:
   try:known({**A,n:bad})
   except RuntimeError:continue
   raise RuntimeError('bad state accepted')
 folder=work/'trial';folder.mkdir()
 for n in names:copy(back[n],folder/n,A[n])
 runs=[]
 def test(start,dest,cut=False):
  run=batch('trial');runs.append(run.name)
  transition(folder,run,start,dest,lambda:None,cut)
 try:test(A,T,True)
 except InterruptedError:pass
 mix=hashes(paths(folder));assert mix=={**A,comp:T[comp]} and known(mix)=='mixed' and not (work/runs[0]/'0-done.json').exists()
 test(mix,A);test(A,T);test(T,A)
 final=hashes(paths(folder));assert final==A
 record(rep/'rehearsal.json',original=final,candidate=T,interrupted=mix,missingDone=True,simulated=cases,refused=12,runs=runs,engine=digest(Path(__file__)),manifest=digest(work/'recovery.json'))
if __name__=='__main__':rehearsal()
