from task059_base import *
m=read(rep/'map.json');inventory=m['inventory']
def selected(n):
 d=inventory[n]
 return {k:j for j,k in enumerate(d['static']) if k and j in (1,3,4)}|{v['sprite']:'Q' for v in d['battle'].values() if v['tint']=='hair'}
def order(keys):return sorted(keys,key=lambda k:(inv['sprites'].get(k,[0,0,k])[2],k))
if __name__=='__main__':
 init(parent/'package');target={};groups=collections.defaultdict(list)
 for n in names:
  d0=inventory[n];assert d0['consumers']==[d0['row']]
  assert set(d0['tintRefs'][:d0['count']])=={u for u,v in d0['battle'].items() if v['tint']=='hair'}
  assert all(v['uses']==[d0['root']] for v in d0['battle'].values())
  for k,j in selected(n).items():
   assert k not in target
   target[k]=[n,j];groups[inv['sprites'][k][2]].append(k)
 entries0=scan(groups)
 before={};readFP=read(parent/'audit.json')['fingerprints'];controls=set(readFP)
 for t,items in entries0.items():
  tex=o(t).read()
  for k in groups[t]:assert sum(e['users']==[k] for e in items)==1
  print(t,tex.m_Width,tex.m_MipCount,len(items),sum(any(overlap(e['rect'],f['rect']) for f in items if e!=f) for e in items),[u for e in items for u in e['users'] if u not in controls],flush=True)
 for k in order(target):
  if len(textures)>3:textures.clear()
  before[k]=geo(k)
  assert pixels[k]==readFP[k][0]
  if target[k][1]!='Q':assert 'Base' in before[k]['name'],(k,before[k]['name'])
 bind(rep/'plan.json',dict(parent=P,mapping=target,groups=groups,before=before,entries=entries0,slots={},rgb=list(target),levels=list(range(5)),map=digest(rep/'map.json')))
 stage('graph and atlas checked',[],'art.py first',[rep/'map.json',rep/'plan.json'])


