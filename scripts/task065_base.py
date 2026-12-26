import task064_base as p64
from task064_base import *
old=p64.work;pkg=p64.target;work=root/'artifacts/task065';logdir=root/'reports/task065';target=work/'package';review=work/'review'
s64=read(p64.logdir/'summary.json');F=s64['fullPackage']
nums=[5,6,10,11,12,13,14]
def mb(i):return f'MB{i:02d}'
cov=read('reports/task047/coverage.json')['inventory']
def item(i):return cov['MB'+str(i)]
def load6(folder):
 assert (folder/'resources.assets').is_file()
 init(folder);files['R']=UnityPy.load((folder/'resources.assets').read_bytes()).file
 cached.cache_clear();textures.clear()
def protect():
 g=p64.protect();assert len(F)==6
 verify(pkg,F);verify(root,s64['SHA256'])
 assert set(read(p64.logdir/'coverage.json')['remainingBeard'])=={'MB'+str(i) for i in nums}
 return dict(**g,parent064=F)
def mark(stage,paths,next0,issues='offline; package and acceptance pending'):
 done=[mb(i) for i in nums if all((work/idfile(k)).exists() for k in item(i)['static']+item(i)['battle'])]
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=F,stage=stage,files=hashes(paths),art=done,pending=[mb(i) for i in nums if mb(i) not in done],next=next0,issues=issues)),file=f)
if __name__=='__main__':
 g=protect()
 if 'start' in sys.argv:
  for p in (work,logdir,review):p.mkdir()
  (work/'.gitignore').write_text('*\n')
  put(logdir/'before.json',g);mark('parent verified '+str(nums),[logdir/'before.json'],'base.py inspect')
 else:
  assert g==read(logdir/'before.json')
  for l in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['files'])
 print('verified',shutil.disk_usage(root).free)
 if 'inspect' in sys.argv:
  load6(pkg);print(rows[ref('B',5)],parts('M',23,7,5),dynamic('B',5))
  print([k for k in ('still','roles','draw','style','static','scan','grid','palette','weapons','mask') if k in globals()])
  for i in nums:
   for k in item(i)['static']+item(i)['battle']:
    g=geo(k);print(k,o(k).read().m_Name,g['size'],g['bbox'],g['texture'],g['rect'])
