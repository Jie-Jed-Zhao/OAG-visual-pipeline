from task047_render import *
assembly=read(out/'assembly.json');audit=read(out/'audit.json')
assert D==assembly['candidate']==audit['candidate']
review=out/'review';review.mkdir(exist_ok=True)
def frame(key,crop=None):
 p=out/'frames'/(key+'.png')
 assert digest(p)==assembly['frames'][p.name]
 a=Image.open(p).convert('RGBA')
 return a.crop(a.getbbox() if crop is None else crop)
def sheet(n,title,note,cells,cols,w,h):
 canvas=Image.new('RGB',(40+(w+12)*cols,118+math.ceil(len(cells)/cols)*(h+44)),'#111c30')
 d=ImageDraw.Draw(canvas)
 def txt(x,y,t,s=17,col='#ffdd9b'):d.text((x,y),t,col,ImageFont.load_default(size=s))
 txt(22,14,'047   /   '+n+'     '+title,28,'#eff7ff')
 txt(24,56,note,17,'#bcd4ee')
 txt(canvas.width-295,22,'OFFLINE    /    '+D['sharedassets2.assets'][:12],15,'#9bd9ce')
 for j,(title,a) in enumerate(cells):
  x=24+j%cols*(w+12);y=95+j//cols*(h+44)
  txt(x,y,title,16);y+=25
  d.rectangle((x,y,x+w-1,y+h-1),'#354861')
  a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
  canvas.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
 canvas.save(review/(n+'.png'))
 canvas.resize((950,round(950*canvas.height/canvas.width))).save(out/('check'+n+'.png'))
head=(238,76,932,820);facebox=(407,329,776,698)
allnames=[t+str(i) for t,i,k in entries()]
sheet('01','Batch 02    /    17 portrait variants, 12 catalogue IDs','All pending review     /     M or F = gender      F = face      H = hair      B = beard      * inspect overlap on 07',
 [(k+(' *' if k in ['FH21','FH35','FH44','MF7','MB7'] else ''),frame('B'+k,head)) for k in allnames],6,247,263)
def pair(name,box):
 return [(name+'   /   '+('CP014' if s=='A' else '047'),frame(s+name,box)) for s in 'AB']
sheet('02','Faces    /    paired at equal scale','Left CP014, right 047    /    H23 male and H03 female    /    compare eye slope, brow spacing and lip position',sum([pair(k,facebox) for k in allnames[:6]],[]),6,300,300)
sheet('03','Hair & beard    /    native white','Left CP014, right 047    /    F01 fixed    /    tinted assemblies on 04 and 06',sum([pair(k,head if k[1]=='H' else (402,350,805,753)) for k in allnames[6:]],[]),6,259,279)
def full(i,s='B'):return frame(s+str(i)+'still',(0,0,1300,1300))
sheet('04','Party    /    four occupations','047    /    shared bodies, original proportions and equipment    /    skin and dye samples are offline simulations',[(label(c),full(i)) for i,c in enumerate(cases[:10])],5,355,355)
def row(i):
 c=cases[i];title=label(c)
 return [(title,frame('B'+str(i)+'still',head))]+[(p,frame('B'+str(i)+p)) for p in ['Idle','Strike' if c[0]=='Mage' else 'Attack','Hit','Casting1']]
sheet('05','Portrait and battle','047    /    serialized pose branches only    /    closed-eye Hit retained    /    no timeline or camera simulation',sum([row(i) for i in (0,1,2,5,7,9)],[]),5,258,235)
sheet('06','Mixed components and controls','Each pair CP014 then 047    /    top half mixes batches, bottom half checks historical equipment controls',
 [(label(cases[i])+'  '+('CP' if s=='A' else '047'),frame(s+str(i)+'still',head) if i<14 else full(i,s)) for i in range(10,18) for s in 'AB'],4,330,330)
sheet('07','Inspection points','Each pair CP014 then 047    /    compare inherited fringe occlusion, smile and jaw contact    /    F12 has no casting branch in this reconstruction',
 [(title+'   '+('CP014' if s=='A' else '047'),frame(s+str(i)+'still',(362,308,812,758))) for i,title in [(6,'H21 fringe'),(8,'H35 far eye'),(9,'H44 fringe'),(1,'F07 + B08'),(3,'B07 jaw'),(13,'H21 + old F12')] for s in 'AB'],4,319,319)
dump(out/'plates.json',dict(candidate=D,inputs={n:digest(out/n) for n in ('assembly.json','audit.json','build.json','allow.json','fit.json','refs.json')},images={p.name:digest(p) for p in review.glob('*.png')}))


