"""CP013 portrait size proxy and measured paired renderer reuse."""
import task043_render as r
from task043_review import page,card
import task043_review as layout
if __name__=='__main__':
 r.init('r1')
 from task043_render import *
 layout.__dict__.update({k:v for k,v in vars(r).items() if not k.startswith('_')})
 dest=out/'v2';pkg=dest/'package';(dest/'review').mkdir(exist_ok=True)
 checked=read(dest/'audit.json');verify(pkg,checked['candidate'])
 im=page('07    UI','立绘显示尺度    存档角色与无须组合','沿用 Task040 近似裁框及 337 × 491 尺寸   /   非实机截图',1067,1094)
 for i,p in enumerate([game,cp,pkg]):
  use(p);setcolors()
  for j,combo in enumerate([(29,2,9),(1,3,0)]):
   t=still(*combo).crop((182,80,1012,1290)).resize((337,491),Image.Resampling.LANCZOS)
   card(im,20+i*345,544*j,337,536,['原版','CP013','Task043'][i]+'   /   '+['H29  F02  B09','H01  F03  B00'][j],t,False,i)
 im.save(dest/'review/07-ui.png')
 use(game)
 def group(suffix):
  return {o(u).read().m_SortingOrder:v for u,v in ab['renderers'].items() if v in ab['parts']['body'] and ab['paths'][u].startswith('WholeBody/Archer_Armor_01_Male'+suffix+'/')}
 one,two=group(''),group('_Casting1')
 assert len(one)==len(two)==18 and one.keys()==two.keys()
 metrics=[]
 for order,k in one.items():
  v=two[order];x=get(k)[0];y=get(v)[0];t=dict(order=order,pair=[k,v],sizes=[x.size,y.size])
  if x.size==y.size and x.getbbox() and y.getbbox():
   d=ImageChops.difference(x.convert('RGBa'),y.convert('RGBa'))
   t['mae']=round(sum(ImageStat.Stat(d).mean)/4,3)
   t['alphaIoU']=round(sum(ImageChops.darker(alpha(x),alpha(y)).tobytes())/sum(ImageChops.lighter(alpha(x),alpha(y)).tobytes()),4)
  metrics.append(t)
 print([(x['order'],x.get('mae'),x.get('alphaIoU')) for x in metrics])
 dump(dest/'sample.json',dict(candidate=checked['candidate'],ui=digest(dest/'review/07-ui.png'),paired=metrics))
