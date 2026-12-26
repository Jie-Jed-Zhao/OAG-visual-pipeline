import task065_base as p65
from task065_base import *
from task066_review import layers,by,case,check66,sha66,source,clean,slots,identity,summary
import math,re
old=p65.work;pkg=source;F=summary['fullPackage']
work=root/'artifacts/task067';target=work/'package';review=work/'review';logdir=root/'reports/task067'
names='MH01 MH05 MH06 MH08 MH14 MH38 FH05 FH06 FH07'.split()
study=work;reports=logdir
work=study/'r3';logdir=reports/'r3';target=work/'package';review=work/'review'
def protect():
 g=p65.protect();assert check66()['fullPackage']==F
 return dict(**g,parent065=F)
def mark(stage,paths,nxt,issues='offline validation pending'):
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=identity,stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task067_'+nxt,issues=issues)),file=f)
def pic67(n,col='W',sk=1,job=None,tiles={},f=7):
 rec=layers(case(n[0],int(n[2:]),f,0,col,sk,job));im=Image.new('RGBA',(1300,1300))
 for k,t in rec['layers']:
  tile=tiles[k].resize(im.size,Image.Resampling.LANCZOS) if k in tiles else cached(k)
  im.alpha_composite(tint(tile,t))
 return im
def rect0(g):
 x,y,u,v=g['rect'];i,j=g['translation'];h=g['size'][1]
 return (x-i,h-v+j,u-i,h-y+j)
if __name__=='__main__':
 g=protect()
 if 'start' in sys.argv:
  for d in (study,reports,work,review,logdir):d.mkdir(exist_ok=True)
  (work/'.gitignore').write_text('*\n');bind(logdir/'before.json',g)
  bind(reports/'before.json',g)
  mark('protected',[logdir/'before.json'],'screen.py')
 else:
  assert read(logdir/'before.json')==g
  for l in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(l)['files'])
  if (reports/'summary.json').exists():
   result=read(reports/'summary.json')
   verify(root,result['SHA256']);verify(target,result['fullPackage'])
 print('verified')
