from task059_plan import *
a=read(out/'allow.json')
pkg=parent/'package'
q=src('029')
exec(q[q.index('def sha('):q.index('def build(')])
# Use only the RGB branch of the reviewed codec. No historical entry points.
q=src('058_build')
exec(q[q.index('def decode('):q.index("if __name__")])
def art(k):return Image.open(out/idfile(k)).convert('RGBA')
if __name__=='__main__':
 assert a['parent']==P and read(rep/'before.json')==guard()
 assert a['map']==digest(rep/'map.json') and a['guides']==digest(here/'task059_flow.py')
 assert all(digest(out/idfile(k))==h for k,h in a['design'].items())
 assert not dest.exists()
 init(pkg);assert scan(a['groups'])==a['entries']
 report=dict(files={},allow=digest(out/'allow.json'),textures={})
 patches=[]
 for t in a['groups']:
  assert t.startswith('S2:')
  report['textures'][t]=encode(t,patches)
  assert all(s['bc3']==0 for s in report['textures'][t])
  print(t,len(patches),flush=True)
 package=dest;dest.mkdir()
 commit_copy(pkg/orig['S2'].name,patches)
 for n in sorted(P.keys()-report['files'].keys()):
  shutil.copyfile(pkg/n,dest/n);report['files'][n]=dict(before=P[n],candidate=P[n],restored=P[n])
 assert {n:v['restored'] for n,v in report['files'].items()}==P
 verify(dest,{n:v['candidate'] for n,v in report['files'].items()})
 dump(out/'build.json',report)
 stage('built; audit pending',names,'audit.py',[out/'build.json',out/(orig['S2'].name+'.undo'),*dest.iterdir()])
