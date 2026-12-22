"""Compare native pixels at original resolution. Preserve only digests in this index."""
import task043_base as a
if __name__=='__main__':
 a.setup('r1')
 from task043_base import *
 import gc
 groups=collections.defaultdict(list);skipped={};zero=[];cross={};info={}
 table=read(out/'inventory.json')
 keys={k:(n,g) for n,r in table.items() for g in 'MF' for k in r[g]['slots']+trees[r[g]['root']]['parts']['body'] if k}
 for k in sorted(keys,key=lambda k:inv['sprites'][k][2]):
  if len(textures)>3:textures.clear();gc.collect()
  try:im=get(k)[0]
  except (AssertionError,ValueError,KeyError) as ex:
   skipped[k]=type(ex).__name__;continue
  if not im.getbbox():zero.append(k);continue
  t=im.crop(im.getbbox()).convert('RGBa');h=hashlib.sha256(str(t.size).encode()+t.tobytes()).hexdigest()
  groups[h].append([k,*keys[k]])
  info[k]=[records[k]['texture'],im.size,im.getbbox(),h]
 for n,r in table.items():
  for g in 'MF':
   tree=trees[r[g]['root']]
   for u,k in tree['renderers'].items():
    if k in keys and keys[k]!=(n,g):cross.setdefault(k,[]).append([n,g,u])
 matches=[z for z in groups.values() if len(z)>1]
 dump(out/'reuse.json',dict(nonempty=info,empty=zero,skipped=skipped,cross=cross,matches=matches))
 print(len(keys),len(info),len(zero),len(skipped),len(cross),len(matches),sum(len(x)-1 for x in matches))
 print([v for v in matches if any(k[1]=='Archer' for k in v)][:15])
