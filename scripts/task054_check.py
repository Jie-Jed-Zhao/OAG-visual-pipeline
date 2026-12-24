from task054_extra import *
s=read('reports/task052/summary.json');b=read('reports/task053/stage-b.json')
assert s['selected']=='r2' and s['head']==b['head']=='c72c136809cefcd3947ee0e6ba6d3e817eba803f'
assert s['candidate']==b['before']['installed'] and s['candidate']['sharedassets1.assets.resS']=='1eac68cf2eeff3acc0ce480d20619b2780b9ffef9209fc3de19da023303db300'
verify(pkg,s['candidate']);verify(game,b['after']['installed'])
load(pkg);look();metrics={};control={}
for i in [13,14]:
 n=f'MF{i}';ks=mapping[n];w,r,f=ks
 for g in 'MF':
  assert not diff(core(g,i),op(f'{g}F{i}-A'))
 for tag in ['stubble','hair','gear']:
  control[n+tag]=diff(op(n+'-A').crop((532,486,690,529)),op(n+'-'+tag).crop((532,486,690,529)))
 for c in 'ABCDELRUX':
  d=read(rep/f'{i}-{c}.json');assert all(digest(out/p)==v for p,v in d['files'].items())
  t=tiles54(i,c)
  for g in 'MF':
   z=op(f'{g}F{i}-{c}');a=op(f'{g}F{i}-A')
   assert not diff(z,compose(g,i,{} if g=='F' and c=='X' else t))
   delta=ImageChops.difference(alpha(a),alpha(z))
   if g=='F' and c=='L':
    count=sum(delta.histogram()[1:])
    assert delta.getextrema()==(0,1) and count=={13:12,14:6}[i]
    d['rejectedFemaleAlphaDelta']=[delta.getbbox(),count,1]
   else:assert not delta.getbbox()
   if c=='R':assert not diff(z.crop((0,0,630,1300)),a.crop((0,0,630,1300)))
   if g=='F' and c=='X':assert not diff(z,a)
  eye=alpha(t[w]);ink=alpha(t[f]);nose=alpha(cached('S1:2423'))
  roi=(645,510,678,544)
  d['overlap']={str(v):sum(min(max(x,y),z)>=v for x,y,z in zip(*(im.crop(roi).tobytes() for im in [eye,ink,nose]))) for v in (64,128,192)}
  pts0=d['marks'][0];(x,y),(u,v)=[m['center'] for m in pts0]
  d['dx']=round(u-x,2);d['angleDegrees']=round(math.degrees(math.atan2(v-y,u-x)),2)
  d['irisAreaRatio']=[round(z['area']/a['area'],3) for a,z in zip(*d['marks'])]
  if c in 'AERX':
   for job in ['Shield','Archer','Rogue']:
    p=out/f'{job}{i}-{c}.png';d['files'][p.name]=digest(p)
    if job=='Rogue' and c=='X':assert not diff(op(f'{job}{i}-A'),op(f'{job}{i}-X'))
  metrics[f'{i}-{c}']=d
  print(i,c,d['overlap'],d['dx'],d['angleDegrees'],d['irisAreaRatio'],flush=True)
print(control)
put(rep/'experiment.json',dict(conditions=metrics,controls=control,params=['P near/far dx,dy','G near/far delta a,h,s,lid thickness,wing extension','I near/far dx,dy,optional delta horizontal radius'],crop=[532,486,690,529],overlapROI=roi,scale=1300,source='Task052 r2 BC3 mip0',femaleFixed='X',core=20))
note('task054_check.py 逐图复合及差分复核通过，experiment.json。下一步写 docs/task054.md 和 summary.json。')

