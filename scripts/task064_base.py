import task063_base as prev63
from task063_base import *
from task063_mage import alternatives,robe,hidden
old=prev63.work;pkg=prev63.target
s63=read(prev63.logdir/'summary.json');F=s63['candidate']
work=root/'artifacts/task064';logdir=root/'reports/task064';target=work/'package';review=work/'review';exp64=work/'hair'
def protect():
 g=prev63.protect()
 assert F==read(old/'audit.json')['candidate']==read(prev63.logdir/'coverage.json')['candidate']=={n:r['candidate'] for n,r in read(old/'build.json')['files'].items()}
 assert F['sharedassets2.assets.resS']=='10c4a33f133aef3521d96c5e37f74e552dcad598327c69b9bb08cf9adcda17a6'
 verify(pkg,F)
 return dict(**g,parent063=F)
def mark(stage,paths,next0,issues='hair experimental only'):
 with (logdir/'resume.jsonl').open('a',encoding='utf8') as f:print(json.dumps(dict(time=now(),parent=F,stage=stage,files=hashes(paths),next='.venv/Scripts/python.exe -B scripts/task064_'+next0,issues=issues)),file=f)
def meshmask(k):
 im,s,m0=get(k);mask=Image.new('L',im.size)
 vs=[(x*s.m_PixelsToUnits+im.width*s.m_Pivot.x,y*s.m_PixelsToUnits+im.height*s.m_Pivot.y) for x,y,z in m0.m_Vertices]
 for group in m0.get_triangles():
  for tri in group:ImageDraw.Draw(mask).polygon([vs[i] for i in tri],255)
 return ImageOps.flip(mask)
if __name__=='__main__':
 g=protect();verify(root,s63['SHA256'])
 if 'start' in sys.argv:
  for p in [work,logdir,review,exp64]:p.mkdir()
  (work/'.gitignore').write_text('*\n')
  put(logdir/'before.json',g)
  mark('verified 063, Mage B only',[logdir/'before.json'],'plan.py')
  init(pkg)
  im=Image.open(old/'mage/B.png').convert('RGBA')
  assert im.tobytes()==alternatives()['B'].tobytes()
  diff=ImageChops.difference(im,cached(robe))
  outside=ImageChops.subtract(alpha(im),meshmask(robe))
  print('native',im.size,diff.getbbox(alpha_only=False),outside.getbbox(),sum(outside.histogram()[128:]),len(geo(robe)['vertices']))
  im.save(work/idfile(robe))
  mark('B reconstructed, fit pending',[work/idfile(robe)],'plan.py')
 else:
  assert g==read(logdir/'before.json')
  for line in (logdir/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
 print('verified')
