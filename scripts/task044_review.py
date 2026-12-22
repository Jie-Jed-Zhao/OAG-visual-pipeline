"""Review only decoded packages. Pose groups use serialized transforms."""
import task044_render as r
import sys
def panels():
 names=['原版','CP013','Task044']
 labels=['待机','施法','敌对施法','普通攻击','受击']
 desc=['A    H34 / F06    青发 · 中肤色','B    H04 / F10    黑发 · 深肤色']
 for j in range(2):
  im=page('01    '+('AB'[j]),'女性法师    '+desc[j],'自动存档原生组合    /    上排立绘，下排待机与施法    /    战斗显示默认法杖假设',1570,891)
  for i,label in enumerate(names):
   x=20+i*512;card(im,x,0,506,555,label,stills[i][j].crop((0,150,1120,1300)),idx=i)
   for z in range(2):card(im,x+z*253,560,253,319,'',units[i][j][z].crop(boxes[j][z]),idx=i)
  save(im,'01-'+('AB'[j]))
  im=page('02    NATIVE','原始立绘画布    '+desc[j],'每栏 1300 × 1300，建议按 100% 查看   /   原生透明边界',3956,1345)
  for i,label in enumerate(names):card(im,20+i*1308,0,1300,1345,label,stills[i][j],False,i)
  save(im,'02-'+('AB'[j]))
 im=page('03    DETAIL','材质与接缝    局部放大','左为 CP013，右为 Task044    /    披肩与胸扣、握杖和腰封、杖头与发际',1760,1740)
 for j,(s,box) in enumerate([(1,(217,605,807,996)),(0,(200,959,796,1300)),(0,(23,349,529,691))]):
  for i in (1,2):card(im,20+(i-1)*864,j*579,855,572,names[i]+'    /    '+desc[s],stills[i][s].crop(box),idx=i)
 save(im,'03-detail')
 im=page('04    COMBAT','五组战斗姿态    双角色对照','A 与 B 各按原版、CP013、Task044 排列   /   采用预制体变换和蒙皮权重，未播放动画',2020,2090)
 for k,label in enumerate(labels):
  for j in range(2):
   for i,n in enumerate(names):
    card(im,16+j*1000+i*330,418*k,326,411,'AB'[j]+'  '+label+'   /   '+n,units[i][j][k].crop(boxes[j][k]),idx=i)
 save(im,'04-poses')
 im=page('05    FIELD','战场可读性    统一尺度','上排 A，下排 B    /    同组左为 CP013，右为 Task044    /    100 与 50 px 每世界单位，非实机截图',2870,1520)
 for j in range(2):
  for t,k in enumerate([0,2,3]):
   for i in [1,2]:
    for z in [1,2]:
     tile=units[i][j][k].crop(boxes[j][k])
     tile=tile.resize(tuple(round(w/(3*z)) for w in tile.size),Image.Resampling.LANCZOS)
     assert tile.width<=466 and tile.height<=428/z,tile.size
     card(im,18+946*t+472*(i-1),760*j+(z-1)*482,466,475 if z==1 else 267,labels[k]+'  '+names[i]+('    ×1' if z==1 else '    ×0.5'),tile,False,i)
 save(im,'05-field')
 im=page('06    UI','立绘显示尺度    两名法师','沿用 Task040 裁框和 337 × 491 尺寸    /    该裁框会截去部分杖头，实际 UI 待复验',1067,1094)
 for j in range(2):
  for i,label in enumerate(names):
   tile=stills[i][j].crop((182,80,1012,1290)).resize((337,491),Image.Resampling.LANCZOS)
   card(im,20+i*345,544*j,337,536,label+'    /    '+['H34  F06','H04  F10'][j],tile,False,i)
 save(im,'06-ui')
 im=page('07    FIT','兼容性    两个存档槽的四组外观','每组左为 CP013，右为 Task044    /    上为自动存档，下为 111    /    观察后发、肩线、领口和握杖处',1750,1190)
 for j,s in enumerate(cases):
  h,f=style(s)
  for i in (1,2):
   card(im,15+j%2*864+(i-1)*429,j//2*594,424,586,f'H{h:02}  F{f:02}   /   '+names[i],stills[i][j].crop((130,176,1014,1300)),idx=i)
 save(im,'07-fit')
 im=page('08    SOCKET','武器挂点    默认杖与隐藏杖','两名角色均未记录已装备武器。此处仅检验槽位与握持关系，运行时显示策略待核。',1820,850)
 for j in range(2):
  for k,label in enumerate(labels):
   card(im,18+k*358,j*422,352,415,label+'   /   '+['默认杖','隐藏杖'][j],[units[2][0][k],unarmed[k]][j].crop(boxes[0][k]),idx=2)
 save(im,'08-staff')
def cross():
 switch(cp);colors.update(hair=(216,212,217,255),eye=(96,174,142,255),base=(250,207,175,255),shade=(219,150,113,255))
 sh=static(parts('M',1,3,2));colors.update(hair=(250,243,216,255),eye=(74,169,173,255))
 rogue=static(parts('F',3,6))
 switch(archer/'package')
 s=next(v for _,v in roster(files,'autosave') if v['CharacterClass']=='S1:44426' and v['recruited'])
 h,f=style(s);c=rows['S1:44426']['M'];l=parts('M',h,f,9)
 ar=static(l[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+l[2:])
 im=page('09    LINEUP','四职业美术对照    同比例立绘','前两栏为 CP013 参考组合，弓手为 Task043 v2，两名法师为 Task044    /    每栏相同 1300² 画布，等比缩至 480²',2456,535)
 for j,(n,t) in enumerate(zip(['盾卫   /   H01  F03  B02','盗贼   /   H03  F06','弓手   /   H29  F02  B09','法师 A   /   H34  F06','法师 B   /   H04  F10'],[sh,rogue,ar,*stills[2][:2]])):
  card(im,16+j*486,0,480,525,n,t)
 save(im,'09-lineup')
if __name__=='__main__':
 r.init()
 from task044_render import *
 assert re.fullmatch('v[0-9]+',sys.argv[1])
 dest=out/sys.argv[1];pkg=dest/'package';review=dest/'plates';review.mkdir()
 build=read(dest/'build.json');sig={n:v['candidate'] for n,v in build['files'].items()}
 verify(pkg,sig)
 q=src('043_review')
 exec(q[q.index('def text('):q.index('def plates(')].replace('043      +      ARCHER','044      +      MAGE'))
 stills=[];units=[];logs=[];unarmed=[]
 for i,pkgpath in enumerate((game,cp,pkg)):
  switch(pkgpath);stills.append([still(s) for s in cases]);batch=[];log={}
  for j,s in enumerate(samples):
   us=[]
   for pose in poses:
    u,ls=unit(s,pose);us.append(u);log[str(j)+pose]=ls
    assert sum(k in mgr['weapons'] for k,v,z,c in ls)==1
    if i==2 and not j:
     w,_=unit(s,pose,staff=False);assert diff(w,u);unarmed.append(w)
   batch.append(us)
  units.append(batch);logs.append(log)
 assert logs[1]==logs[2]
 assert all(diff(x,y) for x,y in zip(stills[1],stills[2]))
 assert all(diff(x,y) for j in range(2) for x,y in zip(units[1][j],units[2][j]))
 boxes=[[pad(union([u[j][k].getbbox() for u in units]),8) for k in range(5)] for j in range(2)]
 print(boxes,flush=True)
 panels();cross();verify(pkg,sig)
 dump(dest/'review.json',dict(candidate=sig,build=digest(dest/'build.json'),poses=logs[2],skin=skinlog,cases=cases,images={p.name:digest(p) for p in review.glob('*.png')}))
