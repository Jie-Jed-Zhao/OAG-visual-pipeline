from task064_base import *
P=review
q=src('061_review');exec(q[q.index('def page('):q.index('def binary(')].replace('061    /','064    /'))
params=dict(shift=5.5,compress=.24,axis=254.5,rise=[108,170],hold=[170,244],fall=[244,320],thinFall=[235,266])
def deform(im,mode):
 def sample(x,y):
  u=(x-210)/2;v=(y-110)/2
  def gate(t):
   t=min(1,max(0,t));return t*t*(3-2*t)
  g=gate((v-108)/62)*gate((320-v)/76)*gate((u-236)/5)
  dx=params['shift']*g if mode in 'BD' else 0
  thin=gate((u-236)/15)+(1-gate((u-236)/15))*gate((v-186)/27)
  w=1-params['compress']*g*thin*gate((266-v)/31) if mode in 'CD' else 1
  return 210+2*(254.5+(u+dx-254.5)/w),y
 mesh=[]
 for y in range(320,752,4):
  for x in range(672,820,4):
   mesh.append(((x,y,x+4,y+4),sum((sample(i,j) for i,j in [(x,y),(x,y+4),(x+4,y+4),(x+4,y)]),())))
 warped=im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
 res=im.copy();r=(676,326,820,750);res.paste(warped.crop(r),r)
 return res
@lru_cache(4)
def trial(j):
 return {} if j=='A' else {hair[s]:Image.open(exp64/(j+s+'.png')).convert('RGBA') for s in 'FHS'}
def visual(j,col=white,sk=0,face=7,job='Rogue',frame=box):
 return pic(col=col,sk=sk,job=job,face=face,replace=trial(j)).crop(frame)
def paint64():
 init(pkg);data={}
 for j in 'ABCD':
  if j!='A':
   for s in 'FHS':deform(cached(hair[s]),j).save(exp64/(j+s+'.png'))
  def ch(s):return alpha(trial(j).get(hair[s],cached(hair[s])).crop(box))
  fg=ch('F');glow0=ch('H')
  fgskin=ImageChops.subtract(alpha(cached('S1:2385').crop(box)),fg)
  if j=='A':ref0=fg;origskin=fgskin
  def area0(m):return sum(m.histogram()[128:])
  tracks=[]
  for y in [175,190,215,230,244,260,280,310]:
   xs=[i for i in range(466,572) if fg.getpixel((i,2*y))>=128]
   tracks.append([y,min(xs)/2,max(xs)/2,(min(xs)+max(xs))/4,len(xs)/2])
  im=visual(j);delta=ImageChops.difference(ref0,fg)
  data[j]=dict(tracks=tracks,jawOpen=sum(alpha(im).crop((383,464,495,580)).histogram()[:128]),extraBox=ImageChops.subtract(fgskin,origskin).point(lambda v:255 if v>=128 else 0).getbbox(),extraSkin=area0(ImageChops.subtract(fgskin,origskin)),near=delta.crop((0,0,390,720)).getextrema(),eye=area0(delta.crop((305,358,472,437))),glowOutside=sum(ImageChops.subtract(glow0,ImageChops.lighter(fg,ch('R')).filter(ImageFilter.MaxFilter(5))).histogram()[24:]))
 print([(j,q['extraSkin'],q['eye'],q['tracks'][2]) for j,q in data.items()])
 put(logdir/'hair.json',dict(parent=F,parameters=params,checks=data,outputs=hashes(exp64.glob('*.png'))))
 labels=['A   063 原样','B   内移','C   减薄','D   内移＋减薄']
 page('01','FH36   /   位置与厚度','A 为生产父包，B–D 仅实验。固定 F07、盗贼装备和取景。',[(s0,visual(j,col)) for col in (brown,white,dark) for j,s0 in zip('ABCD',labels)],4,280)
 fr=(108,78,1098,1068)
 page('02','姿态观察   /   同一身体','去发仅作诊断。A 为 063，B–D 为实验。每排保持相同的脸、姿势与装备。',sum([[('去发',pic(col=col,hide=hidden()).crop(fr))]+[(s0,visual(j,col,frame=fr)) for j,s0 in zip('ABCD',labels)]+[('FH13 对照',pic('FH13',col).crop(fr))] for col in (white,brown)],[]),6,219)
 page('03','脸侧与辫根   /   A 父包，B–D 实验','上排 F02 银发深肤，中排 F09 深发浅肤，下排 F07 冷白局部。',[(s0,visual(j,col,sk,f).crop(r)) for col,sk,f,r in [(silver,1,2,(0,0,720,720)),(dark,0,9,(0,0,720,720)),(white,0,7,(292,166,684,558))] for j,s0 in zip('ABCD',labels)],4,288)
if __name__=='__main__':
 paint64()
 mark('FH36 A-D experiments',[logdir/'hair.json',*exp64.glob('*.png'),*review.glob('0[1-3].png')],'review.py')
