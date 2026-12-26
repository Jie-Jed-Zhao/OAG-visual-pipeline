from task065_audit import *
P=review
q=src('061_review');exec(q[q.index('def page('):q.index('def binary(')].replace('061    /','065    /').replace("'#485e78'","'#17df9c' if num=='04' else '#485e78'"))
q=src('047_render');exec(q[q.index("q=src('043_render')"):q.index('@lru_cache')])
cold=(234,240,255);silver=(181,184,197);dark=(70,51,56);gold=(246,191,114);red=(194,91,51);blue=(75,141,225)
def makepages():
 verify(target,candidate);load6(pkg)
 group=nums+[9];box0=(280,170,1000,890);jaw=(400,442,840,882)
 prev={i:scene(i).crop(jaw) for i in group}
 load6(target)
 def shot(i,f=7,h=23,c=cold,job='Shield',box=box0):return scene(i,f,h,c,job=job).crop(box)
 page('01','新增七款与 MB09 对照','MH23  /  MF07     冷白发色 · 统一画幅 · 右下为历史对照',[(mb(i),shot(i)) for i in group],4,310)
 page('02','同脸前后对照','每对左侧为 064，右侧为 065。末对 MB09 应保持原样。',[(mb(i)+'   /   '+s,im) for i in group for s,im in [('064',prev[i]),('065',shot(i,box=jaw))]],4,305)
 assert prev[9].tobytes()==shot(9,box=jaw).tobytes()
 page('03','男须全表','MB00 为空白对照，不计入十四款。固定 MF04 与 MH23。',[(mb(i),shot(i,4,c=silver,box=(352,321,922,891))) for i in range(15)],5,242)
 page('04','远颊与颌下接合','绿色为背景。检查 MB11 卷尖与 MB12 自然垂落，留意 MB13 唇隙。末格 MB09 对照。',[(mb(i),shot(i,1,box=jaw)) for i in group],4,365)
 page('05','表情与口部','每列同一须型，观察齿列、唇角和眉眼。',[(mb(i)+'   /   MF%02d'%f,shot(i,f,c=dark,box=(431,380,821,770))) for f in (7,13,14) for i in [5,10,13,14]],4,290)
 page('06','染色与细节','每列同一须型，检查发须色差、暗部与反光。',[(mb(i)+'   /   '+tag,shot(i,1,c=c,box=(348,287,948,887))) for tag,c in zip(['冷白','银灰','深棕','赤褐','高饱和蓝'],[cold,silver,dark,red,blue]) for i in [6,11,12,14]],4,235)
 page('08','职业装配','盾卫与弓手 · 正常立绘比例 · 留意披甲处的须尖和侧发遮挡。',[(mb(i)+'   MH%02d  MF%02d  '%(h,f)+('盾卫' if j%2==0 else '弓手'),shot(i,f,h,c,'Archer' if j%2 else 'Shield',(106,70,1246,1210))) for j,(i,h,f,c) in enumerate(zip(group,[5,2,7,23,29,5,7,2],[7,1,4,14,13,11,7,1],[gold,red,silver,blue,cold,dark,red,silver]))],4,330)
 print('static passed')
def poses():
 cells=[];logs={}
 for stage,path in [('064',pkg),('065',target)]:
  load6(path)
  for i in nums+[9]:
   c=silver;tile=scene(i,c=c).crop((317,165,1037,885))
   u,k=next(iter(dynamic('B',i).items()));roles[u]='hair'
   if stage=='065':cells.append((mb(i)+' / 立绘',tile))
   for pose in ('Idle','Attack'):
    im,log=unit('Shield',23,7,i,pose)
    assert any(row[0]==u and row[1]==k and row[-1]=='hair' for row in log)
    name=mb(i)+pose;sig=sha(im.tobytes());al=sha(alpha(im).tobytes())
    if stage=='064':logs[name]=dict(parent=sig,alpha=al,order=log);continue
    v=logs[name];assert log==v['order'] and al==v['alpha'] and (v['parent']==sig)==(i==9)
    v['candidate']=sig
    x,y,r,z=im.getbbox();cx=(x+r)//2
    cells.append((mb(i)+' / '+pose,im.crop((cx-300,y-24,cx+300,y+576))))
   textures.clear();print(stage,i)
 page('07','立绘与战斗装配','每组三格为同款立绘、待机和攻击。离线姿态模拟，末组为对照。',cells,6,220)
 put(logdir/'review.json',dict(candidate=candidate,parent=F,poses=logs,files=hashes(list(review.glob('*.png')))))
 mark('review passed',[logdir/'review.json',*review.glob('*.png')],'finish.py','human pending')
if __name__=='__main__':
 if not (review/'08.png').exists():makepages()
 poses()
