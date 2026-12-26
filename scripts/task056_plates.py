from task056_study import *
review=out/'review'
def plate(num,title,caption,rows0,cols,w,h):
 bg='#405670'
 canvas=Image.new('RGB',(48+cols*(w+10),102+len(rows0)*(h+34)),'#122034')
 d=ImageDraw.Draw(canvas)
 def write(x,y,t,size,ink='#c6d7e5'):d.text((x,y),t,ink,ImageFont.truetype('msyh.ttc',size))
 write(24,10,'056    /    '+num+'     '+title,26,'#fff4d9')
 write(25,52,caption,16)
 for r,cells in enumerate(rows0):
  for i,(label,im) in enumerate(cells):
   x=26+i*(w+10);y=88+r*(h+34)
   write(x,y,label,16);y+=24
   d.rectangle((x,y,x+w-1,y+h-1),bg)
   im=im.resize((w,h),Image.Resampling.LANCZOS)
   canvas.paste(im,(x,y),im)
 p=review/(num+'.png');storepng(p,canvas)
 preview=Image.open(p);preview.thumbnail((1100,1250))
 storepng(out/('check'+num+'.png'),preview)
def crop(n,c,t,box):
 with Image.open(sample(n+'-'+c+'-'+t)) as im:return im.crop(box)
def matrix(num,title,items,t,box,w,h):
 plate(num,title,'A  现行     B  减笔     C  降对比     D  重组高光     E  主次分组      /      同行固定脸型、肤色、装备与取景',
 [[(n+'    '+c,crop(n,c,t,box)) for c in 'ABCDE'] for n in items],5,w,h)
if __name__=='__main__':
 for num,t,label in [('01','W','冷白'),('04','K','暗紫'),('05','G','浅金')]:
  matrix(num,label+'   /   六款横向比较',names,t,(211,119,931,839),308,308)
 matrix('02','长发   /   发顶、侧束、垂肩后发',names[:2],'W',(242,226,890,874),540,540)
 matrix('03','尖束   /   发根与亮带',names[2:5],'W',(306,194,854,632),500,400)
 switch(pkg);palette()
 def reference(t):
  colors['hair']=tints[t]+(255,)
  im=Image.new('RGBA',(1300,1300))
  for k,z in parts('M',5,7):
   if k:im.alpha_composite(tint(cached(k),z))
  return im
 plate('06','普通尺寸   /   完整立绘','每格 180 px，按原尺寸查看。最后一行是已接受的 MH05。',[
 [(n+'  '+c,crop(n,c,'W',(0,0,1300,1300))) for c in 'ABCDE'] for n in names]+[[(label,reference(t)) for t,label in zip('WKG',['MH05  冷白','MH05  暗紫','MH05  浅金'])]],5,180,180)
 diag=[]
 for n in ['MH03','FH08']:
  for t in 'WK':
   colors['hair']=tints[t]+(255,)
   im=Image.new('RGBA',(1300,1300))
   for k,z in parts(n[0],int(n[2:]),7)[:-1]:
    if k:im.alpha_composite(tint(cached(k),z))
   box=(246,152,906,812)
   diag.append([(n+'    A',crop(n,'A',t,box)),(n+'    A 去反光试验',im.crop(box)),(n+'    E',crop(n,'E',t,box))])
 plate('07','独立反光层诊断','仅中列临时隐藏最后一层，未纳入主试验。',diag,3,340,340)
 log('07 张图就绪，下一步图检与诊断。')
