"""Apply five face atlases and two metadata translations directly over Task036."""
from task039_study import *
verify(parentpkg,manifest['candidate'])
verify(van,manifest['original'])
cp=parentpkg
package.mkdir(exist_ok=True)
recipe={'M3':[1,6],'M5':[1,6],'M6':[2,6],'F2':[2,6],'F10':[2,6]}
shifts={beardid(3):(-18,-21),beardid(4):(-2,-3)}
targets={};positions={}
for g,i in faceset:
 new=adjust(g,i,*recipe[g+str(i)],raw=True)
 for k,tile in new.items():
  targets[k]=tile;positions[k]=meta['slots'][k]['slot'][:2]
  tile.save(out/('paint-'+idfile(k)))
for k in shifts:get(k)
keys=list(targets);slots=list(positions.values())
oldmasks={k:mask(k) for k in keys}
assert {records[k]['atlas'] for k in keys}.isdisjoint(records[k]['atlas'] for k in shifts)
report=dict(files={},slots={},atlas={},shifts=shifts,recipe=recipe)
additions={}
s=source('035_build')
exec(s[s.index('def shift_mesh'):s.index('keys=list(positions)')])
q=source('032_build')
exec(q[q.index("q=(here/'task029"):q.index('exec(codec)')])
exec(codec.replace(' for aid,ks in groups.items():',' shift_mesh(put)\n for aid,ks in groups.items():'))
build('S2')
for n,h in manifest['candidate'].items():
 if n not in report['files']:
  shutil.copyfile(cp/n,package/n);assert digest(package/n)==h
  report['files'][n]=dict(before=h,candidate=h,restored=h)
assert {n:r['before'] for n,r in report['files'].items()}==manifest['candidate']
(out/'build.json').write_text(json.dumps(report,indent=2))
print('Task039 -> Task036 roundtrip OK')
