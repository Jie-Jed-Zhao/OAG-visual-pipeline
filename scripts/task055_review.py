from task055_battle import *
audit=read(out/'audit.json');assert audit['candidate']==D
review=out/'review';review.mkdir(exist_ok=True)
def plate(n,name,note,cells,cols,w,h):
 canvas=Image.new('RGB',(48+cols*(w+12),104+math.ceil(len(cells)/cols)*(h+42)),'#111e31')
 d=ImageDraw.Draw(canvas)
 def txt(x,y,t,s=17,col='#f5cc8a'):d.text((x,y),t,col,ImageFont.truetype('msyh.ttc',s))
 txt(24,10,'055    /    '+n+'     '+name,27,'white')
 txt(24,52,note,17,'#aecbdc')
 txt(canvas.width-256,19,'离线  ·  '+D['sharedassets1.assets.resS'][:12],16,'#8ddccb')
 for j,(label0,a) in enumerate(cells):
  x=28+j%cols*(w+12);y=86+j//cols*(h+42)
  txt(x,y,label0);y+=27
  d.rectangle((x,y,x+w-1,y+h-1),'#405670' if n!='05' or j%2 else '#947967')
  a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
  canvas.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
 p=review/(n+'.png')
 if p.exists():assert Image.open(p).tobytes()==canvas.tobytes()
 else:canvas.save(p)
 canvas.thumbnail((990,1150));canvas.save(out/('check'+n+'.png'))
targets=[(tag[0],i) for tag,i,ks in entries()]
def name(g,i):return '%sH%02d'%(g,i)
def portrait(g,i,f=7,b=0,job=None,crop=(226,106,936,816)):
 return still(job or ('Shield' if g=='M' else 'Rogue'),i,f,b).crop(crop)
def iris(g,h,f):
 hair=alpha(cached(ids(g,'H',h)[1]))
 if not ids(g,'F',f)[2]:return None
 eye=alpha(cached(ids(g,'F',f)[2]))
 def ratio(box):
  e=eye.crop(box);total=ImageStat.Stat(e).sum[0]
  return round(ImageStat.Stat(ImageChops.multiply(e,ImageOps.invert(hair.crop(box)))).sum[0]/total,4) if total else None
 return [ratio((455,420,630,610)),ratio((630,420,765,610))]
both={};metrics={}
for stage,path in [('P',cp),('N',pkg)]:
 switch(path);cached.cache_clear();style(-1)
 for g,h in targets:
  k=name(g,h);both[stage+k]=portrait(g,h)
  metrics[stage+k]={f:iris(g,h,f) for f in (1,7,8,13,14)}
  if stage=='N':
   assert diff(both['P'+k],both['N'+k])
   if k!='MH03':assert metrics['P'+k]==metrics['N'+k]
  textures.clear()
 print(stage,flush=True)
if not (out/'iris.json').exists():dump(out/'iris.json',metrics)
plate('01','十一款发型','第七组五官   /   同一光色与取景   ·   MH 男发     FH 女发     资源编号',[(name(*t),both['N'+name(*t)]) for t in targets],4,324,324)
plate('02','原发与成品','每对左为 CP016 未处理原发，右为 055。脸、身体与装备沿用 CP016。',[(name(*t)+lab,both[s+name(*t)]) for t in targets for s,lab in [('P','  原发'),('N','  成品')]],4,320,320)
groups=[1,3,4,5,6,8,9,29]
plate('03','男女对应与战斗共用','相邻男女共用同一战斗根。静态分别装配，含备用图。',[(name(g,h)+(' 新' if (g,h) in targets else ' 既有')+('   战斗调色' if h in (6,8,9) else '   战斗保留'),portrait(g,h)) for h in groups for g in 'MF'],4,294,294)
cells=[]
for g,h in [('M',3),('F',6),('M',8),('F',9),('F',29)]:
 for col,title in [((255,255,255),'冷白'),((61,48,77),'暗紫'),((193,70,40),'朱红'),((251,221,154),'浅金')]:
  colors.update(hair=col+(255,));cells.append((name(g,h)+'   '+title,portrait(g,h,crop=(192,98,950,934))))
plate('04','染色与前后层','乘色模拟   /   重点看后发、鬓角和固定高光',cells,4,275,304)
style(-1)
risks=[('M',9,7,0),('F',9,8,0),('M',3,13,9),('F',1,13,0),('M',4,14,8),('F',5,14,0),('M',6,1,7),('F',6,7,0),('M',8,8,9),('F',8,8,0),('M',9,14,9),('F',29,13,0)]
def desc(g,h,f,b):return name(g,h)+'  '+g+'F%02d'%f+('  MB%02d'%b if b else '')
plate('05','接合与遮挡','左上 MH09 × MF07   /   检查远眼、发根、耳侧与下颌。原图按像素放大查看。',[(desc(g,h,f,b),portrait(g,h,f,b,crop=(342,238,825,721))) for g,h,f,b in risks],3,510,510)
combat=read(out/'battle.json');assert combat['candidate']==D
cells=[]
for j,c in enumerate(cases):
 job,h,f,b=c;g='M' if job in ('Archer','Shield') else 'F'
 style(3);cells.append((desc(g,h,f,b),portrait(g,h,f,b,job)))
 for p in ('Idle','Strike' if job=='Mage' else 'Attack','Hit','Casting1'):
  key=str(j)+p+'.png';path=out/'battle'/key
  assert digest(path)==combat['frames'][key]
  cells.append((job+'   '+p,Image.open(path)))
 if j in (5,10):
  plate('06' if j==5 else '07','共享战斗发色' if j==5 else '既有战斗对照','同一行使用同一套外观。四种姿态为离线装配。',cells,5,212,208);cells=[]
controls=[('M',5,13,9,'Archer'),('F',3,14,0,'Mage'),('M',29,14,8,'Shield'),('F',4,13,0,'Rogue'),('M',2,7,7,'Shield'),('F',35,8,0,'Mage')]
cells=[]
for stage,path in [('N',pkg),('P',cp)]:
 switch(path);cached.cache_clear()
 for j,(g,h,f,b,job) in enumerate(controls):
  style(j);im=still(job,h,f,b)
  if stage=='N':cells.append((job+'  '+desc(g,h,f,b),im))
  else:assert not diff(cells[j][1],im)
plate('08','历史混搭','六组完整立绘   /   CP016 与 055 拼装逐像素相同',cells,3,390,390)
log('01–08 已生成。下一步检查成图及复核安装。')

