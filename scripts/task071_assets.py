from task071_base import *
def inspect6(folder):
 # Historical bootstrap expects an original installation. Keep its original pins.
 import task024_save as legacy
 assert legacy.game==game and hashes(paths(work/'trial'))==A
 legacy.game=work/'trial'
 try:
  import task070_plan as x
 finally:legacy.game=game
 x.load6(folder)
 assert all(p.parent==folder for p in x.streams.values())
 groups={n:x.inventory[n]['static'] for n in ('FH32','FH36','MH18','MH24','FH01','MH07')}
 groups['bald']=x.bald;groups['normal']=x.normal
 allow=read(pkg.parent/'allow.json')
 selection=x.selection();assert selection==allow['selection']
 hits=x.consumers();assert hits==allow['consumers']
 for k in x.bald+x.normal:
  assert len(hits[k])==5
  assert x.o(k).read().m_Name=='Portrait_Male_Face_'+['Outline','BaseColor','ShadeColor'][(x.normal+x.bald).index(k)%3]+('Bald' if k in x.bald else '')
  if k in x.bald:assert len(list(x.get(k)[2].get_triangles())[0])==2
 groups['Mage']=[x.robe]
 for i in (11,12):
  for group in ['static','battle']:groups[f'MB{i}-{group}']=x.item(i)[group]
 groups['battle']=[v['sprite'] for v in x.inventory['MH18']['battle'].values()]
 groups={n:list(filter(None,v)) for n,v in groups.items()}
 for file in ('allow.json','audit.json'):
  assert digest(pkg.parent/file)==summary['SHA256']['artifacts/task070/'+file]
 expected=read('artifacts/task070/audit.json')['fingerprints'];found={}
 for k in x.order(set(sum(groups.values(),[]))):
  if len(x.textures)>4:x.textures.clear()
  im=x.get(k)[0];found[k]=[x.pixels[k],hashlib.sha256(x.alpha(im).tobytes()).hexdigest()]
  assert found[k]==expected[k],k
 assert len(x.get(x.robe)[2].m_Vertices)==178
 changes=read('artifacts/task064/allow.json')['patch']
 assert len(changes)==8
 with (folder/comp).open('rb') as f:
  for pos,h in changes:
   f.seek(pos);assert f.read(4).hex()==h
 return dict(selection=selection,consumers=hits,baldNames=allow['mapping'],groups=groups,verified=found,mageVertices=178,meshEdits=8,folder=str(folder))
if __name__=='__main__':print(inspect6(pkg)['groups'])
