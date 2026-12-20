from task033_design import *
prev=p.parent/'task032'
layers=json.loads((prev/'probe.json').read_text())
for b in [False,True]:
 view=Image.new('RGBA',(1300,1300),'#35465c')
 seq=layers['layers'].copy()
 if b:seq[8:12]=[('S2:'+str(k),c) for k,c in zip([1346,1903,2258,1795,1849],[None,None,'eye',None,None])]
 for k,c in seq:
  name=k.replace(':','_')+'.png'
  f=next(x for x in [p/name,prev/('fit-'+name),prev/name] if x.exists())
  im=Image.open(f)
  if c:im=ImageChops.multiply(im,Image.new('RGBA',im.size,tuple(layers['colors'][c])))
  view.alpha_composite(im.resize(view.size,Image.Resampling.LANCZOS))
 view.crop((360,258,806,721)).save(p/('B.png' if b else 'A.png'))
