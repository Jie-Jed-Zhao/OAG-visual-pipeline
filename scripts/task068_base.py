import task067_base as p67
from task067_base import *
from task067_screen import panel
old=p67.work;pkg=p67.target
summary=read(p67.reports/'summary.json');F=summary['fullPackage']
identity='be7e4f3ef4bac67b8a2b0b6a7384e9bae32273db4843eac39750a7cb76b6cdf9'
work=root/'artifacts/task068';target=work/'package';review=work/'review';reports=logdir=root/'reports/task068'
names='MH18 MH24 FH01 MH07'.split()
def front(n):return keys(n)['F']
def protect():
 assert len(F)==6 and identity==summary['identitySHA256']==sha66(json.dumps(F,sort_keys=True,separators=(',',':')).encode())
 assert pkg==root/'artifacts/task067/r3/package'
 verify(pkg,F);verify(root,summary['SHA256'])
 return dict(**p67.protect(),parent067r3=F,summary067=digest(p67.reports/'summary.json'))
def mark(stage,paths,nxt,issues='offline validation pending'):
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=identity,stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task068_'+nxt,issues=issues)),file=f)

if __name__=='__main__':
 g=protect()
 if 'start' in sys.argv:
  for d in (work,review,reports):d.mkdir()
  (work/'.gitignore').write_text('*\n');bind(logdir/'before.json',g)
  mark('protected',[logdir/'before.json'],'probe.py')
 else:
  assert read(logdir/'before.json')==g
  for l in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['files'])
  if (reports/'summary.json').exists():
   result=read(reports/'summary.json')
   verify(root,result['SHA256']);verify(target,result['fullPackage'])
 print('verified')
