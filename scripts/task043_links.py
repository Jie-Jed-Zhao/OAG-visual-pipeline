"""Read class/requisite pointer evidence, no assembly access."""
import task043_base as a
if __name__=='__main__':
 a.setup('r1')
 from task043_base import *
 q=src('023_inventory')
 ns={}
 exec(q[:q.index('managers={}')],ns)
 C=ns['classes'];O=ns['objs'];ptr=ns['ptr']
 wanted=('CharacterClass','ClassRequirement','ClassBook')
 def refs(k):
  b=O[k].get_raw_data();n=len(O[k].assets_file.externals)
  for p in range(32,len(b)-11,4):
   f,i=struct.unpack_from('<iq',b,p)
   if 0<=f<=n and i>0:
    v=ptr(k,p)
    if v in C and C[v] in wanted:yield (p,v,C[v],O[v].peek_name())
 outdata={}
 for k,t in C.items():
  if t not in wanted and not re.search('Requirement|Class|Database|Promotion',t or ''):continue
  rr=list(refs(k))
  if rr or t in wanted:outdata[k]=[t,O[k].peek_name(),rr]
 dump(out/'links.json',outdata)
 print(collections.Counter(x[0] for x in outdata.values()))
 for k,(t,n,r) in outdata.items():
  if r and (t in wanted or len(r)>2):print(k,t,n,len(r),r[:3])
