from task063_base import *
import re
# Compact inverse field in 360 reference frame. Pin the eye, jaw and braid.
def turn(im,strength):
 def sample(x,y):
  u=(x*1300/im.width-210)/2;v=(y*1300/im.width-110)/2
  def smooth(t):
   t=min(1,max(0,t));return t*t*(3-2*t)
  crown=4.2*math.exp(-((v-124)/33)**2)*smooth((u-208)/38)
  shaft=5*math.exp(-((v-182)/64)**2)*smooth((u-240)/24)
  tip=smooth((u-260)/18)*smooth((v-128)/67)
  support=smooth((v-91)/20)*smooth((259-v)/43)*smooth((u-208)/24)*strength
  p=2*im.width/1300*support
  return x+p*(crown+shaft+12*tip),y-p*(1.8*math.exp(-((v-112)/24)**2)+4*tip)
 mesh=[]
 for y in range(220,510,4):
  for x in range(488,664,4):
   mesh.append(((x,y,x+4,y+4),sum((sample(i,j) for i,j in [(x,y),(x,y+4),(x+4,y+4),(x+4,y)]),())))
 warped=im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
 z=im.copy();z.paste(warped.crop((488,220,664,512)),(488,220))
 return z
def modified(gain):return {hair[s]:turn(get(hair[s])[0],gain) for s in 'FH'}
def full(d):return {k:v.resize((1300,1300),Image.Resampling.LANCZOS) for k,v in d.items()}
def probe():
 import task060_study as st
 st.out=work
 opts=[{},full(modified(.75)),full(modified(1.12))]
 st.sheet([(str(j),pic(col=c,replace=d).crop(region)) for c,region in [(white,box),(dark,(595,280,945,630)),(white,(595,280,945,630))] for j,d in enumerate(opts)],324,3,'trial')
 grid('mage0',[('short',pic('FH13',job='Mage').crop((120,450,920,1250))),('hidden',pic(job='Mage',hide=list(hair.values())).crop((120,450,920,1250)))],520,2)
def produce(gain):
 mapping={hair[s]:['FH36',s,'local far-side turn' if s=='F' else 'registered glow'] for s in 'FH'}
 groups=collections.defaultdict(list);before={};fit={};design={}
 import task062_art as tools62
 for k,im in modified(gain).items():
  g=before[k]=geo(k);assert g['size']==(1024,1024)
  assert [n for n in inventory if k in keys(n).values()]==['FH36']
  groups['S2:'+str(g['texture'])].append(k)
  tools62.a['before'][k]=g;tools62.a['mapping'][k]=mapping[k]
  raw=tools62.inspect(k,im)
  orig,s,mesh=get(k);mask=Image.new('L',im.size)
  vs=[(x*s.m_PixelsToUnits+512,y*s.m_PixelsToUnits+512) for x,y,z in mesh.m_Vertices]
  for group in mesh.get_triangles():
   for tri in group:ImageDraw.Draw(mask).polygon([vs[i] for i in tri],255)
  mask=ImageOps.flip(mask)
  print('clip',ImageChops.subtract(alpha(im),mask).getbbox())
  im.putalpha(ImageChops.darker(alpha(im),mask))
  q=fit[k]=tools62.inspect(k,im);q['beforeClip']=raw;print(k,q)
  assert not q['rect'][0] and not q['mesh'][1]
  path0=work/idfile(k);im.save(path0);design[k]=digest(path0)
 entries=scan(groups)
 for t,items in entries.items():
  for k in groups[t]:
   assert sum(e['users']==[k] for e in items)==1
   assert not any(overlap(before[k]['rect'],e['rect']) for e in items if k not in e['users'])
 expected={k:inventory['FH36']['row'] for k in mapping};hits=collections.defaultdict(list)
 q=src('059_consumers')
 exec(q[q.index('for index,f'):q.index('extra=')].replace('k in keys','k in expected'),globals(),locals())
 assert all([item[0] for item in hits[k]]==[expected[k]] for k in mapping)
 put(logdir/'fit.json',fit)
 put(work/'allow.json',dict(parent=F,mapping=mapping,groups=groups,before=before,entries=entries,consumers=hits,design=design,gain=gain,slots={},meta=[],rgb=[],levels=list(range(5)),colorCorrection=digest(here/'task058_color.py'),source=digest(Path(__file__)),fit=digest(logdir/'fit.json')))
 mark('FH36 native art + preflight',[work/'allow.json',logdir/'fit.json',*[work/idfile(k) for k in mapping]],'build.py')
if __name__=='__main__':
 init(pkg)
 if 'probe' in sys.argv:probe()
 else:produce(.85)
