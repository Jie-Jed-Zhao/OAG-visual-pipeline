from task040_shape import *
build=read(out/'build.json')
verify(package,{n:r['candidate'] for n,r in build['files'].items()})
protected=set(read(prev/'audit.json')['protected'])|set(read(prev/'build.json')['slots'])|{beardid(3)}
protected-={ink,beardid(4)}
def sig(im):return hashlib.sha256(im.tobytes()).hexdigest()
def lock():return {k:sig(get(k)[0]) for k in protected}
pre=lock()
origtiles={k:get(k)[0] for k in build['targets']}
tiles=collections.defaultdict(list)
audit={}
for l,p in [('039',before),('040',package)]:
 switch(p);style(0)
 data=audit[l]={}
 data['female']=[sig(view('F',i,box=head)) for i in F]
 data['mouth']={b:[overlay(i,b,{}) for i in M] for b in (1,2,3,4,9)}
 assert all(not any(z) for z in data['mouth'].values())
 data['eyeContact']={}
 for i in M:
  eye=binary(layer(faceids('M',i)[1])).crop((630,485,685,550))
  line=binary(layer(ink)).crop((630,485,685,550))
  data['eyeContact'][i]=[ImageChops.multiply(eye.filter(ImageFilter.MaxFilter(j)) if j>1 else eye,line).histogram()[255] for j in (1,7,13)]
 for b in [0,3,4]:
  for i in M:
   tiles['b'+str(b)].append((f'{l}    F{i:02}  B{b:02}',view('M',i,23,b,box=face)))
 for name,ff,bb in [('legacy',[4,7,9,12],[0,4,3,4]),('cp',[1,2,3,5,6],[1,2,9,1,2])]:
  for i,b in zip(ff,bb):tiles[name].append((f'{l}   F{i:02} B{b:02}',view('M',i,23,b,box=head)))
 for i,h,b,t in [(1,23,1,0),(3,31,3,1),(5,12,4,2),(6,24,4,0),(2,1,0,2)]:
  style(t);tiles['scale'].append((f'{l}   H{h:02} F{i:02} B{b:02}',view('M',i,h,b,box=(182,80,1012,1290))))
 style(0)
 for i,b in [(1,0),(3,3),(6,4)]:
  tiles['decision'].append((f'{l}   F{i:02} B{b:02}',view('M',i,23,b,box=head)))
 print(l,data['eyeContact'],flush=True)
for name,c in tiles.items():
 w,h=(388,394) if name=='decision' else (337,491) if name=='scale' else (295,300)
 sheet(name,'039 above    /    040 below     -     offline reload    /    '+name,len(c)//2,c,w,h)
assert pre==lock()
assert audit['039']['female']==audit['040']['female']
for k,t in origtiles.items():
 im=get(k)[0]
 r=ImageChops.difference(t,im).getbbox(alpha_only=False)
 print(k,r,flush=True)
 assert r and (r[0]>=635 and r[2]<=685 and r[1]>=484 and r[3]<=553 if k==ink else r[2]<=510)
 audit[k]=r
for b in (3,4):
 style(0);im=view('M',5,23,b)
 for c in ['eye','base','hair']:
  colors[c]=(102,134,75,255);assert diff(im,view('M',5,23,b))
  style(0);assert not diff(im,view('M',5,23,b))
 assert diff(im,view('M',5,23,0)) and diff(im,view('M',3,23,b))
audit['protected']=pre
(out/'review.json').write_text(json.dumps(audit,indent=2))
print(len(pre),'protected')
