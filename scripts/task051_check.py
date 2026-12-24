from task051_base import *
from task051_study import roi,tip
from task051_design import dxy,pair,shift
before=read(out/'before.json')
after=verifyall()
assert all(before[k]==after[k] for k in ('CP015','r1','A','head'))
def hashes(paths):return {p.relative_to(root).as_posix():digest(p) for p in paths}
def record(path,data):
 if not path.exists():dump(path,data)
 assert read(path)==json.loads(json.dumps(data))
for x in 'ABC':
 assert all(a.tobytes()==b.tobytes() for a,b in zip(shift(pair(x+'0'),*dxy),pair(x+'1')))
matrices={}
for tag,nums,cs in [('core',core,conds),('mix',range(1,15),['A0','B1','C1'])]:
 matrices[tag]={}
 for i in nums:
  n=f'FF{i:02}';folder=out/tag
  entry=read(folder/(n+'.json'));assert entry['conditions']==cs and len(entry['images'])==len(cs)
  a=Image.open(folder/(n+'-A0.png')).convert('RGB')
  for f,h in entry['images'].items():
   assert digest(folder/f)==h
   b=Image.open(folder/f).convert('RGB')
   c=f[-6:-4];assert ImageChops.difference(a,b).getbbox()==(tuple(entry['changes'][c]) if c!='A0' else None)
  matrices[tag][n]=entry
exp=rep/'experiment.json'
record(exp,dict(roi=roi,origin='top left, +x right, +y down',canvas=[1300,1300],anchor='nose tip turn',P0=tip,P1=[638,575],shift=dxy,conditions={c:['P'+c[1],'S'+str('ABC'.index(c[0]))] for c in conds},trials=[[0,0],[-7,-6],[-13,-10],[-19,-14]],head=read(out/'head.json'),tiles=hashes((out/'tiles').glob('*.png')),samples=matrices))
images=hashes((out/'review').glob('*.png'));assert len(images)==5
for p in images:Image.open(p).verify()
if not (out/'after.json').exists():dump(out/'after.json',after)
bound=hashes([exp,*out.glob('*.json'),*out.glob('*.png'),*root.glob('scripts/task051_*.py'),root/'reports/task050/summary.json',root/'reports/checkpoint015/evidence.json'])
record(rep/'summary.json',dict(task='051',status='READY FOR HUMAN DESIGN SELECTION',baseline=before,after=read(out/'after.json'),firstLocalTime='2026-12-24T04:12:58+13:00',images=images,bound=bound,core=36,additional=42,reviewed=['A0','A1','B0','B1','C0','C1'],recommendation='C1',alternative='B1',gemini=dict(usd=0,pending=0,requests=0,budget=1),interventions=0,production=False))
note('VERIFIED 78 组图像及 5 张图版文件，CP015、050 r1、安装 A 均未变，reports/task051/experiment.json、summary.json。','核对文档与推荐方案，完成 docs/task051.md、任务运行结果.md')
print(after['time'])
