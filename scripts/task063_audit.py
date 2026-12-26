from task063_build import *
from task059_base import P,parent,prior,D,C
b=read(work/'build.json');candidate={n:r['candidate'] for n,r in b['files'].items()}
def recovery():
 init(pkg);valid={}
 for t in a['groups']:
  for pos,w,h,ok,full in blocks(t):
   for i,v in enumerate(ok):
    if v:
     assert full[i]
     valid['sharedassets2.assets.resS',pos+16*i]=16
 for k in a['meta']:
  obj=o(k);valid['sharedassets2.assets',obj.byte_start]=obj.byte_size
 chain=[(work,F),(old,prev.F),(prev.old,P),(parent,D),(prior,C)]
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
 put(work/'recovery.json',dict(candidate=candidate,stages=dict(zip(['062','059','058r3','055','CP016'],stages)),manifests=hashes([p/'build.json' for p,h in chain])))
 mark('reverse 5 x 5/5',[work/'recovery.json'],'audit.py')
def compare():
 init(target);assert scan(a['groups'])==a['entries']
 prev=read(old/'audit.json');assert prev['candidate']==F
 baseline=prev['fingerprints'];fp={};err={}
 battle=set(read('artifacts/task050/audit.json')['sharedBattle'])
 assert len(baseline)==2612 and len(battle)==340 and battle<=baseline.keys()
 for k in order(baseline):
  if len(textures)>4:textures.clear()
  im,s,mesh=get(k);fp[k]=[pixels[k],sha(alpha(im).tobytes())]
  if k not in a['mapping']:continue
  g=json.loads(json.dumps(geo(k)))
  for label,val in a['before'][k].items():
   if label=='bbox' or label=='vertices' and k in a['meta']:continue
   assert g[label]==val,(k,label)
  if k in a['meta']:assert len(list(mesh.get_triangles())[0])==2
  design=art(k);roi=design.getbbox()
  diff=ImageChops.difference(alpha(im),alpha(design))
  err[k]=dict(alphaMAE=ImageStat.Stat(diff.crop(roi)).mean[0],severe=sum(diff.histogram()[128:]),rgbMAE=ImageStat.Stat(ImageChops.difference(im.convert('RGB'),design.convert('RGB')),alpha(design)).mean,bounds=im.getbbox())
 delta={k for k in fp if fp[k]!=baseline[k]}
 alph={k for k in fp if fp[k][1]!=baseline[k][1]}
 print('delta',len(delta),delta-a['mapping'].keys(),a['mapping'].keys()-delta,'alpha',len(alph),sorted(err.items(),key=lambda p:-p[1]['alphaMAE'])[:3],flush=True)
 put(logdir/'errors.json',err)
 assert delta==alph==a['mapping'].keys() and not delta&battle
 assert max(v['alphaMAE'] for v in err.values())<6
 put(work/'audit.json',dict(candidate=candidate,parent=F,build=digest(work/'build.json'),allow=digest(work/'allow.json'),checked=len(fp),battle=len(battle),changedBattle=[],actual=sorted(delta),alpha=sorted(alph),mesh=a['meta'],fingerprints=fp,errors=err))
 mark('fingerprints passed',[work/'audit.json',logdir/'errors.json'],'mips.py')
if __name__=='__main__':
 assert digest(work/'allow.json')==b['allow']
 verify(target,candidate)
 if not (work/'audit.json').exists():compare()
 if not (work/'recovery.json').exists():recovery()


