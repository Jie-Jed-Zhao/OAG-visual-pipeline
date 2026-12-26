from task059_art import *
from task059_audit import F
import task055_battle as battle
review=out/'review';review.mkdir(exist_ok=True)
q=src('055_review')
exec(q[q.index('def plate'):q.index('targets=')].replace('055    /','059    /').replace("D['sharedassets1","F['sharedassets2").replace("n!='05' or j%2","True").replace('990,1150','1220,1480'))
looks=[(71,58,80),(229,230,247),(187,93,51),(77,145,222),(247,211,147),(52,48,56),(214,59,101)]
box=(217,113,955,851)
def show(n,j,crop0=box):
 battle.style(j)
 job=('Shield','Archer')[j%2] if n[0]=='M' else ('Rogue','Mage')[j%2]
 face=[7,2,9,4,1,6,12][j%7];beard=[0,7,0,2,0,8,0][j%7] if n[0]=='M' else 0
 return portrait(n,looks[j%7],face,beard,job).crop(crop0)
def plates():
 init(dest)
 for j,g in enumerate('MF'):
  label='男发' if not j else '女发'
  cases=sorted(n for n in inventory if n.startswith(g))
  page='0'+str(j+1)
  if not (review/(page+'.png')).exists():
   plate(page,label+'全览  /  '+str(len(cases))+' 款','新增款标记 +     ·     脸型、肤色、装备与发色轮换     ·     同比例离线装配',[(n+('   +' if n in names else ''),show(n,i)) for i,n in enumerate(cases)],5,306,306)
  print(page,flush=True)
  battle.style(-1)
  page='0'+str(j+3)
  if not (review/(page+'.png')).exists():
   plate(page,'冷白  /  '+label,'本批全部新增款     ·     固定 F07 与浅肤色     ·     检查发根、反光、眼部遮挡及耳侧接合',[(n,portrait(n).crop(box)) for n in names if n.startswith(g)],4,412,412)
  print(page,flush=True)
 if not (review/'05.png').exists():
  plate('05','深色与彩色  /  同款对照','每组从左到右为近黑、银灰、饱和色与暖棕     ·     保留独立反光层',[(n,portrait(n,looks[j]).crop(box)) for n in ['MH19','MH37','FH27','FH43'] for j in (5,1,3 if n[0]=='M' else 6,2)],4,358,358)
 if not (review/'06.png').exists():
  plate('06','局部  /  发际与接合','上排看分缝、细梢及剃短侧面     ·     下排看绑带、侧发与编发接合',[(n,portrait(n).crop((x,y,x+482,y+486))) for n,x,y in [('MH31',330,200),('MH38',315,214),('MH46',310,180),('MH47',319,196),('FH16',295,325),('FH36',320,338),('FH41',297,211),('FH43',328,200)]],4,430,434)
 if not (review/'07.png').exists():
  pairs={}
  for label,path in [('058 r3',parent/'package'),('059',dest)]:
   init(path)
   for i,n in enumerate(['MH33','MH39','FH22','FH27','MH28','FH36']):
    pairs.setdefault(n,[]).append((n+'    '+label,show(n,[1,4,3,0,2,6][i],(106,72,1078,1044))))
  plate('07','角色装配  /  前后对照','成对阅读     ·     左为父包，右为本批     ·     五官、肤色与装备固定',sum(pairs.values(),[]),4,412,412)
def units():
 init(dest);cells=[];frames={}
 for j,n in enumerate(['MH14','MH19','MH33','MH37','FH16','FH27','FH36','FH43']):
  job=('Shield' if j%2==0 else 'Archer') if j<4 else ('Rogue' if j%2==0 else 'Mage')
  battle.style(j);rgb0=[looks[4],looks[1],looks[2],(255,255,255)][j%4]
  beard=7 if j==0 else 0
  cells.append((n+'    '+job,portrait(n,rgb0,7,beard,job).crop(box)))
  for u,v in inventory[n]['battle'].items():battle.roles[u]=v['tint']
  for pose in ('Idle','Strike' if job=='Mage' else 'Attack','Hit','Casting1'):
   im,items=battle.unit(job,int(n[2:]),7,beard,pose)
   assert {v['sprite'] for v in inventory[n]['battle'].values()}<={v[1] for v in items}
   frames[n+pose]=dict(items=items,sha256=hashlib.sha256(im.tobytes()).hexdigest())
   if pose=='Idle':cells.append((n+'    Idle',im.crop(im.getbbox())))
  print(n,flush=True)
 bind(rep/'battle.json',dict(candidate=F,frames=frames))
 plate('08','立绘与战斗  /  静态装配','每对左为立绘，右为待机姿态     ·     战斗按可见范围适配，未采样动画',cells,4,355,355)
if __name__=='__main__':
 verify(dest,F);assert read(out/'audit.json')['candidate']==F
 if 'units' in sys.argv:units()
 else:plates()

