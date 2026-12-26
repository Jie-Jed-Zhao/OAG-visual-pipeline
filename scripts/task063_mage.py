from task063_base import *
robe=costume[0]
def hidden():return list(hair.values())
def measure():
 cp13=root/'artifacts/task040/package'
 refs=read('reports/checkpoint013/evidence.json')['jointSHA256']
 assert read('reports/task044/summary.json')['slots']==costume
 verify(cp13,refs)
 init(cp13)
 prevcoat=cached(robe);oldskin={}
 for k in costume[2:]:get(k);oldskin[k]=pixels[k]
 init(pkg);coat=cached(robe)
 for k in costume[2:]:get(k);assert pixels[k]==oldskin[k]
 roi=(194,585,836,902)
 diff=ImageChops.difference(alpha(coat),alpha(prevcoat)).crop(roi)
 test=pic(job='Mage');assert test.tobytes()==portrait('FH36',white,7,0,'Mage').tobytes()
 d=dict(source=refs,slot=costume,skin=oldskin,shoulderROI=roi,alphaDifferent=sum(diff.histogram()[1:]),largeDelta=sum(diff.histogram()[128:]),sameAssembly=True)
 print(d)
 put(mage/'history.json',d)
 grid('shoulder',[('current',pic(job='Mage',hide=hidden()).crop((160,530,880,1250))),('CP013',pic(job='Mage',hide=hidden(),replace={robe:prevcoat}).crop((160,530,880,1250)))],720,2)
 grid('robe',[('R3001',coat.crop((160,530,880,1250)))],720,1)
if __name__=='__main__' and 'probe' in sys.argv:measure()
def alternatives():
 # Reference coordinates are native 1300px. Keep staff, neck, torso clasp and skin fixed.
 orig0=cached(robe)
 def make(mode):
  def sample(x,y):
   def bell(cx,cy,w,h):return max(0,1-((x-cx)/w)**2-((y-cy)/h)**2)**2
   def gate(v):
    v=min(1,max(0,v));return v*v*(3-2*v)
   far=bell(795,716,144,125)*gate((x-680)/55)
   tip=bell(794,687,93,81)
   near=bell(373,795,135,99)*gate((x-276)/44)*gate((475-x)/42)
   dx=far*(18 if mode=='B' else 34)
   dy=tip*(6 if mode=='B' else 10)
   if mode=='C':
    dy-=near*15
    dx-=near*5
   return x-dx,y-dy
  m=[]
  for l,r in [(272,488),(656,952)]:
   for y in range(568,904,4):
    for x in range(l,r,4):
     m.append(((x,y,x+4,y+4),sum((sample(i,j) for i,j in [(x,y),(x,y+4),(x+4,y+4),(x+4,y)]),())))
  layer=orig0.transform(orig0.size,Image.Transform.MESH,m,Image.Resampling.BICUBIC)
  result=orig0.copy()
  for l,r in [(272,488),(656,952)]:
   result.paste(layer.crop((l,568,r,904)),(l,568))
  return result
 return {'A':orig0,'B':make('B'),'C':make('C')}

