from task058_audit import *
assert out==work/'r3'
review=out/'review'
s=src('056_plates')
exec(s[s.index('def plate'):s.index('def crop')].replace('056    /','058    /').replace('原','原'))
names58=[tag+'%02d'%i for tag,i,ks in entries()]
box=(202,145,942,885)
def portrait(n,t='W',f=7,b=0,job='Shield'):
 colors['hair']=tints[t]+(255,)
 im=Image.new('RGBA',(1300,1300))
 for k,z in (seq(n,f,b,job) if n[0]=='M' else parts('F',int(n[2:]),f,0)):
  if k:im.alpha_composite(tint(cached(k),z))
 return im
def refpic(n,t):
 return Image.open(study57/'samples'/f'{n}-{choice[n]}-{t}.png' if n in ns else sample(n+'-C-'+t))
def cut(im):return im.crop(box)
def chunks(v,n):return [v[i:i+n] for i in range(0,len(v),n)]
if __name__=='__main__':
 verify(dest,F);init(pkg)
 controls=[('MH03','W',1,1,'Archer'),('MH04','W',1,1,'Archer'),('MH03','W',13,9),('MH04','W',13,9),('MH03','K',14,8),('MH04','K',14,8),('MH08','G',7,7,'Archer'),('FH05','K',8),('FH08','G',14),('FH03','W',13),('FH04','K',7),('FH29','W',14)]
 old={n:portrait(n) for n in names58}
 ctrl=[portrait(*args) for args in controls]
 init(dest)
 current={n:portrait(n) for n in names58}
 mixed=[portrait(*args) for args in controls]
 for n in names58:assert bool(diff(old[n],current[n]))==(n in choice)
 for args,x,y in zip(controls,ctrl,mixed):assert bool(diff(x,y))==(args[0] in choice)
 stats={}
 for n in choice:
  stats[n]={}
  for t in tints:
   im=portrait(n,t);ref0=refpic(n,t)
   err=ImageChops.difference(flat(im).convert('RGB'),flat(ref0).convert('RGB')).crop(box)
   stats[n][t]=dict(rgbMAE=ImageStat.Stat(err).mean,deltaBox=err.getbbox())
   storepng(out/'frames'/f'{n}-{t}.png',im)
  if n in ns:
   aa=layers(n,'A')
   v,front0,rear0=visible(n,aa)
   scalp=area(ImageChops.subtract(alpha(cached('S1:1796')),front0).crop((523,353,621,392)))
   gl=area(ImageChops.subtract(alpha(aa[2]),ImageChops.lighter(front0,alpha(aa[3]))))
   iris={f:area(ImageChops.multiply(front0,alpha(cached(ids('M','F',f)[2])))) for f in [1,7,13,14]}
   stats[n]['geometry']=dict(area=area(v),rear=area(rear0),front=inspect_shape(front0),back=inspect_shape(alpha(aa[3])),scalp=scalp,glint=gl,iris=iris)
   assert not scalp and not any(iris.values())
 print(stats,flush=True)
 bind(out/'visual.json',dict(candidate=F,metrics=stats,controls=controls,retained=sorted(current.keys()-choice.keys()),frames={p.name:digest(p) for p in (out/'frames').glob('*.png')}))
 plate('01','十一款发型   /   冷白','五款修订，六款保留。所有成品均来自 058 r3 离线回读。',chunks([(n+('    修订' if n in choice else '    保留'),cut(current[n])) for n in names58],4),4,340,340)
 def trio(n):
  return [(n+'   055',cut(old[n])),(n+'   '+('057' if n in ns else '056')+' '+choice[n],cut(refpic(n,'W'))),(n+'   058 r3',cut(current[n]))]
 plate('02','长发结构   /   选稿与成品','左为 055 原包，中间是人工选定的实验图，右为成品回读。',list(map(trio,ns)),3,520,520)
 plate('03','发束材质   /   选稿与成品','左为 055 原包，中间是 056 C，右为 BC3 成品回读。',list(map(trio,list(choice)[2:])),3,410,410)
 plate('04','染色   /   五款修订','冷白、暗紫、浅金。暗发对照深色衣领与肩甲。',[[(n+'   '+label,cut(portrait(n,t))) for label,t in zip(['冷白','暗紫','浅金'],tints)] for n in choice],3,325,325)
 plate('05','发根与侧束   /   成品放大','检查 MH03 顶缝、MH04 耳前细束与右侧外翻长梢。末排为暗发与 MB08。', [[(n+'   '+label,im.crop(bx)) for n,im in zip(ns,pair)] for label,bx,pair in [('发顶与反光',(364,226,792,548),[current[n] for n in ns]),('耳侧与发梢',(375,388,803,710),mixed[:2]),('颈肩与侧须',(386,416,814,738),mixed[2:4]),('暗发与衣领',(386,416,814,738),mixed[4:6])]],2,560,422)
 plate('06','混搭   /   上身立绘','前六格为成对长发。末三格为历史及保留对照。',chunks([(v[0]+'   '+v[0][0]+'F%02d'%v[2]+('   MB%02d'%v[3] if len(v)>3 else ''),im) for v,im in zip(controls,mixed)],4),4,258,258)
 log('六图就绪，下一步目检及 mip 检查。')

