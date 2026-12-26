from task067_art import *
def consumers(mapping):
 hits=collections.defaultdict(list);expected=mapping
 q=src('059_consumers')
 exec(q[q.index('for index,f'):q.index('extra=')].replace('k in keys','k in expected'),dict(globals(),hits=hits,expected=expected))
 return hits
if __name__=='__main__':
 load6(pkg);mapping={front(n):n for n in names};assert len(mapping)==9
 mapping.update({keys(n)['S']:n for n in ('MH05','FH05','MH14')})
 before={k:geo(k) for k in mapping};groups=collections.defaultdict(list)
 hits=consumers(mapping);fit=read(logdir/'fit.json')
 for k,n in mapping.items():
  assert [r[0] for r in hits[k]]==[inventory[n]['row']],(n,hits[k])
  assert [j for j in inventory if k in inventory[j]['static']]==[n]
  assert Image.open(work/idfile(k)).tobytes()==design(n,k).tobytes()
  groups['S2:'+str(before[k]['texture'])].append(k)
 entries=scan(groups);extras={};fp=read(old/'audit.json')['fingerprints']
 for t,ls in groups.items():
  for k in ls:
   assert sum(e['users']==[k] for e in entries[t])==1
   assert all(not overlap(before[k]['rect'],e['rect']) for e in entries[t] if k not in e['users'])
  for e in entries[t]:
   for u in e['users']:
    if u not in fp:
     im=get(u)[0];extras[u]=[pixels[u],sha66(alpha(im).tobytes())]
 meta=[k for k,v in fit.items() if v['outside']]
 print(hits,meta,len(extras))
 put(work/'allow.json',dict(parent=F,mapping=mapping,groups=groups,before=before,entries=entries,extra=extras,consumers=hits,meta=meta,slots={},rgb=[],levels=list(range(5)),design={k:digest(work/idfile(k)) for k in mapping},fit=digest(logdir/'fit.json'),colorCorrection=digest(here/'task058_color.py')))
 mark('nine corrected, retained none, preflight passed',[work/'allow.json',logdir/'fit.json'],'build.py')
