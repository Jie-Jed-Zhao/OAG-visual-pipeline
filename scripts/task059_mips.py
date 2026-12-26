from task059_audit import *
init(dest)
evidence={}
for t,group in a['groups'].items():
 tex=o(t).read();st=tex.m_StreamData
 def load(path):
  with (path/st.path).open('rb') as f:f.seek(st.offset);return f.read(st.size)
 before,after=load(pkg),load(dest);p=0;levels=[]
 w,h=tex.m_Width,tex.m_Height
 guard0=Image.new('L',(w,h))
 for e in a['entries'][t]:
  if not set(e['users'])&set(group):guard0.paste(255,e['rect'])
 for j in range(5):
  l=w*h;left=before[p:p+l];right=after[p:p+l]
  assert all(left[u::16]==right[u::16] for u in range(8))
  diff=ImageChops.difference(decode(left,w,h).convert('RGB'),decode(right,w,h).convert('RGB'))
  mask0=guard0.resize((w,h),Image.Resampling.BOX).point(lambda v:255 if v else 0).filter(ImageFilter.MaxFilter(3))
  assert not Image.composite(diff,Image.new('RGB',(w,h)),mask0).getbbox()
  levels.append(dict(size=[w,h],changed=bool(diff.getbbox()),guard=mask0.histogram()[255],maxDelta=diff.getextrema()))
  p+=l;w//=2;h//=2
 assert before[p:]==after[p:]
 evidence[t]=dict(levels=levels,tailBytes=len(before)-p,tailSHA256=sha(before[p:]))
bind(rep/'mips.json',dict(parent=P,candidate=F,textures=evidence))
print([sum(v['levels'][j]['changed'] for v in evidence.values()) for j in range(5)])
