from task048_base import *
b=read(out/'build.json');a=read(out/'allow.json');pkg=out/'package'
D={n:r['candidate'] for n,r in b['files'].items()}
verify(pkg,D);verify(parent,P);verify(cp,C)
assert digest(out/'allow.json')==b['allow'] and a['mapping']==mapping and a['parent']==P
assert all(digest(study/'paint'/idfile(k))==h for k,h in a['design'].items())
load(parent)
meta=set(a['faces'])|{k[:3]+str(v0['atlas']) for k,v0 in b['slots'].items()}
regions={(k[:2],o(k).byte_start):o(k).byte_size for k in meta}
tex={'S2:101'}|{k[:3]+str(b['atlas'][str(x['atlas'])]['texture']) for k,x in b['slots'].items()}
spans={}
for k in tex:
 st=o(k).read().m_StreamData;spans[k]=st.path,st.offset,st.offset+st.size
assert len(tex)==6 and len(meta)==29
def restore():
 restored={};chain={};ranges=collections.Counter();prev=read(v/'build.json')
 for n,r in b['files'].items():
  buf=bytearray((pkg/n).read_bytes())
  for folder,entry,target,record in [(out,r,P,restored),(v,prev['files'][n],C,chain)]:
   assert hashlib.sha256(buf).hexdigest()==entry['candidate']
   if 'undo' in entry:
    path=folder/(n+'.undo');assert digest(path)==entry['undo']
    raw=zlib.decompress(path.read_bytes());pos=end=0
    while pos<len(raw):
     off,num=struct.unpack_from('<QI',raw,pos);pos+=12
     assert end<=off<off+num<=len(buf) and pos+num<=len(raw)
     end=off+num
     if folder==out:
      if n.endswith('.assets'):
       assert regions['S'+n[12],off]==num
       ranges[n]+=1
      else:
       k,=[k for k,(file,l,h) in spans.items() if file==n and l<=off and end<=h]
       if k=='S2:101':assert num==16 and (off-spans[k][1])%16==0 and raw[pos:pos+num]!=buf[off:end]
       ranges[k]+=1
     buf[off:end]=raw[pos:pos+num];pos+=num
   record[n]=hashlib.sha256(buf).hexdigest()
   assert record[n]==target[n]==entry['before']==entry['restored']
  del buf
 assert ranges['S2:101']==sum(x['blocks'] for x in b['stats']['S2:101']['mips'])
 return dict(parent=restored,checkpoint=chain,ranges=ranges)
recovery=restore()
prior=read(v/'audit.json');faces=set(a['faces'])
assert set(prior['actual'])>=allowed
def scan(path,keys):
 load(path);res={}
 for k in sorted(keys,key=lambda k:inv['sprites'].get(k,[0,0,k])[2]):
  if len(textures)>4:textures.clear()
  im,sp,m=get(k)
  res[k]=[pixels[k],hashlib.sha256(alpha(im).tobytes()).hexdigest()]
  if path==pkg and k in faces:
   assert len(list(m.get_triangles())[0])==2
   target=Image.open(study/'paint'/idfile(k))
   assert all(abs(x-y)<=2 for x,y in zip(im.getbbox(),target.getbbox())),k
   assert ImageStat.Stat(ImageChops.difference(alpha(im),alpha(target)).crop(target.getbbox())).mean[0]<8
 return res
keys=set(prior['fingerprints'])
# All sprites addressing the affected textures, including unindexed neighbours.
import task048_base as base
q=src('047_audit');exec(q[q.index("for idx in ('S1','S2')"):q.index('assert expected &')].replace('texturesUsed','tex').replace('atlas_cache','base.atlas_cache'))
cov=read('reports/task047/coverage.json')['inventory']
shared=set()
for n,row in cov.items():
 if row['selected'] or n=='FH5':
  shared.update(row['battle']);keys.update(row['static'])
keys.update(shared)
assert not shared&allowed and 'S2:1054' in shared
before=scan(parent,keys)
assert all(before[k]==f for k,f in prior['fingerprints'].items())
after=scan(pkg,keys)
inc={k for k in keys if before[k]!=after[k]}
assert inc<=allowed and all(set(ks)&inc for ks in mapping.values()),inc-allowed
# CP014 against final, using freshly decoded sprites at both ends.
origin=scan(cp,keys)
total={k for k in keys if origin[k]!=after[k]}
assert total==set(prior['actual']),total^set(prior['actual'])
locks=read('artifacts/task040/review.json')['protected']
for k,h in locks.items():
 if k not in allowed:assert after[k][0]==h
geo={}
for path in [parent,pkg]:
 load(path)
 geo[str(path)]={k:digest0 for k in meta if (digest0:=hashlib.sha256(o(k).get_raw_data()).hexdigest())}
changedObj=sorted(k for k in meta if geo[str(parent)][k]!=geo[str(pkg)][k])
result=dict(candidate=D,parent=P,build=digest(out/'build.json'),allow=digest(out/'allow.json'),recovery=recovery,checked=len(keys),actual=sorted(inc),unchanged=sorted(allowed-inc),cumulative=sorted(total),sharedBattle=sorted(shared),objects=changedObj,geometry=geo,protected=len(locks.keys()-allowed),fingerprints=after)
dump(out/'audit.json',result)
print(len(keys),len(inc),len(total),len(changedObj),allowed-inc)
resume('独立审核通过',f'增量 {len(inc)}/26，累计 {len(total)}，{len(keys)} 个 Sprite 比对。两级逆差分各 5/5。见 audit.json。','完成审阅图、历史测试、安装复核及中文报告')
