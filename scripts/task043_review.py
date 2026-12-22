"""Generate review plates only from decoded packages."""
import task043_render as r
import sys
def text(im,x,y,s,z=22,c='#d2dfed',bold=False):
 face='msyhbd.ttc' if bold else 'msyh.ttc'
 ImageDraw.Draw(im).text((x,y),s,c,ImageFont.truetype(face,z))
def page(name,title,subtitle,w,h):
 im=Image.new('RGB',(w,h+158),'#101b2b')
 text(im,34,19,'OAG     /     043      +      ARCHER                                   '+name,18,'#f0ba6b',True)
 text(im,32,52,title,34,'#faf8f4',True)
 text(im,34,109,subtitle,18)
 return im
def card(im,x,y,w,h,label,pic,fit=True,idx=0):
 y+=142
 d=ImageDraw.Draw(im);d.rectangle((x,y,x+w-1,y+h-1),fill='#35445b' if idx!=2 else '#3c4e66')
 if label:
  d.rectangle((x,y,x+w-1,y+44),fill='#253448')
  text(im,x+15,y+7,label,19,'#f7c781' if idx==2 else '#e3e8ee',True)
  y+=45;h-=45
 if fit:pic=ImageOps.contain(pic,(w,h),Image.Resampling.LANCZOS)
 im.paste(pic,(x+(w-pic.width)//2,y+h-pic.height),pic)
def save(im,n):im.save(review/(n+'.png'))
def plates():
 names=['原版','CP013','Task043']
 captions=['原版  /  原生外观','CP013  /  通用组件','Task043  /  职业装备']
 im=page('01    OVERVIEW','弓箭手    男性首件','同一存档配置   ·   H29   F02   B09    /    木弓    /    静态与待机离线装配',1568,871)
 for i,t in enumerate(stills):
  x=20+i*512
  card(im,x,0,504,544,captions[i],t.crop((115,175,1185,1300)),idx=i)
  card(im,x,550,504,312,'',units[i][0].crop(bounds[0]),idx=i)
 save(im,'01-overview')
 for j,(n,title,box) in enumerate([('02-portrait','立绘原始画布    1300 × 1300',None),('03-detail','肩颈与护腕    细节放大',True)]):
  w,h=(1300,1345) if not box else (752,1200)
  im=page('0'+str(j+2)+'    PORTRAIT',title,'立绘原像素   ·   请按 100% 查看' if not box else '上方为胡须、领口和箭袋   ·   下方为胸甲、背带和护腕   ·   放大约 1.5 倍',w*3+56,h)
  for i,t in enumerate(stills):
   x=20+i*(w+8)
   if not box:card(im,x,0,w,h,captions[i],t,False,i)
   else:
    card(im,x,0,w,594,captions[i],t.crop((163,526,673,898)),idx=i)
    card(im,x,600,w,600,'',t.crop((311,885,831,1300)),idx=i)
  save(im,n)
 labels=['待机','攻击','受击','施法 1','敌对施法','替代攻击']
 im=page('04    POSES','战斗装备    六组姿态','每组从左到右为原版、CP013、Task043   ·   序列化变换重建，未采样游戏动画曲线',1830,1190)
 for j,p in enumerate(poses):
  for i in range(3):
   card(im,18+900*(j%2)+i*298,j//2*396,294,386,labels[j]+'   /   '+names[i],units[i][j].crop(bounds[j]),idx=i)
 save(im,'04-poses')
 im=page('05    SCALE','战场可读性    尺度模拟','每组左为 CP013，右为 Task043    /    统一按 100 px 每世界单位与半尺度绘制，非实机截图',2094,756)
 for j in range(3):
  for i in (1,2):
   tile=units[i][j].crop(bounds[j])
   for a in (1,2):
    t=tile.resize(tuple(round(v/(3*a)) for v in tile.size),Image.Resampling.LANCZOS)
    assert t.width<=340 and t.height<=405/a+5
    card(im,15+688*j+(i-1)*344,462*(a-1),340,454 if a==1 else 276,labels[j]+'  '+names[i]+'   ×'+('1' if a==1 else '0.5'),t,False,idx=i)
 save(im,'05-scale')
 im=page('06    FIT','组件兼容性    发型、脸型与须口','每组左为 CP013，右为 Task043    /    首组沿用存档色，其余为离线换色抽样',1720,1090)
 for j,(h,f,b) in enumerate(combos):
  for i in (0,1):
   card(im,16+844*(j%2)+i*419,544*(j//2),414,532,f'H{h:02}  F{f:02}  B{b:02}    /    '+names[i+1],fits[i][j].crop((235,191,940,1021)),idx=i+1)
 save(im,'06-fit')
if __name__=='__main__':
 r.init('r1')
 from task043_render import *
 assert re.fullmatch('v[0-9]+',sys.argv[1])
 dest=out/sys.argv[1];pkg=dest/'package';review=dest/'plates';review.mkdir()
 build=read(dest/'build.json');sigs={n:v['candidate'] for n,v in build['files'].items()}
 verify(pkg,sigs);verify(cp,proof['jointSHA256']);verify(game,proof['originalSHA256'])
 stills=[];units=[];fits=[];logs=[];combos=[(29,2,9),(1,3,0),(12,5,4),(24,6,2)]
 for i,p in enumerate([game,cp,pkg]):
  use(p);setcolors();stills.append(still());batch=[];log={}
  for pose in poses:
   t,log[pose]=unit(pose);batch.append(t)
  units.append(batch);logs.append(log)
  if i:
   cells=[]
   for j,(h,f,b) in enumerate(combos):
    if j:colors.update(hair=[None,(246,206,155,255),(98,165,114,255),(229,228,251,255)][j],eye=(65,175,193,255))
    if j==2:colors.update(base=(153,99,75,255),shade=(101,62,60,255))
    if j==3:colors.update(base=(255,223,192,255),shade=(211,155,134,255))
    cells.append(still(h,f,b))
   fits.append(cells)
 assert logs[1]==logs[2] and all(diff(x,y) for x,y in zip(units[1]+fits[0],units[2]+fits[1]))
 bounds=[pad(union([u[j].getbbox() for u in units]),12) for j in range(6)]
 print(bounds,flush=True)
 plates()
 verify(pkg,sigs)
 dump(dest/'plates.json',dict(candidate=sigs,build=digest(dest/'build.json'),poses=logs[-1],skin=skinlog,combos=combos,images={p.name:digest(p) for p in review.glob('*.png')}))
