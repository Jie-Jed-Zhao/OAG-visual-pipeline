from task063_audit import *
from task063_mage import hidden,robe,alternatives
P=review
q=src('061_review');exec(q[q.index('def page('):q.index('def binary(')].replace('061    /','063    /'))
def interleave(left,right):return [item for pair in zip(left,right) for item in pair]
def views():
 colors0=[(white,0,'冷白'),(dark,0,'深发'),(brown,0,'棕色'),(silver,1,'银发')]
 pairs=[];details=[];compat=[];checks={}
 for folder,label in [(pkg,'062'),(target,'063')]:
  init(folder)
  seq=[(label+'    '+name,pic(col=rgb0,sk=skin).crop(box)) for rgb0,skin,name in colors0]
  pairs.append(seq);details.append([(label+'    '+s0[6:],im.crop((375,145,645,415))) for s0,im in seq])
  compat.append([(label+'    '+job+'  F'+str(f),pic(col=rgb0,sk=sk,job=job,face=f).crop((72,75,1112,1115))) for job in ['Rogue','Mage'] for rgb0,sk,f in [(white,0,7),(dark,0,2),(brown,1,9)]])
  front=alpha(cached(hair['F']).crop(box));rear=alpha(cached(hair['R']).crop(box));hl=alpha(cached(hair['H']).crop(box))
  scalp=alpha(cached('S1:2385').crop(box))
  exposed=ImageChops.subtract(scalp,front)
  if label=='062':parentfront=front;exposure=exposed
  jaw=alpha(seq[0][1]).crop((383,464,495,580))
  checks[label]=dict(jawOpen=sum(jaw.histogram()[:128]),extraExposure=sum(ImageChops.subtract(exposed,exposure).histogram()[128:]),glowOutside=sum(ImageChops.subtract(hl,ImageChops.lighter(front,rear).filter(ImageFilter.MaxFilter(5))).histogram()[24:]),delta=ImageChops.difference(front,parentfront).getbbox(),near=sha(front.crop((0,0,388,720)).tobytes()),braids=sha(front.crop((0,534,720,720)).tobytes()),eyes=sha(front.crop((305,358,476,437)).tobytes()))
  for k in [*costume,*hair.values(),*keys('FH32').values()]:
   if k and k not in a['mapping']:
    get(k);assert pixels[k]==read(old/'audit.json')['fingerprints'][k][0]

 print(checks,flush=True)
 put(logdir/'visual.json',dict(candidate=candidate,checks=checks))
 page('01','FH36   /   远侧束发','每组左 062，右 063 回读。观察画面右侧发根、外挑与辫根方向。',interleave(*pairs),4,306)
 page('02','FH36   /   发根与外梢','局部放大，左 062，右 063。刘海、眼睛和远侧辫子的关系见 01 与 03。',interleave(*details),4,281)
 page('03','FH36   /   装备与表情','左 062，右 063。上排盗贼，下排法师。装备均为现有生产版本。',interleave(*compat),6,240)
 mark('hair plates',[review/(n+'.png') for n in ['01','02','03']]+[logdir/'visual.json'],'review.py mage')

def garment():
 framing=(100,150,1050,1100)
 def sample(n='FH36',change=None,face=7,col=brown):
  return pic(n or 'FH36',col,job='Mage',face=face,hide=hidden() if not n else '',replace=change).crop(framing)
 items=[]
 for label,folder in [('A   059',prev.pkg),('B   062',pkg),('C   063',target)]:
  init(folder);items.append((label+'   FH36',sample()))
 items.extend([('D   短发 FH13',sample('FH13')),('E   去发诊断',sample(''))])
 page('04','法师肩线   /   发量控制','固定 F07、棕发、浅肤与法师装备。三代 FH36 只改变头发。最后两列用短发和去发检查遮挡。',items,5,290)
 d=alternatives()
 for j in 'BC':d[j].save(mage/(j+'.png'))
 def row(n):
  return [((n or '去发')+'    '+j,sample(n,{robe:im})) for j,im in d.items()]
 page('05','法师披肩   /   独立实验','A 现有装备，B 微调远肩，C 进一步展开远肩并提起近侧衣褶。B、C 均未入包。',row('')+[(s,im.crop((75,345,755,1025))) for s,im in row('')],3,376)
 page('06','法师披肩   /   跨发型实验','每行 A 现有，B 远侧微调，C 两侧调整。固定肤色、表情和装配。',sum([row(n) for n in ['FH36','FH13','FH17']],[]),3,304)
 page('07','FH36   /   组合预览','左为 063 回读，右为实验披肩 B。下排更换发色、肤色和表情。右列未入包。',[(label,pic(col=rgb0,sk=sk,job='Mage',face=f,replace={robe:d[j]}).crop((0,75,1160,1235))) for rgb0,sk,f in [(white,0,7),(dark,1,2)] for j,label in [('A','063   当前'),('B','063   ＋   披肩 B 试图')]],2,440)
 page('04b','法师资源拆分   /   离线诊断','左为肤色底与阴影，中为 R:3001 主图，右为三层组合。杖、金线、披肩和衣领同属主图。',[(s,pic(job='Mage',only=ks).crop((100,405,950,1255))) for s,ks in [('肤色与阴影',costume[2:]),('服装与杖',[robe]),('组合',costume)]],3,345)
 put(logdir/'mage.json',dict(candidate=candidate,production=False,art=hashes(list(mage.glob('*'))),history=read(mage/'history.json'),changed={j:ImageChops.difference(im,d['A']).getbbox(alpha_only=False) for j,im in d.items()}))
 mark('experimental previews',[logdir/'mage.json',*mage.glob('*'),*review.glob('0[4-7]*.png')],'finish.py')
if __name__=='__main__':
 if 'mage' in sys.argv:garment()
 else:views()

