from task064_audit import *
from task064_hair import page,trial,visual
frame=(100,145,1050,1095)
def dressed(n='FH36',alt='A',ref=False,face=7,sk=0,col=brown,rect=frame):
 layers0=trial(alt).copy()
 if ref:layers0[robe]=Image.open(old/'mage/B.png').convert('RGBA')
 return pic(n or 'FH36',col,sk,'Mage',face,layers0,hidden() if not n else '').crop(rect)
def plates():
 init(pkg);left=[];right=[];combo=[]
 for n,face,sk,col in [('',7,0,brown),('FH36',7,0,white),('FH13',2,1,silver),('FH27',9,0,dark)]:
  left.append((n+'   063 A',dressed(n,face=face,sk=sk,col=col)))
  right.append((n+'   选稿 B',dressed(n,ref=True,face=face,sk=sk,col=col)))
 close=(512,531,928,947)
 detail=[('063 A',dressed('',rect=close)),('选稿 B',dressed('',ref=True,rect=close))]
 for j in ['A','D']:combo.append(('发 '+j+'   /   袍 A',dressed(alt=j)))
 reload64()
 final=[]
 for n,face,sk,col in [('',7,0,brown),('FH36',7,0,white),('FH13',2,1,silver),('FH27',9,0,dark)]:
  final.append((n+'   064 回读',dressed(n,face=face,sk=sk,col=col)))
 page('05','法师远肩   /   生产核对','左为 063 原版，中为人工选稿 B，右为 064 独立回读。去发仅供检查。', [left[0],right[0],final[0]]+detail+[('064 回读',dressed('',rect=close))],3,374)
 page('06','法师 B   /   跨发型','左 063，中为 B 试稿，右 064 回读。分别使用 F07、F02、F09。FH36 保持 063。',sum([list(t) for t in zip(left[1:],right[1:],final[1:])],[]),3,328)
 row=[]
 for j,item in zip('AD',combo):row.extend([item,('发 '+j+'   /   袍 B',dressed(alt=j)),('发 '+j+'   /   盗贼',visual(j,brown,frame=frame))])
 page('07','组合对照   /   头发与装备','上排为 063 发型，左 063 原袍、中 064 回读、右盗贼。下排为 FH36 D 实验合成，未入包。',row,3,338)
 for j in 'ABCD':
  assert read(logdir/'hair.json')['checks'][j]['eye']==0
 data=read(logdir/'hair.json')['checks'];tiles=[]
 for j in 'ABCD':
  img=visual(j);pen=ImageDraw.Draw(img)
  for y,x1,x2,c,w in data[j]['tracks'][1:5]:
   pen.line((x1*2,y*2,x2*2,y*2),'#24d5cb',2);pen.ellipse((c*2-3,y*2-3,c*2+3,y*2+3),'#f28643')
  tiles.append((j+'   诊断',img.crop((300,195,680,575))))
 page('04','脸侧横截面   /   仅作诊断','青线为前发截面外缘范围，橙点为区间中点。含外梢的截面可能有间断。点位不代表颅骨或感知重心。',tiles,4,269)
 ids=hashes(review.glob('*.png'))
 put(logdir/'review.json',dict(parent=F,candidate=candidate,companion=b['companion']['candidate'],files=ids,experimentalHair='BCD',mage='B'))
 mark('review rendered',[logdir/'review.json',*review.glob('*.png')],'finish.py')
if __name__=='__main__':plates()
