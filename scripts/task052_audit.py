from task052_base import *
b=read(out/'build.json');a=read(out/'allow.json')
D={n:r['candidate'] for n,r in b['files'].items()}
assert a['parent']==T and b['allow']==digest(out/'allow.json') and a['source']==digest(out/'source.json')
assert set(a['rects'])==set(keys52) and [n for n in D if D[n]!=T[n]]==['sharedassets1.assets.resS']
load(pkg);tex=o('S1:59').read();st=tex.m_StreamData
assert st.path=='sharedassets1.assets.resS' and tex.m_TextureFormat==12
levels=[];pos=st.offset
for l in range(tex.m_MipCount):
 w,h=max(4,tex.m_Width>>l),max(4,tex.m_Height>>l)
 levels.append((pos,pos+w*h,w//4));pos+=w*h
assert pos==st.offset+st.size
# Compute permitted compression blocks independently from old and new nontransparent pixels.
blocks=[set() for _ in levels]
for k,t in zip(keys52,corrected()):
 old=get(k)[0].crop(roi);x,y=records[k]['translation']
 for j,v in enumerate(ImageChops.lighter(alpha(old),alpha(t)).tobytes()):
  if not v:continue
  X=x+roi[0]+j%t.width;Y=y+1299-roi[1]-j//t.width
  for l in range(5):blocks[l].add((X>>(l+2),Y>>(l+2)))
prior50=read(pkg.parent/'audit.json');prev=read(pkg.parent/'build.json')
assert prior50['candidate']==T and prior50['build']==digest(pkg.parent/'build.json')
restored={};chain={};changed=[[] for _ in levels]
for n,r in b['files'].items():
 buf=bytearray((dest/n).read_bytes())
 for folder,entry,target,res in [(out,r,T,restored),(pkg.parent,prev['files'][n],P,chain)]:
  assert hashlib.sha256(buf).hexdigest()==entry['candidate']
  if 'undo' in entry:
   p=folder/(n+'.undo');assert digest(p)==entry['undo']
   raw=zlib.decompress(p.read_bytes());i=end=0
   while i<len(raw):
    off,num=struct.unpack_from('<QI',raw,i);i+=12
    assert end<=off<off+num<=len(buf) and i+num<=len(raw)
    end=off+num
    if folder==out:
     assert n==st.path and num==16 and raw[i:i+16]!=buf[off:end]
     l,=[j for j,(lo,hi,w) in enumerate(levels) if lo<=off and end<=hi]
     lo,hi,w=levels[l];assert (off-lo)%16==0
     y,x=divmod((off-lo)//16,w);assert (x,y) in blocks[l]
     changed[l].append((x,y))
    buf[off:end]=raw[i:i+num];i+=num
  res[n]=hashlib.sha256(buf).hexdigest()
  assert res[n]==target[n]==entry['before']==entry['restored']
 del buf
assert list(map(len,changed[:5]))==[v['blocks'] for v in b['stats']['S1:59']['mips']]
atlas=o('S1:43872').read()
used=[o(k).read().m_RenderDataKey for k in keys52]
for key,rd in atlas.m_RenderDataMap:
 if key in used:continue
 r=rd.textureRect
 for l,pts in enumerate(changed):
  step=4<<l
  assert all((x+1)*step<=r.x or x*step>=r.x+r.width or (y+1)*step<=r.y or y*step>=r.y+r.height for x,y in pts)
record(out/'recovery.json',dict(candidate=D,r1=restored,CP015=chain,blocks=changed,build=digest(out/'build.json')))
log('VERIFIED recovery.json，r1、CP015 各 5/5。块坐标和邻项矩形通过。IN PROGRESS 解码差分。','若无 audit.json 则 scripts/task052_audit.py')
keys=set(prior50['fingerprints'])|set(head['M']+head['F'])|set(b['neighbours'])
assert set(prior50['actual'])==allowed and 'S2:1855' in allowed
def scan(path):
 load(path);fp={};samples={}
 for k in sorted(keys,key=lambda k:inv['sprites'].get(k,[0,0,k])[2]):
  if len(textures)>4:textures.clear()
  im=get(k)[0];fp[k]=[pixels[k],hashlib.sha256(alpha(im).tobytes()).hexdigest()]
  if k in keys52:samples[k]=im
 print(path.parent.name,len(fp),flush=True)
 return fp,samples
p0,_=scan(parent);p1,old=scan(pkg);p2,new=scan(dest)
assert all(p1[k]==h for k,h in prior50['fingerprints'].items())
def changes(x,y):return {k for k in keys if x[k]!=y[k]}
assert changes(p0,p1)==allowed and changes(p1,p2)==set(keys52) and changes(p0,p2)==allowed|set(keys52)
diffs={}
for k,t in zip(keys52,corrected()):
 box=ImageChops.difference(old[k],new[k]).getbbox(alpha_only=False)
 assert roi[0]<=box[0]<box[2]<=roi[2] and roi[1]<=box[1]<box[3]<=roi[3]
 tile=new[k].crop(roi)
 err=ImageChops.difference(alpha(tile),alpha(t))
 diffs[k]=dict(box=box,alphaMAE=ImageStat.Stat(err).mean[0],alphaMax=err.getextrema()[1],extent=extent(tile,(0,0,*tile.size)))
 assert err.getextrema()[1]<45
 save(tile,out/('decoded-'+idfile(k)))
assert not set(prior50['sharedBattle'])&changes(p1,p2)
dump(out/'audit.json',dict(candidate=D,checked=len(keys),increment=sorted(changes(p1,p2)),cumulative=sorted(changes(p0,p2)),battle=len(prior50['sharedBattle']),recovery=digest(out/'recovery.json'),prior=digest(pkg.parent/'audit.json'),diffs=diffs,fingerprints=p2))
log('VERIFIED audit.json，增量 2，累计 44，MB09 与战斗未变。','检查 review 和 tests.log，运行 scripts/task052_summary.py')
