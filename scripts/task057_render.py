from task057_design import *
def savegroup(n,c):
 key=n+'-'+c;p=out/(key+'.json')
 if p.exists():
  for path,h in read(p)['files'].items():assert digest(out/path)==h
  return
 log(key+' IN PROGRESS，中断后重跑 render，已核组按摘要跳过。')
 a=layers(n,c) if c in 'AB' else design(n,c)
 files0={}
 def keep(path,im):
  storepng(out/path,im);files0[path]=digest(out/path)
 for i,im in enumerate(a):keep('layers/'+key+'-'+str(i)+'.png',im)
 for t in tints:
  im=compose(n,a,t)
  if c in 'AB':
   ref=Image.open(sample(n+'-'+('A' if c=='A' else 'C')+'-'+t))
   assert im.tobytes()==ref.tobytes()
  keep('samples/'+key+'-'+t+'.png',im)
 if c in 'CDE':
  for f,b,job in [(1,1,'Archer'),(13,9,'Shield'),(14,0,'Archer')]:
   keep('mixed/'+key+'-'+str(f)+'.png',compose(n,a,'W',f,b,job))
 bind(p,dict(files=files0,state='RENDERED'))
 log(key+' WKG RENDERED '+p.name)
if __name__=='__main__':
 assert read(rep/'baseline.json')['inputs']['Task055']==D
 init()
 for n in ns:
  for c in 'ABCDE':savegroup(n,c)
 log('30 核心和 18 混搭完成，下一步 verify 与 plates。')
