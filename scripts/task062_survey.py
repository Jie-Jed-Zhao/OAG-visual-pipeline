from task062_base import *
init(pkg)
db=read(rep/'highlights.json')['inventory']
groups=read(rep/'summary.json')['glowGroups'];print(groups)
im=Image.new('RGB',(1200,1120),'#465974');dr=ImageDraw.Draw(im)
cnt=0;rates={}
for n,row in db.items():
 assert row['layers']==keys(n)
 h=row['independent']
 if not h:continue
 k=keys(n)['H'];t=get(k)[0];a0=alpha(t)
 assert a0.getextrema()[1]==h['alphaMax'] and records[k]['name']==h['name']
 if n=='FH44' or h['alphaMax']<=100:continue
 img=render(prep(n)).crop((70,60,650,640)).resize((164,164))
 x=cnt%7*170;y=cnt//7*185;im.paste(img,(x,y),img);dr.text((x,y+158),n,'white')
 rates[n]=dict(mean=round(sum(a0.histogram()[160:])/sum(a0.histogram()[1:]),3),area=sum(a0.histogram()[160:]),box=a0.getbbox(),id=k)
 cnt+=1
im.save(work/'survey.png')
put(logdir/'survey.json',rates)
for n in [*sel,*joins]:
 for s,k in keys(n).items():
  if not k or (n not in sel and s!='F'):continue
  v=geo(k);print(n,s,k,v['bbox'],len(v['vertices']),v['rect'])
n='FH36';r=Image.open(O/n/'DR.png');orig=gather()
vis=ImageOps.invert(alpha(compose(n,replace={'F':Image.open(O/n/'DF.png')},omit='R')))
roi=(383,464,495,580)
def amount(x):return round(ImageStat.Stat(ImageChops.multiply(x,vis).crop(roi)).sum[0]/255)
z=dict(roi=roi,rear=amount(alpha(orig)),withUnderlay=amount(alpha(r)),underlayOnly=amount(ImageChops.subtract(alpha(r),alpha(orig))))
print(z);put(logdir/'jaw.json',z)
import task060_study as st
st.out=work
sheet([(s,compose(n,white,replace={'R':v})) for s,v in [('D',r),('raw',orig),('none',Image.new('RGBA',r.size))]],360,3,'jaw',True)
mark('survey',[logdir/'survey.json',logdir/'jaw.json',work/'survey.png',work/'jaw.png'],'plan.py')
