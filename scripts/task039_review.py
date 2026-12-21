from task039_study import *
build=read(out/'build.json')
audit={}
def cells(label):
 style(0)
 data=dict(faces={g+str(i):metric(g,i) for g,i in faceset+frozen})
 data['beards']={i:[overlay(f,i,{}) for f in (1,2,3,5,6)] for i in range(1,15)}
 data['anchors']={}
 for g in 'MF':
  base,shade,ink=rows['S2:11439'][g][:3]
  clip=(625,488,681,584) if g=='M' else (625,566,662,600)
  data['anchors'][g]=dict(nose=[extent(layer(k),clip) for k in [shade,ink]],chin=extent(layer(base),(520,667,710,690)))
 for i in (3,4):data['anchors']['B'+str(i)]=extent(layer(beardid(i)),(400,440,770,740))
 audit[label]=data
 def case(g,i,h=None,b=0,box=(415,340,769,704)):return (label+f'   {g} F{i:02}'+(f'  B{b:02}' if b else ''),view(g,i,h,b,box=box))
 eyes.extend(case(g,i) for g,i in faceset)
 for b in (3,4):
  bs[b].extend(case('M',i,23,b,(477,433,729,675)) for i in (1,2,3,5,6))
 style(1)
 green.extend(case('M',i,31,3,(329,218,831,740)) for i in (1,5,3))
 for j,(g,i,h,b) in enumerate([('M',3,12,3),('M',5,1,4),('M',6,24,2),('F',2,32,0),('F',10,4,0)]):
  style(2 if j%2==0 else 0)
  scaled.append((f'{label}  {g} H{h:02} F{i:02} B{b:02}',view(g,i,h,b,box=(206,120,1006,1272))))
 style(0)
eyes=[];bs={3:[],4:[]};green=[];scaled=[]
cells('036')
def sig(im):return hashlib.sha256(im.tobytes()).hexdigest()
def locked():
 return {g+str(i):sig(view(g,i,box=(0,0,1300,1300))) for g,i in frozen+[('F',8)]}
prior=locked()
expected={k:ImageChops.offset(get(k)[0],*xy) for k,xy in build['shifts'].items()}
switch(package)
cells('039')
print(audit['039']['beards'])
sheet('final','Task036 above    /    Task039 below    /    reloaded faces',5,eyes,311,320)
sheet('field','H31   B03   /   same order as field captures   /   036 above, 039 below   /   offline',3,green,395,411)
for b in (3,4):sheet('beard'+str(b),f'B0{b}   /   H23   /   036 above, 039 below   /   reloaded',5,bs[b],301,290)
sheet('scale','Mixed outfits    /    Task036 above, Task039 below    /    offline approx.',5,scaled,320,461)
assert prior==locked()
audit['locked']=prior
for k,im in expected.items():
 actual=get(k)[0]
 score=sum(ImageChops.difference(binary(im),binary(actual)).histogram()[1:])
 print(k,score);assert score<20
 audit[k]=score
for g,i in faceset:
 key=g+str(i)
 a=audit['036']['faces'][key];b=audit['039']['faces'][key]
 assert 0<b['dy']<a['dy']
 for c in ['eye','base','hair']:
  style(0);v=view(g,i);colors[c]=(101,132,75,255)
  assert diff(v,view(g,i));style(0);assert not diff(v,view(g,i))
for k in build['slots']:
 im=get(k)[0];assert im.getbbox() and records[k]['atlas']==build['slots'][k]['atlas']
assert set(build['shifts'])=={beardid(3),beardid(4)}
audit['ui']={'source':'Human screenshots + HairDatabase + visual match. Not runtime ID tracing','beard4':'B03 S2:7448','hair12':'H31 S2:7517','face1,5,3':['F01','F05','F03']}
(out/'review.json').write_text(json.dumps(audit,indent=2))
