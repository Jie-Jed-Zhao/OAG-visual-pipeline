from task063_review import *
init(target);d=alternatives()
frames=[]
for n in ['FH27','FH06']:
 for j in 'ABC':
  frames.append((n+'    '+j,pic(n,brown,job='Mage',replace={robe:d[j]}).crop((100,150,1050,1100))))
page('06b','法师披肩   /   长发复核','A 为 063 回读，B、C 为独立试稿。长卷发与长束发均使用同一套披肩参数。',frames,3,330)
mark('long hair checks',[review/'06b.png',logdir/'edge.json',work/'inspect.png'],'finish.py')
