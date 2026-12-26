from task065_plan import *
import etcpak,texture2ddecoder,zlib
out=work;package=target
a=read(work/'allow.json')
q=src('029');exec(q[q.index('def sha('):q.index('def build(')])
q=src('058_build');exec(q[q.index('def metadata('):q.index("if __name__")].replace('S2:7042','S2:7012'))
def edits():
 meta=[]
 def collect(obj):
  ob=obj.object_reader;raw=ob.get_raw_data();obj.save();assert len(ob.data)==len(raw)
  meta.append((ob.byte_start,ob.data))
 metadata(collect)
 return meta
if __name__=='__main__':
 assert not package.exists() and a['parent']==F
 verify(pkg,F);assert all(digest(work/idfile(k))==h for k,h in a['design'].items())
 assert digest(logdir/'map.json')==a['map'] and digest(logdir/'fit.json')==a['fit']
 load6(pkg);assert scan(a['groups'])==a['entries']
 report=dict(files={},textures={},allow=digest(work/'allow.json'))
 patches=[]
 for t in a['groups']:report['textures'][t]=encode(t,patches)
 meta=edits();print('encoded',len(patches),len(meta))
 package.mkdir()
 commit_copy(pkg/'sharedassets2.assets.resS',patches);commit_copy(pkg/'sharedassets2.assets',meta)
 for n in F.keys()-report['files'].keys():
  shutil.copyfile(pkg/n,package/n);report['files'][n]=dict(before=F[n],candidate=F[n],restored=F[n])
 assert {n:r['restored'] for n,r in report['files'].items()}==F
 verify(package,{n:r['candidate'] for n,r in report['files'].items()})
 put(work/'build.json',report)
 mark('built, validation pending',[work/'build.json',*work.glob('*.undo'),*package.iterdir()],'audit.py')
