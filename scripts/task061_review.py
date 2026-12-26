from task061_draw import *
@lru_cache(20)
def state(n,j):
 return {s:Image.open(O/n/(j+s+'.png')).convert('RGBA') for s in 'RFSH'} if j!='A' else {}
def cell(n,j,rgb0=white,sk=0):return compose(n,rgb0,sk,state(n,j))
def page(num,title,note,cells,cols,w):
 canvas=Image.new('RGB',(48+cols*(w+8),100+math.ceil(len(cells)/cols)*(w+35)),'#122036')
 g=ImageDraw.Draw(canvas)
 def label(x,y,s,z,c):g.text((x,y),s,c,ImageFont.truetype('msyh.ttc',z))
 label(24,12,'061    /    '+num+'      '+title,25,'#ffedcb')
 label(25,53,note,16,'#acc7de')
 for i,(s,im) in enumerate(cells):
  x=24+(w+8)*(i%cols);y=86+(w+35)*(i//cols)
  label(x,y,s,16,'#ffcf83' if '★' in s else '#c9e4ed')
  bg=Image.new('RGB',im.size,'#485e78');bg.paste(im,mask=alpha(im))
  canvas.paste(bg.resize((w,w),Image.Resampling.LANCZOS),(x,y+25))
 canvas.save(P/(num+'.png'))
def binary(a,t=128):return a.point(lambda v:255 if v>=t else 0)
def count(a):return a.histogram()[255]
def metrics():
 atlas=read(R/'atlas.json');data={}
 for n in N:
  row={};data[n]=row
  head=alpha(layers(n)['S1:1796' if n=='MH19' else 'S1:2385'][1])
  for j in 'ABCD':
   a={s:alpha(state(n,j).get(s,layers(n)[s][1])) for s in 'RFSH'}
   f=binary(a['F']);h=binary(a['H'],24)
   hair=binary(ImageChops.lighter(a['F'],a['R']))
   skin=ImageChops.subtract(binary(head),f)
   if j=='B':base=skin;front=f
   risk={}
   for s,k in keys(n).items():
    if not k:continue
    g=atlas[k];scale=1300/g['size'][0];x,y,u,v=g['rect'];i,l=g['translation']
    bounds=[round((x-i)*scale-210),round(1190-(v-l)*scale),round((u-i)*scale-210),round(1190-(y-l)*scale)]
    m=binary(a[s],24);bb=m.getbbox()
    m.paste(0,tuple(bounds))
    risk[s]=dict(slot=bounds,box=bb,out=count(m))
   r=row[j]=dict(glowBeyond2=count(ImageChops.subtract(h,hair.filter(ImageFilter.MaxFilter(5)))),slots=risk,temple=count(skin.crop((248,260,312,345))))
   if j in 'CD':
    m=ImageChops.subtract(skin,base)
    r.update(extraSkin=count(m),extraBox=m.getbbox(),eyesChanged=count(ImageChops.difference(f,front).crop((312,362,480,446))))
   print(n,j,{s:v['out'] for s,v in risk.items() if v['out']},r['glowBeyond2'],r.get('extraSkin'),r.get('extraBox'),r.get('eyesChanged'),r['temple'])
 put(R/'checks.json',data)
guides={'F':[127,210,93,176,125,133,151,99,201,111,238,119,245,171],
'M':[124,214,91,175,125,134,152,102,202,113,237,120,244,173]}
flows={'FH13':[[149,106,80,149,108,237],[212,115,280,154,250,262]],'FH36':[[178,103,92,138,124,238],[125,239,127,258,116,275],[246,132,264,174,247,239]],'MH19':[[190,114,77,126,120,219],[127,233,119,274,64,290]]}
def diag():
 cells=[]
 for n in N[:3]:
  bald=compose(n,omit='RFSH')
  for i,t in enumerate([bald,cell(n,'A'),cell(n,'D')]):
   t=t.copy();d=ImageDraw.Draw(t)
   if i<2:
    p=guides[n[0]]
    for dx,clr in [(0,'#00b399'),(-12,'#ff9863')]:
     q=path([x+(dx if j in (2,4) else 0) for j,x in enumerate(p)],2)
     d.line(q,clr,3)
    d.line(path([200,112,209,170,214,228,213,250,201,282],2),'#b964e1',3)
   else:
    for p in flows[n]:
     q=path(p,2);d.line(q,'#007f81',4)
     x,y=q[-1];ang=math.atan2(y-q[-4][1],x-q[-4][0])
     d.polygon([(x,y)]+[(x-19*math.cos(ang+a),y-19*math.sin(ang+a)) for a in [-.45,.45]],'#007f81')
   for x,y in {'FH13':[(124,200),(144,247)],'MH19':[(122,202),(129,237)],'FH36':[(126,202),(140,254),(252,252)]}[n]:
    d.ellipse((2*x-6,2*y-6,2*x+6,2*y+6),'#f7a32a','#412947',2)
   cells.append((n+'   '+['去发装配 + 推测','059 + 同一参考','D   发流示意'][i],t))
 page('01','头部与支撑   /   推测线仅用于诊断','青绿与橙线为两种后脑假设，紫线为面部中线估计，金点标耳侧与颈侧或束发位置。右列箭头示意设计走向。',cells,3,354)
 put(R/'guides.json',dict(inferred=guides,occipitalControlOffset=-12,flow=flows))
def plates():
 for idx,n in enumerate(N[:3]):
  labels=['A    059 原样','B    060 结构 + 既定材质','C    顶弧与前后宽度','D    ★ '+['耳后分束 · 下颌放开','辫后收束 · 留窄披发','耳后折转 · 马尾下坠'][idx]]
  cells=[]
  for rgb0,roi in [(brown,(0,0,720,720)),(white,(30,50,650,670)),(dark,[(150,185,510,545),(116,278,516,678),(98,186,554,642)][idx])]:
   for j,title in zip('ABCD',labels):cells.append((title,cell(n,j,rgb0).crop(roi)))
  page('0'+str(idx+2),n+'    /    结构选择','只在 B、C、D 之间判断结构。固定 F07、肤色、装备与高光处理。首行完整装配，第二行冷白，第三行深发局部。',cells,4,328)
 page('05','FH30 与 FH32    /    迁移','FH30 保留锯齿刘海，拆开颊侧与衣领。FH32 保留外挑，比较直边与翻出的分束。每款上棕下白。',[(n+'    '+j+'   '+t,cell(n,j,col)) for n in N[3:] for col in (brown,white) for j,t in zip('ABCD',['059','060 结构','头形','分束'])],4,292)
 page('06','五款综合首件    /    常规 204 px','上两行对比旧结构与新设计，下两行回看冷白和栗色。D 为实验方案，待人工选择。',[(n+'   '+j,cell(n,j,col)) for j,col in [('B',brown),('D',brown),('D',white),('D',(113,58,48))] for n in N],5,204)
 page('07','发根、眼部与装备    /    F07','上两行为浅肤深发，下两行为深肤银发。B 与 D 逐列比较。仅限当前装配与裁区。',[(n+'   '+j,cell(n,j,col,sk).crop((128,144,616,632))) for sk,col in enumerate([dark,silver]) for j in 'BD' for n in N],5,273)
if __name__=='__main__':
 check();metrics();diag();plates()

