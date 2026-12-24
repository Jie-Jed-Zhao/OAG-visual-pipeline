from task052_base import *
assert '--r2' not in sys.argv
first=out;out=first/'r2';out.mkdir(exist_ok=True)
package=out/'package';package.mkdir()
ref=read(first/'recovery.json')
verify(dest,ref['candidate']);load(pkg)
shutil.copyfile(first/'source.json',out/'source.json')
a=read(first/'allow.json');a.update(revision='r2',first=digest(first/'audit.json'))
dump(out/'allow.json',a)
b=read(first/'build.json')
report=dict(files={},targets=keys52,stats=b['stats'],allow=digest(out/'allow.json'),neighbours=b['neighbours'])
q=src('029');exec(q[q.index('def sha('):q.index('def rect(')])
st=o('S1:59').read().m_StreamData
with (dest/st.path).open('rb') as f:f.seek(st.offset);stream=f.read(st.size)
changes={};start=st.offset
for l,points in enumerate(ref['blocks']):
 w=max(4,2048>>l);h=max(4,1024>>l)
 for x,y in points:
  pos=start+(y*w//4+x)*16
  changes[pos]=stream[pos-st.offset:pos-st.offset+16]
 start+=w*h
def rgb(block):return Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(block,4,4),'raw','BGRA')
count=0
for k,t in zip(keys52,corrected()):
 im=get(k)[0].copy();im.paste(t,roi);dx,dy=records[k]['translation']
 for x,y in ref['blocks'][0]:
  u=x*4-dx;v=1300-y*4+dy-4
  if not (roi[0]-4<u<roi[2] and roi[1]-4<v<roi[3]):continue
  patch=im.crop((u,v,u+4,v+4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  pixels0=list(patch.getdata());weight=sum(z[3]**2 for z in pixels0)
  if not weight:continue
  avg=tuple(round(sum(z[j]*z[3]**2 for z in pixels0)/weight) for j in range(3))
  pos=st.offset+(y*512+x)*16;ori=changes[pos];options=[ori]
  for low in [1,16,56,256]:
   flat0=patch.copy();flat0.putdata([(*avg,255) if z[3]<low else (*z[:3],255) for z in pixels0])
   options.append(ori[:8]+etcpak.compress_bc3(flat0.tobytes(),4,4)[8:])
  def loss(block):
   return sum(p[3]**2*sum((p[j]-q[j])**2 for j in range(3)) for p,q in zip(pixels0,rgb(block).getdata()))
  changes[pos]=min(options,key=loss);count+=changes[pos]!=ori
assert count>0
report['refitRGB']=count
for item in report['stats']['S1:59']['mips']:item.pop('rgbMAE',None)
commit_copy(pkg/st.path,list(changes.items()))
for n,h in T.items():
 if n!=st.path:
  shutil.copyfile(pkg/n,package/n);report['files'][n]=dict(before=h,candidate=h,restored=h)
dump(out/'build.json',report)
print(count,report['files'][st.path])
log('COMPLETE r2/package，原始层 '+str(count)+' 块调整 RGB，沿用 r1 alpha，r2/build.json。','scripts/task052_audit.py --r2 和 scripts/task052_review.py --r2')
