from task048_base import *
load(parent);verify(parent,P)
package=out/'package'
assert not package.exists()
positions={};targets={};design={}
for n,ks in mapping.items():
 y=8
 for k in ks:
  path=study/'paint'/idfile(k);design[k]=digest(path)
  img=Image.open(path).convert('RGBA')
  assert get(k)[0].size==img.size
  if n[1]=='F':
   positions[k]=(8,y);box=img.getbbox();y+=box[3]-box[1]+15
  else:
   if n=='MB08':img.paste((0,0,0,0),(510,417,579,445))
   if '--r2' in sys.argv:
    # Track the cheek at the top, blend into the existing lower contact.
    oldwing=get(k)[0]
    for y in range(414 if n=='MB07' else 445,465):
     dx=round((9 if n=='MB07' else 10)+(6 if n=='MB07' else 4)*max(0,(y-448)/17))
     img.paste(oldwing.crop((518+dx,y,581+dx,y+1)),(518,y))
    img.putalpha(ImageChops.multiply(alpha(img),mask(k)))
    img.save(out/idfile(k))
   targets[k]=img
 assert y<512
keys=list(positions);slots=list(positions.values())
dump(out/'allow.json',dict(revision=out.name,wing={k:digest(out/idfile(k)) for k in targets if (out/idfile(k)).exists()},parent=P,mapping=mapping,design=design,faces=keys,beard=list(targets),MB08clear=[510,417,579,445]))
def safe(im):return alpha(im)
q=src('026')
q=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
q=q.replace("for a in ('R','S2'):","for a in ('S2',):").replace('min(t.m_MipCount,3)','min(t.m_MipCount,5)')
q=q.replace('  desired.paste',"""  zone=Image.new('L',im.size);zone.paste(255,(504,1024-540,581,1024-413))
  mask=ImageChops.multiply(mask,zone)
  desired.paste""")
q=q.replace('  data=etcpak',"""  assert not ImageChops.multiply(allow,guard.point(lambda v:255 if v else 0).resize(blocks,Image.Resampling.BOX)).getbbox()
  data=etcpak""")
exec(q)
assert list(groups)==[('S2',101)]
report=dict(files={},slots={},atlas={},stats=stats,targets=sorted(allowed),allow=digest(out/'allow.json'))
blob=bytearray(streams['S2'].read_bytes());patches=[]
encode('S2',101,groups['S2',101],blob,patches)
assert len({p for p,_,_ in patches})==len(patches)>0
additions={'S2':[(p,new) for p,_,new in patches]}
del blob,patches
targets={k:Image.open(study/'paint'/idfile(k)).convert('RGBA') for k in keys}
oldmasks={k:mask(k) for k in keys}
cp=parent
q=src('032_build')
exec(q[q.index("q=(here/'task029"):q.index('exec(codec)')])
exec(codec.replace('if not other:canvas','assert other==0\n  if not other:canvas'))
for a in ['S1','S2']:build(a)
n=orig['R'].name;shutil.copyfile(parent/n,package/n)
report['files'][n]=dict(before=P[n],candidate=P[n],restored=P[n])
assert {n:r['restored'] for n,r in report['files'].items()}==P
D={n:r['candidate'] for n,r in report['files'].items()}
verify(package,D);dump(out/'build.json',report)
resume('候选 r1 已构建','package/ 五文件见 build.json，S2 元数据 '+D['sharedassets2.assets']+'。七项待独立检查。','运行 .venv/Scripts/python.exe -B scripts/task048_audit.py')
