from task039_study import *
build=read(out/'build.json')
assert len(read(out/'combat.json')['matches'])==26
check=read(out/'review.json')
assert all(not any(check['039']['beards'][str(i)]) for i in [1,2,3,4,9])
verify(parentpkg,manifest['candidate'])
verify(package,{n:v['candidate'] for n,v in build['files'].items()})
# Independently constrain the deltas by original serialized object spans and stream spans.
def objspan(k):
 ob=o(k)
 return ob.byte_start,ob.byte_size
def texspan(t):
 st=o('S2:'+str(t)).read().m_StreamData
 return st.offset,st.size
allowed=list(build['slots'])+list(build['shifts'])+['S2:'+str(i) for i in [*build['atlas'],7012]]
regions={'sharedassets2.assets':[objspan(k) for k in allowed],
 'sharedassets2.assets.resS':[texspan(r['texture']) for r in build['atlas'].values()]}
assert all(r['neighbours']==0 for r in build['atlas'].values())
audit={}
for n,r in build['files'].items():
 raw=bytearray((package/n).read_bytes())
 if n in regions:
  delta=(package.parent/(n+'.undo')).read_bytes()
  assert hashlib.sha256(delta).hexdigest()==r['undo']
  data=zlib.decompress(delta);i=0;end=0
  while i<len(data):
   off,count=struct.unpack_from('<QI',data,i);i+=12
   assert off>=end and any(off>=x and off+count<=x+y for x,y in regions[n])
   raw[off:off+count]=data[i:i+count];i+=count;end=off+count
  assert i==len(data)
 h=hashlib.sha256(raw).hexdigest()
 assert h==r['before']==manifest['candidate'][n]
 audit[n]=h
 del raw
def fingerprint():
 protected=set(meta['dynamic'])
 for tag,nums in meta['batch'].items():
  for i in nums:protected.update(k for k in ids(*tag,i) if k)
 protected.update(k for g,i in frozen for k in faceids(g,i) if k)
 protected.update(k for g in 'MF' for k in rows['S2:11439'][g])
 protected.update(beardid(i) for i in range(1,15))
 protected-=set(build['slots'])|set(build['shifts'])
 return {k:hashlib.sha256(get(k)[0].tobytes()).hexdigest() for k in protected}
pre=fingerprint()
cases=[]
for label,p in [('036',parentpkg),('039',package)]:
 switch(p);style(0)
 for i in [4,7,9,12]:
  cases.append((f'{label}  F{i:02}   B03',view('M',i,23,3,box=(450,418,730,688))))
assert pre==fingerprint()
for i in [3,4]:
 style(0);base=view('M',1,23,i,box=(540,550,680,610))
 colors['hair']=(0,255,0,255);assert diff(base,view('M',1,23,i,box=(540,550,680,610)))
 style(0);assert not diff(base,view('M',1,23,i,box=(540,550,680,610)))
sheet('legacy','Unadapted face probes    /   B03    /    not production targets',4,cases,278,268)
(out/'audit.json').write_text(json.dumps(dict(restored=audit,protected=pre,allowed=allowed,textureSpans=regions['sharedassets2.assets.resS']),indent=2))
print('Protected:',len(pre),'restored:',len(audit))
