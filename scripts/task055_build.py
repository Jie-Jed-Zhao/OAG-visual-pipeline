from task055_classify import *
verify(cp,C);switch(cp)
d0=read(out/'classification.json')
assert json.loads(json.dumps(classify()))==d0
log('MH03 原版露头皮，trial 上移10使反光离边。小改为仅前发填色和阴影上移8，反光保持。开始构建。')
package=out/'package'
assert not package.exists() or not list(package.iterdir())
def bind(p,d):
 if p.exists():assert read(p)==json.loads(json.dumps(d))
 else:dump(p,d)
shifts={k:(0,-8) for k in ids('M','H',3)[:2]}
qkeys=set(d0['eligible'])
targets={k:None for tag,i,ks in entries() for k in ks[1::3] if k}
positions={}
s=src('047_build')
exec(s[s.index('def art'):s.index('blob=bytearray')].replace('dump(out/', 'bind(out/').replace('coverage.json','map.json').replace("for a in ('S2',):","for a in ('S1','S2'):").replace('exec(q)',"""exec(q.replace("if a=='S2':","if a in ('S1','S2'):").replace("if a=='R':assert","if True:assert"))"""))
additions={}
for index in ('S1','S2'):
 blob=bytearray(streams[index].read_bytes());patches=[]
 for (a,tid),ks in groups.items():
  if a==index:encode(a,tid,ks,blob,patches)
 assert len(set(p for p,_,_ in patches))==len(patches)
 additions[index]=[(p,new) for p,_,new in patches]
 del blob,patches
report['classification']=digest(out/'classification.json')
s=src('047_build')
exec(s[s.index('targets={k:art'):].replace("if a==\"S2\":shift_mesh","if a==\"S1\":shift_mesh").replace('exec(s[s.index(\'def shift_mesh\'):s.index(\'keys=list(positions)\')])',"""exec(s[s.index('def shift_mesh'):s.index('keys=list(positions)')].replace("S2:","S1:"))"""))
log('首包已生成 build.json，下一步独立 audit。')

