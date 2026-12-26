from task056_study import *
from statistics import mean
def analyze(n):
 g=n[0];i=int(n[2:]);seq=parts(g,i,7,0);ks,paths=spec(n)
 data={};area=Image.new('L',(1300,1300));front=area.copy();rear=area.copy()
 for k,z in seq:
  if not k:continue
  a=alpha(cached(k))
  if z=='hair':
   area=ImageChops.lighter(area,a)
   if k==ks[1]:front=a
   else:rear=a
  else:rear=ImageChops.multiply(rear,ImageOps.invert(a))
 rear=ImageChops.multiply(rear,ImageOps.invert(front))
 box=area.getbbox()
 masks={}
 for label,im in [('前',front),('后',rear)]:
  mask0=im.crop(box).point(lambda v:255 if v>=250 else 0).filter(ImageFilter.MinFilter(7))
  if mask0.getbbox():masks[label]=mask0
 controls={}
 for c in 'ABCDE':
  rec=read(out/(n+'-'+c+'.json'))
  for p,h in rec.items():assert digest(out/p)==h
  for t,rgb0 in tints.items():
   key=n+'-'+c+'-'+t;p=sample(key)
   im=Image.open(p);im.load();assert im.size==(1300,1300)
   if c=='A':
    colors.update(hair=rgb0+(255,))
    tmp=Image.new('RGBA',im.size)
    for k,z in seq:
     if k:tmp.alpha_composite(tint(cached(k),z))
    assert im.tobytes()==tmp.tobytes()
    controls[t]=im
   else:
    assert alpha(im).tobytes()==alpha(controls[t]).tobytes()
    delta=ImageChops.difference(im.convert('RGB'),controls[t].convert('RGB'))
    assert delta.getbbox() and not Image.composite(delta,Image.new('RGB',im.size),area.point(lambda v:0 if v else 255)).getbbox()
   lum=im.crop(box).convert('L')
   rng=ImageChops.subtract(lum.filter(ImageFilter.MaxFilter(5)),lum.filter(ImageFilter.MinFilter(5)))
   data[key]=dict(state='VERIFIED',path=p.relative_to(root).as_posix(),sha256=digest(p),局部明度跨度={lab:round(ImageStat.Stat(rng,mask0).mean[0],2) for lab,mask0 in masks.items()})
 return data
def inventory():
 result={}
 for tag,values in read('reports/task055/coverage.json')['剩余发型'].items():
  for n in values:
   ks=ids(*tag,int(n[2:]));a=alpha(cached(ks[1]))
   if ks[-1]:a=ImageChops.lighter(a,alpha(cached(ks[-1])))
   bb=a.getbbox()
   result[n]=dict(底边=bb[3],含后发=bool(ks[-1]),面积估计=round(ImageStat.Stat(a).sum[0]/255))
 return result
if __name__=='__main__':
 switch(pkg);palette();samples={}
 for n in names:
  samples.update(analyze(n))
  log(n+' ABCDE × WKG VERIFIED')
 assert len(samples)==90==len({r['sha256'] for r in samples.values()})
 inv56=inventory()
 bind(rep/'experiment.json',dict(对照=D,设置=read(out/'controls.json'),样本=samples,余量筛查=inv56,图层={p.name:digest(p) for p in (out/'layers').glob('*.png')}))
 print(inv56)
 for n in names:
  print(n,[samples[n+'-'+c+'-W']['局部明度跨度'] for c in 'ABCDE'])
 print('avg',[[round(mean(samples[n+'-'+c+'-'+t]['局部明度跨度']['前'] for n in names),1) for c in 'ABCDE'] for t in tints])
 log('图检完成。下一步复核输入与汇总。')
