from task056_study import *
old=out
out=root/'artifacts/task057'
rep=root/'reports/task057'
ns=['MH03','MH04']
exp=read('reports/task056/experiment.json')
def log(msg):
 with (out/'resume.md').open('a',encoding='utf8') as f:print('\n',now(),msg,file=f)
def baseline():
 r=check()
 s=read('reports/task056/summary.json')
 assert all(digest(root/p)==h for p,h in s['SHA256'].items())
 assert D==exp['对照']
 for n in ns:
  for j in range(2):
   p=layerpath(n,'C',j);assert digest(p)==exp['图层'][p.name]
  for c in 'AC':
   for t in tints:
    v=exp['样本'][n+'-'+c+'-'+t];assert digest(root/v['path'])==v['sha256']
 return dict(inputs=r,material='Task056 C',history=digest(root/'reports/task056/summary.json'))
def init(folder=pkg):
 switch(folder);palette();cached.cache_clear()
def seq(n,f=7,b=0,job='Shield'):
 a=parts('M',int(n[-1]),f,b)
 if job=='Archer':
  c=rows['S1:44426']['M']
  a=a[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+a[2:]
 return a
def layers(n,c):
 ks=spec(n)[0]
 if c in 'AB':
  a=[cached(ks[i]) for i in (0,1,2,4)]
  if c=='B':
   for j in range(2):a[1+j*2]=Image.open(layerpath(n,'C',j)).resize((1300,1300),Image.Resampling.LANCZOS)
  return a
 return [Image.open(out/'layers'/f'{n}-{c}-{i}.png') for i in range(4)]
def compose(n,a,t='W',f=7,b=0,job='Shield',show='FR'):
 colors['hair']=tints[t]+(255,)
 ks=spec(n)[0];tiles=dict(zip([ks[i] for i in (0,1,2,4)],a))
 im=Image.new('RGBA',(1300,1300))
 for k,z in seq(n,f,b,job):
  if not k:continue
  if k in tiles and ('R' if k==ks[4] else 'F') not in show:continue
  im.alpha_composite(tint(tiles[k] if k in tiles else cached(k),z))
 return im
def crop(im):return im.crop((306,194,854,742))
if __name__=='__main__':
 bind(rep/'baseline.json',baseline());log('基线及 056 C 图层哈希通过。下一步分层。')
 init()
 sheet=Image.new('RGB',(4*300,600),'#405670')
 for j,n in enumerate(ns):
  a=layers(n,'B')
  for i,show in enumerate(['','R','F','FR']):
   im=crop(compose(n,a,show=show)).resize((300,300));sheet.paste(im,(300*i,300*j),im)
 storepng(out/'diagnosis.png',sheet)
 head=flat(crop(compose(n,a,show=''))).resize((726,726))
 d=ImageDraw.Draw(head,'RGBA')
 for i in range(0,242,10):
  d.line((0,i*3,726,i*3),(20,130,150,90));d.line((i*3,0,i*3,726),(20,130,150,90))
  d.text((i*3,15),str(i),'white');d.text((15,i*3),str(i),'white')
 storepng(out/'grid.png',head)
 beard=Image.new('RGB',(7*150,160),'#405670')
 for j,b in enumerate([1,2,3,4,7,8,9]):
  im=compose(n,a,f=1,b=b).crop((405,403,780,803)).resize((150,160));beard.paste(im,(j*150,0),im)
 storepng(out/'beard.png',beard)
 log('分层和坐标就绪。下一步轮廓。')
