from task060_study import *
work60=out/'design';work60.mkdir(exist_ok=True)
def save(n,d):
 for s,v in d.items():v.save(work60/(n+'_'+s+'.png'))
def checkpoint(label,nums,step):
 record(label,[review/(num+'.png') for num in nums],step)
def area0(m):return sum(m.histogram()[128:])
def masks(n,d):
 l=layers(n)
 def chan(s):return alpha(d.get(s,l[s][1]))
 f=chan('F');r=chan('R')
 body=alpha(compose(n,omit='RFSHM'))
 vis=ImageChops.subtract(r,ImageChops.lighter(f,body))
 return dict(front=area0(f),rear=area0(r),rawIntersection=area0(ImageChops.darker(f,r)),visibleRear=area0(vis),visibleTotal=area0(f)+area0(vis))
def combined():
 cells=[];n='FH13';stats={}
 for code,title,st,fix,h in [('A','059','A',0,'A'),('B','只收轮廓','C',0,'A'),('C','只补发根','A',1,'A'),('D','收轮廓＋补缝','C',1,'A'),('E','★ 两项＋高光 E','C',1,'E')]:
  d=variant(n,st,fix,h);save('FH13_combo'+code,d)
  front=alpha(d.get('F',layers(n)['F'][1]))
  roi=(248,260,312,345);skinmask=alpha(layers(n)['S1:2385'][1])
  uncovered=ImageChops.subtract(skinmask,front)
  stats[code]=dict(**masks(n,d),skinInROI=area0(uncovered.crop(roi)),skinROI=roi)
  if code=='A':baseline=uncovered
  m0=ImageChops.subtract(uncovered,baseline)
  stats[code]['newSkin']=area0(m0)
  col=[]
  for rgb0,skin,region in [(dark,0,box0),(silver,1,(182,195,426,439)),(brown,0,box0),(white,0,box0)]:
   col.append((code+'   '+title,compose(n,rgb0,skin,d).crop(region)))
  cells.append(col)
 plate('07','FH13   /   三项组合','从左到右分离变量。第二行放大左侧发根。结构采用 02 的 C，末列叠加 05 的 E。',sum([list(t) for t in zip(*cells)],[]),5,304,304)
 put(rep/'integrated.json',stats);print(stats,flush=True)
 checkpoint('FH13 A-E',['07'],'task060_plates.py structure attach glow')
box0=(0,0,720,720)
def structure():
 rows1=[];rows2=[];stats={}
 for n in A:
  seq=layers(n);d0=compose(n,white)
  fx=Image.new('RGBA',(720,720))
  for s,color in [('S',(255,167,86)),('H',(235,250,255))]:
   lay=Image.new('RGBA',fx.size,color);lay.putalpha(alpha(seq[s][1]));fx.alpha_composite(lay)
  rows1.extend([(n+'   059',d0),('前层＋头部',compose(n,white,omit='RHS')),('后层＋头部',compose(n,white,omit='FSH')),('投影橙色   /   反光白色',fx)])
  stats[n]={}
  for j in 'ABC':
   d=shape(n,j);stats[n][j]=masks(n,d)
   if j!='A':save(n+'_shape'+j,d)
   rows2.append((n+'   '+j+('   ★' if j==recommend[n] else ''),compose(n,white,replace=d)))
  for j in ('A',recommend[n]):rows2.append(('棕色   '+j,compose(n,brown,replace=shape(n,j))))
 plate('01','结构拆解','五款均无中层。第二、三列单独保留一层发色，第四列独立显示投影与反光。',rows1,4,294,294)
 plate('02','局部轮廓   /   冷白与棕色','A 当前   ·   B 轻收   ·   C 多收   ·   ★ 建议   /   右两列对比棕色。此页未补缝或调暗反光。',rows2,5,292,292)
 put(rep/'structure.json',stats)
 checkpoint('structure A B C',['01','02'],'task060_plates.py attach glow')
def attach():
 cells=[]
 for n in B:
  fix=variant(n,fix=True);save(n+'_join',fix)
  crop0={'MH06':(200,290,460,550),'FH08':(183,185,443,445)}.get(n,(160,180,420,440))
  for hair,skin,rect,label in [(dark,0,box0,'常规'),(dark,0,crop0,'局部'),(silver,1,crop0,'银发')]:
   for j,d in enumerate([{},fix]):cells.append((n+'    '+label+('  ★ 补缝' if j else '  059'),compose(n,hair,skin,d).crop(rect)))
 plate('03','接合试补','每两列一组。左为 059，右为局部补发，不移动头部。MH06 同时检查右额角，详见 03b。',cells,6,257,257)
 init(src59)
 data=[]
 for n,x,y,label in [('MH06',395,210,'右额角'),('MH37',178,191,'微小对照'),('MH46',185,185,'细缝对照'),('FH06',122,228,'新增疑点'),('MH19',376,209,'额边复核')]:
  for j,(rgb0,sk) in enumerate([(dark,0),(silver,1)]):
   tile=render(prep(n),rgb0,sk) if n=='FH06' else compose(n,rgb0,sk)
   data.append((n+'  '+label,tile.crop((x,y,x+244,y+244))))
  if n=='MH06':
   for rgb0,sk in [(dark,0),(silver,1)]:data.append((n+'  ★ 右额角试补',compose(n,rgb0,sk,variant(n,fix=True)).crop((x,y,x+244,y+244))))
 plate('03b','局部复核   /   对照与筛查','首行对照 MH06 的右侧。其余两行仅观察 059，未修改对照或扩大试补。',data,4,291,291)
 checkpoint('attachment prototypes and controls',['03','03b'],'task060_plates.py glow')
def lights():
 cells=[];reg=[]
 for n in C0:
  for mode,title in zip('ABCDE',['当前','减弱','减弱＋柔边','分段','渐变分段']):
   d=variant(n,light=mode)
   if mode!='A':save(n+'_light'+mode,d)
   pick='C' if n=='MH14' else 'E'
   cells.append((n+'   '+mode+'  '+title+(' ★' if mode==pick else ''),compose(n,replace=d).crop((80,64,640,624))))
  for rgb0 in (red,white):
   for mode in ['A','C','E']:
    reg.append((n+'   '+mode,compose(n,rgb0,replace=variant(n,light=mode))))
 plate('05','高光试验   /   深发','同款固定轮廓、发色和肤色。只调独立 Glow 层。D 保留硬边，E 加柔边与局部强弱。',cells,5,301,301)
 plate('06','高光回查   /   朱红与冷白','每组三列依次为 A 当前、C 柔边、E 渐变分段。对照亮发上的白带与暗发上的亮度。',reg,6,242,242)
 checkpoint('highlight A-E',['05','06'],'task060_finish.py')
if __name__=='__main__':
 for name,fn in [('combo',combined),('structure',structure),('attach',attach),('glow',lights)]:
  if name in sys.argv:fn()
