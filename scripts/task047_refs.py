from task047_plan import *
audit=read(out/'audit.json')
verify(out/'package',audit['candidate']);switch(out/'package')
links={}
for tag,i,ks in entries():
 t=tag[1];r=rootid(t,i);go=o(r).read()
 raw=go.m_Component[1].component.deref().get_raw_data()
 refs=[f'S2:{pid}' for file,pid in struct.iter_unpack('<iq',raw[36:]) if pid]
 renderers=dynamic(t,i)
 tintset={k for k in renderers if roles[k] in ('hair','eye','shade')}
 assert set(refs)&renderers.keys()==tintset
 for u,k in renderers.items():assert o(u).read().m_Sprite.m_PathID==int(k[3:])
 links[tag+str(i)]=dict(root=r,refs=refs,tints={u:roles[u] for u in sorted(tintset)},battle=renderers,portrait=ks)
assert set(audit['actual'])==set(read(out/'allow.json')['design'])|set(shifts)
def ratios():
 result={}
 for tag,i,ks in entries():
  if tag[1]!='F':continue
  im=alpha(get(ks[2])[0]).point(lambda v:255 if v>=128 else 0)
  left,right=[im.crop(box).getbbox() for box in [(420,370,630,565),(630,370,760,565)]]
  result[tag+str(i)]=dict(heights=[left[3]-left[1],right[3]-right[1]],dy=(right[1]+right[3]-left[1]-left[3])/2)
 return result
metrics=ratios();print(metrics)
dump(out/'refs.json',dict(candidate=audit['candidate'],links=links,iris=metrics))
cov=read(rep/'coverage.json')
for tag,v in cov['counts'].items():
 v.update(checkpointIncluded=v['produced'],pending=[tag+str(i) for i in batch[tag]],unprocessedAfter=sorted(set(v['remaining'])-{tag+str(i) for i in batch[tag]}))
cov.update(basis='Numbered rows with nonempty portrait references, including gender-restricted fallback art. Counts are not UI availability. Produced = decoded static difference vs original. Checkpoint inclusion is scoped, not individual field acceptance.',
 exclusions={'H40':rows[ref('H',40)],'B00':'empty','custom':'see other','DragonicFuryFace':'special'},
 body=dict(sharedHead='S2:11439',genderBases=2,accepted=['M','F'],unprocessedSharedBases=0,classRoots=len(inv['managers']),regression=['ShieldBearer M','Rogue F','Archer M','Mage F'],note='Class roots are assembly contexts, not independent shared body designs. No occupation coverage inferred.'),
 limitations=['CP013: MH nose bias, unadapted beard alignment, FH04 heavy rear hair, expression transfer','B03 corrective inclusion outside batch','Task047: H21/35/44 fringe, F07 + beard, B07 jaw','H05 battle shared with unselected fallback FH05'])
for n,v in cov['inventory'].items():
 v['batchChanged']=sorted(set(v['static']+v['battle'])&set(audit['actual']))
 if not v['selected'] and v['batchChanged']:print('shared:',n,v['batchChanged'])
(rep/'coverage.json').write_text(json.dumps(cov,indent=1),encoding='utf8')
