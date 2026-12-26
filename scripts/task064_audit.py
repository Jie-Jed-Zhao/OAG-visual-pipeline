from task064_build import *
from task059_base import P,parent,prior,D,C
b=read(work/'build.json');candidate={n:r['candidate'] for n,r in b['files'].items()}
def recovery():
 init(pkg);files['R']=UnityPy.load((game/'resources.assets').read_bytes()).file;valid={}
 for t in a['groups']:
  for pos,w,h,ok,full in blocks(t):
   for i,v in enumerate(ok):
    if v:
     assert full[i]
     valid['resources.assets.resS',pos+16*i]=16
 comp=b['companion'];buf=bytearray((target/'resources.assets').read_bytes());assert sha(buf)==comp['candidate']
 delta=(work/'resources.assets.undo');assert digest(delta)==comp['undo']
 data=zlib.decompress(delta.read_bytes());assert len(data)==len(a['patch'])*16
 for i,(off,h) in enumerate(a['patch']):
  assert struct.unpack_from('<QI',data,16*i)==(off,4) and buf[off:off+4]==bytes.fromhex(h)
  buf[off:off+4]=data[16*i+12:16*i+16]
 assert sha(buf)==a['companion']==proof['companionSHA256']
 chain=[(work,F),(old,prev63.F),(prev63.old,prev.F),(prev.old,P),(parent,D),(prior,C)]
 stages=[{} for x in chain]
 for n in F:
  buf=bytearray((target/n).read_bytes());assert sha(buf)==candidate[n]
  for (folder,expect),stage0 in zip(chain,stages):
   rec=read(folder/'build.json')['files'][n];assert sha(buf)==rec['candidate']
   if 'undo' in rec:
    f=folder/(n+'.undo');assert digest(f)==rec['undo']
    data=zlib.decompress(f.read_bytes());i=end=num=0
    while i<len(data):
     off,size=struct.unpack_from('<QI',data,i);i+=12
     assert end<=off and off+size<=len(buf) and i+size<=len(data)
     if folder==work:assert valid.pop((n,off))==size and data[i:i+size]!=buf[off:off+size]
     end=off+size;buf[off:end]=data[i:i+size];i+=size;num+=1
    assert num==rec['ranges']
   stage0[n]=sha(buf);assert stage0[n]==expect[n]
  del buf
 put(work/'recovery.json',dict(candidate=candidate,companion=comp,stages=dict(zip(['063','062','059','058r3','055','CP016'],stages)),manifests=hashes([p/'build.json' for p,h in chain])))
 mark('reverse 6 x 5/5',[work/'recovery.json'],'audit.py')
def compare():
 reload64();assert scanR(a['groups'])==a['entries']
 prev=read(old/'audit.json');assert prev['candidate']==F
 baseline=prev['fingerprints'];fp={};err={}
 battle=set(read('artifacts/task050/audit.json')['sharedBattle'])
 assert len(baseline)==2612 and len(battle)==340 and battle<=baseline.keys()
 deps=read(logdir/'dependencies.json')
 assert consumers()==deps['hits'] and digestBytes(o('S1:44428').get_raw_data())==deps['consumerHash']
 baseline.update(deps['controls'])
 assert set(k for e in a['entries']['R:223'] for k in e['users'])<=baseline.keys()
 for k in order(baseline):
  if len(textures)>4:textures.clear()
  im,s,mesh=get(k);fp[k]=[pixels[k],sha(alpha(im).tobytes())]
  if k not in a['mapping']:continue
  g=json.loads(json.dumps(geo(k)))
  for label,val in a['before'][k].items():
   if label=='bbox' or label=='vertices' and k in a['meta']:continue
   assert g[label]==val,(k,label)
  if k in a['meta']:assert list(mesh.get_triangles())==triangles and len(mesh.m_Vertices)==178
  design=art(k);roi=design.getbbox()
  assert not ImageChops.subtract(alpha(design),meshmask(k)).getbbox()
  assert all(v==w or str(j) in read(logdir/'dependencies.json')['fit']['shifts'] for j,(v,w) in enumerate(zip(g['vertices'],a['before'][k]['vertices'])))
  parentIm=Image.open(old/'mage/B.png').convert('RGBA')
  local=(681,600,952,840)
  assert design.crop(local).tobytes()==parentIm.crop(local).tobytes()
  before=Image.open(work/'control.png').convert('RGBA')
  rawdiff=ImageChops.difference(before,im)
  touched=rawdiff.getbbox(alpha_only=False)
  print('scope',touched,flush=True)
  assert touched[0]>=681 and touched[1]>=600 and touched[2]<952 and touched[3]<=840
  put(logdir/'fidelity.json',dict(candidate=candidate,companion=b['companion'],bounds=touched,localMAE=ImageStat.Stat(ImageChops.difference(parentIm,im).crop(local)).mean,meshOverflow=0))
  diff=ImageChops.difference(alpha(im),alpha(design))
  err[k]=dict(alphaMAE=ImageStat.Stat(diff.crop(roi)).mean[0],severe=sum(diff.histogram()[128:]),rgbMAE=ImageStat.Stat(ImageChops.difference(im.convert('RGB'),design.convert('RGB')),alpha(design)).mean,bounds=im.getbbox())
 delta={k for k in fp if fp[k]!=baseline[k]}
 alph={k for k in fp if fp[k][1]!=baseline[k][1]}
 print('delta',len(delta),delta-a['mapping'].keys(),a['mapping'].keys()-delta,'alpha',len(alph),sorted(err.items(),key=lambda p:-p[1]['alphaMAE'])[:3],flush=True)
 put(logdir/'errors.json',err)
 assert delta==alph==a['mapping'].keys() and not delta&battle
 assert max(v['alphaMAE'] for v in err.values())<6
 put(work/'audit.json',dict(candidate=candidate,companion=b["companion"],parent=F,build=digest(work/'build.json'),allow=digest(work/'allow.json'),checked=len(fp),battle=len(battle),changedBattle=[],actual=sorted(delta),alpha=sorted(alph),mesh=a['meta'],fingerprints=fp,errors=err))
 mark('fingerprints passed',[work/'audit.json',logdir/'errors.json'],'mips.py')
if __name__=='__main__':
 assert digest(work/'allow.json')==b['allow']
 verify(target,candidate)
 if not (work/'audit.json').exists():
  init(pkg);triangles=list(get(robe)[2].get_triangles());get(robe)[0].save(work/'control.png');compare()
 if not (work/'recovery.json').exists():recovery()




