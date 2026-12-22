"""Probe layer overlap and response of native tint controls on the finished package."""
import task044_render as r
if __name__=='__main__':
 r.init()
 from task044_render import *
 dest=out/'v1';sig=read(dest/'audit.json')['candidate'];verify(dest/'package',sig)
 checks=[]
 for j,s in enumerate(cases):
  switch(cp);old=still(s)
  switch(dest/'package');new=still(s)
  assert not diff(alpha(old),alpha(new))
  h,f=style(s);c=mage['F'];layers=parts('F',h,f)
  seq=layers[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+layers[4:]
  assert not diff(new,static(seq))
  front=alpha(static(seq[4:]));back=alpha(static(seq[:1]));cloth=alpha(get(c[0])[0])
  def overlap(u,v):return sum(ImageChops.multiply(u,v).histogram()[128:])
  changed=ImageChops.difference(old.convert('RGB'),new.convert('RGB')).convert('L').point(lambda x:255 if x else 0)
  assert not ImageChops.multiply(front.point(lambda x:255 if x==255 else 0),changed).getbbox()
  probes={}
  for key in ('base','shade','hair','eye'):
   prev=colors[key];colors[key]=(120,64,213,255)
   probes[key]=diff(new,static(seq));colors[key]=prev
   assert probes[key]
  checks.append(dict(combo=[h,f],backCovered=overlap(back,cloth),headOverCloth=overlap(front,cloth),tints=probes))
 print(checks)
 dump(dest/'fit.json',dict(candidate=sig,results=checks))
