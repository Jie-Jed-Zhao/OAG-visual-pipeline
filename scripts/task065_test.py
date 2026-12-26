from task065_audit import *
if __name__=='__main__':
 res=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_task04*.py','-v'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (logdir/'regression.txt').write_bytes(res.stdout)
 assert res.returncode==0 and b'Ran 18 tests' in res.stdout and res.stdout.strip().endswith(b'OK')
 print('passed')
 g=protect();assert g==read(logdir/'before.json')
 verify(target,candidate)
 put(logdir/'after.json',dict(**g,candidate=candidate))
 mark('regression, protected state passed',[logdir/'after.json',logdir/'regression.txt'],'finish.py','offline only')
