from task063_base import *
import etcpak,texture2ddecoder,zlib
out=work;package=target
a=read(work/'allow.json');fit=read(logdir/'fit.json')
q=src('029');exec(q[q.index('def sha('):q.index('def build(')])
q=src('058_build');exec(q[q.index('def decode('):q.index("if __name__")])
def art(k):return Image.open(work/idfile(k)).convert('RGBA')
# Local additions must not trigger re-encoding of the entire hairstyle.
originalRegions=regions
def regions(t):
 active,full,g=originalRegions(t)
 active.paste(0,(0,0,*active.size))
 for k in a['groups'][t]:
  v=a['before'][k];x,y=v['translation'];h=v['size'][1]
  mask=ImageChops.difference(get(k)[0],art(k))
  delta=Image.new('L',mask.size)
  for c in mask.split():delta=ImageChops.lighter(delta,c)
  delta=delta.point(lambda v:255 if v else 0)
  l,b,r,u=v['rect']
  active.paste(ImageOps.flip(delta).crop((l-x,b-y,r-x,u-y)),(l,b))
 return active,full,g
if __name__=='__main__':
 assert not package.exists() and protect()==read(logdir/'before.json')
 assert a['parent']==F and all(digest(work/idfile(k))==h for k,h in a['design'].items())
 init(pkg);assert scan(a['groups'])==a['entries']
 report=dict(files={},textures={},allow=digest(work/'allow.json'))
 assert not a['meta'];patches63=[]
 for t in a['groups']:
  report['textures'][t]=encode(t,patches63)
 print('encoded',len(patches63),flush=True)
 package.mkdir()
 commit_copy(pkg/'sharedassets2.assets.resS',patches63)
 for n in F.keys()-report['files'].keys():
  shutil.copyfile(pkg/n,package/n);report['files'][n]=dict(before=F[n],candidate=F[n],restored=F[n])
 assert {n:r['restored'] for n,r in report['files'].items()}==F
 verify(package,{n:r['candidate'] for n,r in report['files'].items()})
 put(work/'build.json',report)
 mark('built, validation pending',[work/'build.json',*work.glob('*.undo'),*package.iterdir()],'audit.py')


