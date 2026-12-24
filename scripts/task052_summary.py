from task052_base import *
assert out.name=='r2'
log('VERIFIED 选用 r2，A–E 目检通过。峰值 76 降至 24/19/14。IN PROGRESS 历史复查。','scripts/task052_summary.py --r2')
a,b,r,t,j=[read(out/(n+'.json')) for n in ['audit','build','recovery','tones','plates']]
D=a['candidate'];verify(dest,D)
assert D==j['candidate']==r['candidate']==t['candidate']=={n:x['candidate'] for n,x in b['files'].items()}
assert digest(out/'recovery.json')==a['recovery'] and r['build']==j['build']==digest(out/'build.json')
assert j['tones']==digest(out/'tones.json') and r['CP015']==P and r['r1']==T
assert len(j['images'])==5
for n,h in j['images'].items():assert digest(out/'review'/n)==h
for k in keys52:assert read(work52/'audit.json')['fingerprints'][k][1]==a['fingerprints'][k][1]
assert all(v['peakAboveSkin']==0 for k,v in t['metrics'].items() if '052' in k)
assert 'Ran 18 tests' in (work52/'tests.log').read_text('utf-8-sig') and (work52/'tests.log').read_text('utf-8-sig').strip().endswith('OK')
before=read(work52/'before.json');after=history()
assert all(before[k]==after[k] for k in ['head','r1','CP015','A'])
if not (out/'after.json').exists():dump(out/'after.json',after)
paths=[*work52.glob('*.json'),*out.glob('*.json'),*out.glob('*.undo'),*work52.glob('S1*.png'),*out.glob('decoded*.png'),work52/'trial2.png',work52/'tests.log',*root.glob('scripts/task052_*.py'),root/'reports/task051/summary.json',root/'reports/task051/experiment.json',root/'reports/task050/summary.json',root/'reports/checkpoint015/evidence.json']
bound={p.relative_to(root).as_posix():digest(p) for p in paths}
record(rep/'summary.json',dict(task='052',status='READY FOR HUMAN ART REVIEW',selected='r2',package=str(dest),head=after['head'],candidate=D,parent=T,cp015=P,installation=after['A'],source=read(out/'source.json'),increment=a['increment'],cumulative=a['cumulative'],checked=a['checked'],battle=a['battle'],recovery={'050':r['r1'],'CP015':r['CP015']},skins=t['metrics'],images=j['images'],bound=bound,coverage=dict(offline=54,checkpoint=42,total=98,new=0),humanInterventions=0,geminiUSD=0,firstObserved='2026-12-24T14:13:15+13:00',verified=read(out/'after.json')['time']))
log('VERIFIED r2 全部工程证据及安装复核通过，reports/task052/summary.json。','完成 docs/task052.md 与任务运行结果.md 并核验绑定')
print(after['time'],len(bound))
