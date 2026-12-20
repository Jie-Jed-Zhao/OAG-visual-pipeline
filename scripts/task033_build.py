"""Task032 -> Task033. Preserve the parent, original role IDs, pivot and canvas."""
from task033_base import *
verify(source,hashes);use(source)
package=out/'package';package.mkdir(exist_ok=True)
positions={k:tuple(v['slot'][:2]) for k,v in read(prev/'build.json')['slots'].items() if k in ('S1:2101','S1:2303','S1:2500','S1:1719','S1:2385')}
for i in [1,6]:
 for k,y in zip(rows[fid(i)]['F'],[420,208,290,10,371]):
  if k:positions[k]=(12,y)
# Allow a 4px gutter on each side of the highlights.
positions['S2:1346']=(12,440)
keys=list(positions);slots=list(positions.values())
targets={k:Image.open(out/idfile(k)).convert('RGBA') for k in keys}
oldmasks={k:mask(k) for k in keys}
assert all(targets[k].size==oldmasks[k].size for k in keys)
report={'files':{},'slots':{},'atlas':{},'parent':'Task032'}
additions={}
q32=(here/'task032_build.py').read_text('utf-8-sig')
exec(q32[q32.index("q=(here/'task029"):q32.index('commit_copy(cp/orig')].replace('path=cp/','path=source/'))
n=orig['R'].name
shutil.copyfile(source/n,package/n)
assert digest(package/n)==hashes[n]
report['files'][n]=dict(before=hashes[n],candidate=hashes[n],restored=hashes[n],ranges=0)
assert {k:v['before'] for k,v in report['files'].items()}==hashes
(out/'build.json').write_text(json.dumps(report,indent=2))
