from task054_base import *
load(pkg);look()
roi=(645,510,678,544)
def cover(ims):
 a=Image.new('L',(1300,1300))
 for x in ims:a=ImageChops.lighter(a,alpha(x))
 return [sum(min(x,y)>=v for x,y in zip(a.crop(roi).tobytes(),alpha(cached('S1:2423')).crop(roi).tobytes())) for v in (64,128,192)]
controls={}
for i in [11,12,13,14]:
 w,r,f=ids('M','F',i)[1:4]
 a=cover([cached(w),cached(f)])
 raw=cover([Image.open(root/'artifacts/task050/paint'/idfile(k)).resize((1300,1300),Image.Resampling.LANCZOS) for k in (w,f)])
 controls[i]=dict(decoded=a,preBC3=raw)
 if i>=13:
  assert a[1]==read(rep/f'experiment.json')['conditions'][f'{i}-A']['overlap']['128']
  asm=op(f'MF{i}-A')
  for tag in ['stubble','hair','gear']:
   assert not diff(asm.crop(roi),op(f'MF{i}-{tag}').crop(roi))
print(controls)
put(rep/'control.json',controls)
note('control.json 核心鼻梁区在 H05、B01 和 Archer 下不变。A–F 图均已目检。L 触脸缘且女性 alpha 微差，淘汰。下一步汇总。')
