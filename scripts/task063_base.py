import task062_base as prev
from task062_base import *
s62=read(prev.logdir/'summary.json')
old=prev.work;pkg=prev.target;F=s62['candidate']
work=root/'artifacts/task063';logdir=root/'reports/task063';target=work/'package'
mage=work/'mage';review=work/'review'
hair=keys('FH36');costume=rows['S1:44428']['F']
def protect():
 g=prev.protect()
 assert F==read(old/'audit.json')['candidate']==read(prev.logdir/'coverage.json')['candidate']=={n:v['candidate'] for n,v in read(old/'build.json')['files'].items()}
 assert F['sharedassets2.assets.resS']=='5dcad6b5c808bbc3e9970d726c103ade5a6a1de66b1cb17f68609e05958543f9'
 verify(pkg,F)
 return dict(**g,parent062=F)
def mark(stage,paths,next0,issues='offline only; no Mage integration'):
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=F,stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task063_'+next0,issues=issues)),file=f)
def pic(n='FH36',col=white,sk=0,job='Rogue',face=7,replace=None,hide='',only=None):
 render([],col,sk)
 seq=prepfull(n,job,face)
 im=Image.new('RGBA',(1300,1300))
 for k,t in seq:
  if not k or k in hide or (only is not None and k not in only):continue
  tile=(replace or {}).get(k)
  im.alpha_composite(tint(cached(k) if tile is None else tile,t))
 return im
def prepfull(n,job,face):
 seq=parts('F',int(n[2:]),face,0);d=keys(n);seq[0]=(d['R'],'hair');seq[-1]=(d['H'],None)
 if job=='Mage':seq=seq[:1]+[(costume[2],'base'),(costume[3],'shade'),(costume[0],None)]+seq[4:]
 seq.insert(-8,(d['M'],'hair'))
 return seq
def grid(name,tiles,w,cols):
 import task060_study as st
 st.out=work;st.sheet(tiles,w,cols,name,True)
if __name__=='__main__':
 g=protect();verify(root,s62['SHA256'])
 if 'start' in sys.argv:
  for d in [work,logdir,mage,review]:d.mkdir()
  (work/'.gitignore').write_text('*\n')
  put(logdir/'before.json',g)
  mark('verified parent and guards',[logdir/'before.json'],'base.py inspect')
 else:
  assert read(logdir/'before.json')==g
  for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
 if 'inspect' in sys.argv:
  init(pkg)
  print(hair,costume,prepfull('FH36','Mage',7))
  grid('head',[(s,pic(hide=[hair[x] for x in s]).crop(box)) for s in ['','R','FSH','RH']],360,2)
  grid('body',[(str(s),pic(job='Mage',only=s).crop((150,390,950,1190))) for s in [None,[costume[0]],costume[2:],costume]],400,2)
  info={k:geo(k) for k in [*hair.values(),*costume] if k}
  put(logdir/'layers.json',dict(resources=info,order=prepfull('FH36','Mage',7)))
  print([(k,g['bbox'],g['size'],g['rect']) for k,g in info.items()])
  mark('isolated',[work/'head.png',work/'body.png',logdir/'layers.json'],'art.py')
