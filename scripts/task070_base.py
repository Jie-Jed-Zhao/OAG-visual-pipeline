import task068_base as p68
from task068_base import *
import task069_base as host
work=root/'artifacts/task070';target=work/'package';review=work/'review';logdir=reports=root/'reports/task070'
old=p68.work;pkg=p68.target;F=host.T;identity=host.pin
bald=['S1:1556','S1:1751','S1:2171'];normal=['S1:2423','S1:1796','S1:1862']
def protect():
 assert host.hashes(host.live)==host.originals()==host.A and host.verifyT()==F
 assert read('reports/task069/stageB.json')['result']['installed']==host.A
 verify(root,host.summary['SHA256'])
 return dict(A=host.A,parent=F,identity=identity,backup=host.A)
def mark(stage,paths,nxt,issues='offline checks pending'):
 with (reports/'resume.jsonl').open('a') as f:print(json.dumps(dict(stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task070_'+nxt,time=now(),parent=identity,issues=issues)),file=f)
if __name__=='__main__':
 g=protect()
 if 'start' in sys.argv:
  for p in (work,review,reports):p.mkdir()
  (work/'.gitignore').write_text('*\n');put(reports/'before.json',g);mark('verified',[reports/'before.json'],'probe.py')
 else:
  assert g==read(reports/'before.json')
  for l in (reports/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['files'])
 print('ok')
