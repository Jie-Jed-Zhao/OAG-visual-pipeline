from task058_audit import *
init(dest)
def stream(folder,st):
 with (folder/st.path).open('rb') as f:f.seek(st.offset);return f.read(st.size)
results={}
for t,items in a['entries'].items():
 tex=o(t).read();st=tex.m_StreamData
 raw=stream(dest,st);old=stream(pkg,st);r2=stream(work/'r2/package',st)
 assert raw[0::16]==r2[0::16]
 counts=[];off=0
 for lev in range(5):
  w=tex.m_Width>>lev;h=tex.m_Height>>lev
  pre=old[off:off+w*h];post=raw[off:off+w*h];scale=2**lev
  diff0=ImageChops.difference(decode(pre,w,h),decode(post,w,h))
  for item in items:
   if set(item['users'])&a['mapping'].keys():continue
   x,y,X,Y=item['rect']
   assert not diff0.crop((max(0,x//scale-1),max(0,y//scale-1),min(w,math.ceil(X/scale)+1),min(h,math.ceil(Y/scale)+1))).getbbox(alpha_only=False),(t,lev,item)
  count=sum(pre[i:i+16]!=post[i:i+16] for i in range(0,len(pre),16))
  rec=b['textures'][t][lev];assert count==rec['rgb']+rec['bc3']
  counts.append(count);off+=w*h
 assert old[off:]==raw[off:]
 assert all(raw[j::16]==r2[j::16] for j in range(8))
 results[t]=counts
def chroma(folder):
 init(folder)
 values={}
 for k in ['S1:1779','S2:1306','S2:2029']:
  im=get(k)[0]
  values[k]=sum(1 for r,g,b,v in im.crop(im.getbbox()).get_flattened_data() if v>64 and (r>b+20 or b>r+65))
 return values
oldcolor=chroma(work/'r2/package');newcolor=chroma(dest)
print(results,oldcolor,newcolor)
assert sum(newcolor.values())<sum(oldcolor.values())
cast=alpha(get('S2:1364')[0]);assert cast.crop((558,0,1024,1024)).getextrema()[1]==0
bind(out/'mips.json',dict(candidate=F,levels=results,priorOutliers=oldcolor,finalOutliers=newcolor,cast=cast.getbbox()))
log('五纹理逐级解码邻项及下一像素保护检查通过，远端原样。')
