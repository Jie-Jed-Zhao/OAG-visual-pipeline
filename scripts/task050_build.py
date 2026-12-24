from task050_base import *
load(parent);verify(parent,P)
package=out/'package'
package.mkdir(exist_ok=True);assert not list(package.iterdir())
assert read(rep/'mapping.json')['layers']==layers
positions={};targets={};design={}
for n,ks in mapping.items():
 y=8
 for k in ks:
  path=out/'paint'/idfile(k);design[k]=digest(path)
  img=Image.open(path).convert('RGBA')
  assert get(k)[0].size==img.size
  if n=='MB09':targets[k]=img
  elif n[2:] in ['13','14']:
   positions[k]=(2,([127,160,1] if n[2:]=='13' else [136,178,2])[ks.index(k)])
  else:
   positions[k]=(242 if n=='FF12' else 8,y)
   box=img.getbbox();y+=box[3]-box[1]+15
keys=list(positions);slots=list(positions.values())
assert set(keys)|set(targets)==allowed and len(keys)==41
allow=dict(revision='r1',parent=P,mapping=mapping,design=design,faces=keys,beard=list(targets),positions=positions,source=digest(rep/'mapping.json'))
if not (out/'allow.json').exists():dump(out/'allow.json',allow)
assert read(out/'allow.json')==json.loads(json.dumps(allow))
resume('构建中','全部草图通过试装，F13/14 远眼及 MF08/10 鼻线间距调整。allow.json 已冻结。若包不完整保留失败件，换目录再构建。','完成后运行 scripts/task050_audit.py')
s=src('048_build')
exec(s[s.index('def safe'):s.index('exec(codec.replace')].replace('504,1024-540,581,1024-413','516,1024-508,572,1024-418'))
codec=codec.replace('l-=4;t-=4;r+=4;b+=4','pad=2 if other else 4;l-=pad;t-=pad;r+=pad;b+=pad')
exec(codec.replace('abs(n/s.m_PixelsToUnits-13)<.001','n in (1024,1300) and s.m_Rect.width==s.m_Rect.height==n and s.m_PixelsToUnits==100'))
build('S2')
for n,h in P.items():
 if n not in report['files']:
  shutil.copyfile(parent/n,package/n);report['files'][n]=dict(before=h,candidate=h,restored=h)
assert {n:r['restored'] for n,r in report['files'].items()}==P
D={n:r['candidate'] for n,r in report['files'].items()}
verify(package,D);dump(out/'build.json',report)
resume('r1 已构建','package/ 见 build.json，resS '+D['sharedassets2.assets.resS']+'。全部待独立验证。','运行 scripts/task050_audit.py')
