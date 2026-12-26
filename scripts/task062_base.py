from task061_draw import *
from task059_base import guard
from task059_plan import order
from task059_art import portrait
old=src59.parent;pkg=src59
work=root/'artifacts/task062';logdir=root/'reports/task062';target=work/'package'
sel=dict(FH13='D',FH36='D + jaw clearance',MH19='D',FH30='D',FH32='B')
joins=['MH06','MH39','FH08','FH13','FH41']
def protect():
 g=guard();verify60()
 return dict(**g,parent059=F)
def mark(stage,paths,next0,issues='offline only; pending audit, regression and acceptance'):
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=F,selection=sel,stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task062_'+next0,issues=issues)),file=f)
if __name__=='__main__':
 start=now();check();g=protect()
 verify(root,read('reports/task059/summary.json')['SHA256'])
 if 'start' in sys.argv:
  for p in [work,logdir]:p.mkdir()
  (work/'.gitignore').write_text('*\n')
  bind(logdir/'before.json',g);bind(logdir/'selection.json',dict(start=start,parent=F,choices=sel,attachment=joins,accepted='directions only',references=hashes([rep/'summary.json',R/'summary.json',old/'audit.json'])))
  mark('protected and selected',[logdir/'before.json',logdir/'selection.json'],'plan.py')
 else:
  assert read(logdir/'before.json')==g
  for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
 print('verified',len(read(old/'audit.json')['fingerprints']),shutil.disk_usage(root).free)
