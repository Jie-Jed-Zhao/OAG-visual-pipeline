from task065_base import *
from functools import lru_cache
import math
source=target;dest=root/'artifacts/task066';report=root/'reports/task066';clean=dest/'clean';diag=dest/'diagnostics'
summary=read('reports/task065/summary.json');slots=read('reports/task065/coverage.json')['inventory']
identity='93b58d3c95cd5f34687f70aa2f564dabe829504761be392974249df972146651'
def sha66(x):return hashlib.sha256(x).hexdigest()
def check66():
 actual={p.name:digest(p) for p in source.iterdir()}
 assert len(actual)==6 and actual==summary['fullPackage']
 assert sha66(json.dumps(actual,sort_keys=True,separators=(',',':')).encode())==identity==summary['identitySHA256']
 verify(root,summary['SHA256'])
 return dict(identity=identity,fullPackage=actual,inventory=slots)
def load():
 g=check66()
 for p in (dest,report,clean,diag):p.mkdir(exist_ok=True)
 if not (dest/'.gitignore').exists():(dest/'.gitignore').write_text('*\n')
 bind(report/'before.json',g)
 load6(source)
 assert all(p.parent==source for p in streams.values())
 assert set(inventory)==set(slots['MH']+slots['FH'])
 print('verified',now())
if __name__=='__main__':
 load()
 print(colors,parts('F',3,1),keys('FH03'))
 for n in ['MH23','FH03','FH36','MH39','FH21','MH04','MH19','FH32']:print(n,keys(n),inventory[n]['battle'])
 for r in ['S1:3876','S1:8059',rows['S1:44426']['roots'][0],rows['S1:44428']['roots'][1]]:
  print(r,sorted(set(y for x in trees[r]['paths'].values() for y in x.split('/') if 'Armor_' in y))[:22])
 for i in [1,7,13,14]:
  print(i,ids('M','F',i),ids('F','F',i),[(u,v,roles.get(u)) for u,v in dynamic('F',i).items() if v][:6])
