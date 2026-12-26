from task064_audit import *
init(pkg);evidence={}
for t,group in a['groups'].items():
 tex=o(t).read();st=tex.m_StreamData
 def load(p):
  with (p/st.path).open('rb') as f:f.seek(st.offset);return f.read(st.size)
 before,after=load(pkg),load(target);p=0;levels=[]
 active,full,neighbor=regions(t)
 for j,(pos,w,h,ok,_) in enumerate(blocks(t)):
  assert p==pos-st.offset
  l=w*h;left=before[p:p+l];right=after[p:p+l];x=decode(left,w,h);y=decode(right,w,h)
  if j==0:base=y
  mask=neighbor.resize((w,h),Image.Resampling.BOX).point(lambda v:255 if v else 0).filter(ImageFilter.MaxFilter(3))
  dif=ImageChops.difference(x,y)
  assert not Image.composite(dif,Image.new('RGBA',(w,h)),mask).getbbox(alpha_only=False)
  desired=base.resize((w,h),Image.Resampling.BOX)
  scope=active.resize((w,h),Image.Resampling.BOX)
  dev=ImageChops.difference(alpha(desired),alpha(y))
  levels.append(dict(size=[w,h],changed=left!=right,guard=mask.histogram()[255],neighborDelta=0,alphaMAE=ImageStat.Stat(dev,scope).mean[0],maxAlpha=ImageChops.multiply(dev,scope).getextrema()[1]))
  p+=l
 assert before[p:]==after[p:]
 evidence[t]=dict(levels=levels,tailBytes=len(before)-p,tailSHA256=sha(before[p:]))
put(logdir/'mips.json',dict(parent=F,candidate=candidate,textures=evidence))
print([(sum(v['levels'][j]['changed'] for v in evidence.values()),max((v['levels'][j]['alphaMAE'],k) for k,v in evidence.items())) for j in range(5)])
mark('mip guards verified',[logdir/'mips.json'],'review.py')




