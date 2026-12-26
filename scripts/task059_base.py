from task058_plan import *
from task055_art import small
parent=root/'artifacts/task058/r3'
P=read('reports/task058/summary.json')['candidate']
out=root/'artifacts/task059';rep=root/'reports/task059';dest=out/'package'
todo=read('reports/task058/coverage.json')['剩余发型']
names=sum(todo.values(),[])
assert names==['MH%02d'%i for i in (10,14,18,19,20,28,31,33,37,38,39,45,46,47)]+['FH%02d'%i for i in (11,13,16,17,22,25,27,30,36,41,42,43)]
def guard():
 head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
 assert head=='fddfb318183a0ac4dcbad9d7975c30fa378f8c66'
 assert read('reports/task058/acceptance.json')['SHA256']==dict(CP016=C,candidate=P)
 assert len(C)==len(P)==5 and set(C)==set(P)==set(proof['originalSHA256'])
 for path,h in [(cp,C),(parent/'package',P),(game,proof['originalSHA256']),(root/'artifacts/task029/installation/original',proof['originalSHA256'])]:verify(path,h)
 assert digest(game/'resources.assets')==proof['companionSHA256']
 return dict(head=head,parent=P,CP016=C,A=proof['originalSHA256'],backup=proof['originalSHA256'],companion=proof['companionSHA256'])
def stage(label,done,cmd,paths=(),issues='MH04 mip5+ pending game'):
 d=dict(time=now(),parent=P,stage=label,completed=done,pending=[k for k in names if k not in done],validation=label,issues=issues,outputs={str(p.relative_to(root)):digest(p) for p in paths},resume='Verify before.json via scripts/task059_base.py and output hashes first. Then .venv/Scripts/python.exe -B scripts/task059_'+cmd)
 with (rep/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(d),file=f)
if __name__=='__main__':
 start=now();data=guard()
 for p in (out,rep):p.mkdir(exist_ok=True)
 if not (out/'.gitignore').exists():(out/'.gitignore').write_text('*\n')
 bind(rep/'before.json',data)
 if not (rep/'resume.jsonl').exists():stage('protected '+start,[],'map.py',[rep/'before.json'])
 else:
  for l in (rep/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['outputs'])
 if (rep/'summary.json').exists():
  verify(root,read(rep/'summary.json')['SHA256'])
  print('verified');sys.exit(0)
 init(parent/'package')
 print(rows[ref('H',10)],colors)
 print(o(ref('H',10)).get_raw_data().hex())
 for n in names:
  i=int(n[2:]);raw=o(rootid('H',i)).read().m_Component[1].component.deref().get_raw_data()
  refs=[f'S2:{pid}' for file,pid in struct.iter_unpack('<iq',raw[36:]) if pid]
  print(n,spec(n)[0],[(k,o(u).read().m_SortingOrder,u in refs,roles.get(u)) for u,k in dynamic('H',i).items()])

