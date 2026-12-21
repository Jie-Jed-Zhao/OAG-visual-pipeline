"""Run paint, build, check, audit, review in separate processes. Reuse unchanged Task035 assets."""
import sys,types
from pathlib import Path
def source(name):return Path('scripts/task035_'+name+'.py').read_text('utf-8-sig')
mod=sys.modules['task035_base']=types.ModuleType('task035_base')
mod.__file__=__file__
exec(source('base').replace('artifacts/task035','artifacts/task036').replace('4:(-20,-21)','4:(-14,-21)'),mod.__dict__)
from task035_fast import *
prior35=out.parent/'task035'
prev=read(prior35/'build.json')
priorhash={n:v['candidate'] for n,v in prev['files'].items()}
action=sys.argv[1]
if action=='paint':
 import task036_face as art
 verify(prior35/'package',priorhash)
 for path in [*prior35.glob('paint-*.png'),prior35/'roles.json',prior35/'dynamic.json']:
  shutil.copyfile(path,out/path.name)
 for tag,i,ks in entries():
  if tag in ('MF','FF') and i!=8:
   for k,im in zip(ks,art.face(tag[0],i)):
    if k:im.save(out/('paint-'+idfile(k)))
  if tag=='FH' and i in (4,32) or tag=='MB' and i==4:
   k=ks[-1];path=out/('paint-'+idfile(k));im=Image.open(path).convert('RGBA')
   (art.curl(im) if tag=='MB' else art.back(im,i)).save(path)
elif action=='build':exec(source('build'))
elif action=='check':exec(source('check'))
elif action=='audit':
 exec(source('audit').split('result[\'reconstructed\'][n]=h')[0]+'result["reconstructed"][n]=h')
 exec(Path('scripts/task036_verify.py').read_text('utf-8-sig'))
elif action=='review':
 exec(source('review').replace('artifacts/task035','artifacts/task036').replace('035','036').split("board(1540,810")[0])
 exec(Path('scripts/task036_review.py').read_text('utf-8-sig'))
else:raise ValueError(action)
