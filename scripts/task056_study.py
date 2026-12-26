from task056_base import *
import inspect
primary={'MH03':[[1,3,4],[1,3,5]],'MH04':[[1,3,4,6],[1,3,5]],'MH08':[[1,3,5,7,9,10],[0]],'FH05':[[0,2,4,6],[]],'FH08':[[1,3,5,7],[]],'FH29':[[0,2,4,5,7,9],[0,2,4]]}
# Broad reflected segments on selected sweeps. Guide indices are zero-based.
def treatment(leaf,j,pts,mode,main,back):
 strong=j in main
 if mode=='E':
  # Same hierarchy throughout, quieter rear and partial secondary sweeps.
  if not strong:
   if not back:leaf(pts,.18,.80,3.0,0,'#807aa037')
   return
  leaf(pts,.07,.97,5.6,0,'#79749c36' if back else '#79749c58')
  leaf(pts,.36,.98,1.35,1.8,'#675f8930' if back else '#675f894d')
  if not back and main.index(j)%2==0:leaf(pts,.39,.88,.52,3.2,'#483f6761')
  t=.22+.045*(main.index(j)%3)
  leaf(pts,t-.12,t+.38,3.2,-4,'#fffef66c' if back else '#fffef697')
  if not back and main.index(j)%2==0:leaf(pts,t+.08,t+.23,1.8,-5,'#fffdf5bb')
  return
 if mode=='B' and not strong:return
 leaf(pts,.04,1,4.5,0,'#79749c80')
 leaf(pts,.22,1,1.6,1,'#746d9580')
 leaf(pts,.09,.98,.45,3,'#352f5197')
 if mode=='D':
  if strong:
   leaf(pts,.12,.67,3.9,-3.7,'#fffef69c')
   leaf(pts,.31,.49,3.2,-5,'#fffdf5c4')
  return
 t=.35+.03*(j%4)
 leaf(pts,.08,.76,1.5,-3,'#fffef6ba')
 leaf(pts,t,t+.14,2.2,-4,'#fffdf5de')
 leaf(pts,t+.03,t+.105,.72,-7,'#ffffffd9')
s=inspect.getsource(pen.hair)
exec(s[:s.index('  z=.5')].replace('def hair(im,key,back=False):','def draw(im,paths,back,mode,main):').replace('locks[key]','paths')+'  treatment(leaf,j,pts,mode,main,back)\n'+s[s.index(' paint=paint.resize'):])
def storepng(p,im):
 p.parent.mkdir(exist_ok=True)
 if p.exists():assert Image.open(p).tobytes()==im.tobytes(),p
 else:
  with p.open('xb') as f:im.save(f,'PNG')
def spec(n):
 g=n[0];i=int(n[2:]);return ids(g,'H',i),flow.get(g+str(i),flow.get(str(i)))
def layerpath(n,c,j):return out/'layers'/f'{n}-{c}-{j}.png'
def sample(key):return out/'samples'/(key+'.png')
def make_layers(modes):
 for n in names:
  ks,paths=spec(n)
  for j,k in enumerate(ks[1::3]):
   if not k:continue
   missing=[c for c in modes if not layerpath(n,c,j).exists()]
   if not missing:continue
   switch(cp);im=get(k)[0];main=primary[n][j]
   a=draw(im,paths[j],j,'A',main)
   assert a.tobytes()==Image.open(prior/idfile(k)).tobytes()
   switch(pkg);actual=get(k)[0];box=actual.getbbox()
   for c in missing:
    if c=='C':v=Image.blend(draw(im,[],j,'A',[]),a,.4)
    else:v=draw(im,paths[j],j,c,main)
    if k=='S1:2287':
     v=ImageChops.offset(v,0,-8)
     refim=ImageChops.offset(a,0,-8)
    else:refim=a
    assert alpha(refim).tobytes()==alpha(actual).tobytes()
    old=refim.crop(box).convert('RGB');new=v.crop(box).convert('RGB');base=actual.crop(box).convert('RGB')
    add=ImageChops.subtract(new,old);sub=ImageChops.subtract(old,new)
    result=actual.copy();result.paste(ImageChops.subtract(ImageChops.add(base,add),sub),box);result.putalpha(alpha(actual))
    storepng(layerpath(n,c,j),result)
  log(n+' '+modes+' 图层就绪')
@lru_cache(36)
def cached(k):
 if len(textures)>4:textures.clear()
 return get(k)[0].resize((1300,1300),Image.Resampling.LANCZOS)
def render(modes):
 switch(pkg);palette();cached.cache_clear()
 bind(out/'controls.json',dict(tints=tints,palette=colors,face=7,primary=primary,paths={n:spec(n) for n in names}))
 for n in names:
  ks,_=spec(n);seq=parts(n[0],int(n[2:]),7,0)
  for c in modes:
   key=n+'-'+c;rec=out/(key+'.json')
   if rec.exists():
    for p,h in read(rec).items():assert digest(out/p)==h
    continue
   tiles={};files0=[]
   if c!='A':
    for j,k in enumerate(ks[1::3]):
     if not k:continue
     p=layerpath(n,c,j);files0.append(p)
     t=Image.open(p).resize((1300,1300),Image.Resampling.LANCZOS)
     assert alpha(t).tobytes()==alpha(cached(k)).tobytes()
     tiles[k]=t
   for code,rgb0 in tints.items():
    colors['hair']=rgb0+(255,)
    im=Image.new('RGBA',(1300,1300))
    for k,role0 in seq:
     if k:im.alpha_composite(tint(tiles[k] if k in tiles else cached(k),role0))
    p=sample(key+'-'+code);storepng(p,im);files0.append(p)
   bind(rec,{p.relative_to(out).as_posix():digest(p) for p in files0})
   log(key+' W K G RENDERED，摘要 '+rec.name)
if __name__=='__main__':
 assert read(rep/'baseline.json')['Task055']==D
 modes=sys.argv[1]
 log(modes+' IN PROGRESS。中断后重跑同一参数，按分组摘要跳过。')
 make_layers(modes.replace('A',''));render(modes)
 log(modes+' 已完成。下一步目检。')

