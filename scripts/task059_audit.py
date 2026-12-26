from task059_build import *
b=read(out/'build.json');F={n:v['candidate'] for n,v in b['files'].items()}
def recover():
 chain=[(out,P),(parent,D),(prior,C)]
 records0=[read(p/'build.json') for p,_ in chain]
 assert b['allow']==digest(out/'allow.json')
 valid=set()
 for t in a['groups']:
  tex=o(t).read();stream=tex.m_StreamData
  for pos,w,h,ok,full in blocks(t):
   assert pos+w*h<=stream.offset+stream.size and not any(full)
   valid.update(pos+16*i+8 for i,v in enumerate(ok) if v)
 restored=[{} for _ in chain]
 for n in P:
  buf=bytearray((dest/n).read_bytes());assert sha(buf)==F[n]
  for (folder,h),manifest,table in zip(chain,records0,restored):
   row=manifest['files'][n];assert sha(buf)==row['candidate']
   if 'undo' in row:
    file=folder/(n+'.undo');assert digest(file)==row['undo']
    data=zlib.decompress(file.read_bytes());i=end=count=0
    while i<len(data):
     off,size=struct.unpack_from('<QI',data,i);i+=12
     assert end<=off and off+size<=len(buf) and i+size<=len(data)
     if folder==out:
      assert n=='sharedassets2.assets.resS' and size==8 and data[i:i+size]!=buf[off:off+size]
      valid.remove(off)
     end=off+size;buf[off:end]=data[i:i+size];i+=size;count+=1
    assert count==row['ranges']
   table[n]=sha(buf);assert table[n]==h[n]
  del buf
 bind(out/'recovery.json',dict(candidate=F,r3=restored[0],Task055=restored[1],CP016=restored[2],builds=[digest(p/'build.json') for p,h in chain]))
 stage('reversed 3 x 5/5; fingerprints pending',names,'audit.py',[out/'recovery.json'])
def compare():
 old=read(parent/'audit.json');assert old['candidate']==P
 keys=set(read(cp.parent/'audit.json')['fingerprints'])
 cov=read('reports/task047/coverage.json')['inventory']
 battle={k for row in cov.values() for k in row['battle']}
 assert battle==set(read('artifacts/task050/audit.json')['sharedBattle'])
 keys.update(battle);keys.update(k for row in cov.values() for k in row['static'])
 keys.update(u for items in a['entries'].values() for e in items for u in e['users'])
 assert keys==old['fingerprints'].keys() and set(m['battle'])<=battle
 init(dest);assert scan(a['groups'])==a['entries']
 fp={};err={}
 for k in order(keys):
  if len(textures)>4:textures.clear()
  im=get(k)[0];fp[k]=[pixels[k],sha(alpha(im).tobytes())]
  if k in a['mapping']:
   assert json.loads(json.dumps(geo(k)))==a['before'][k]
   assert digest(out/idfile(k))==a['design'][k]
   err[k]=ImageStat.Stat(ImageChops.difference(im.convert('RGB'),art(k).convert('RGB')),alpha(im)).mean
  if len(fp)%500==0:print(len(fp),flush=True)
 delta={k for k in keys if fp[k]!=old['fingerprints'][k]}
 assert all(fp[k][1]==old['fingerprints'][k][1] for k in fp)
 assert delta==a['mapping'].keys(),(delta-a['mapping'].keys(),a['mapping'].keys()-delta)
 print(len(keys),len(battle),len(delta),len(delta&battle),sorted(err.items(),key=lambda v:-max(v[1]))[:3])
 bind(out/'audit.json',dict(candidate=F,parent=P,checked=len(keys),battle=len(battle),actual=sorted(delta),changedBattle=sorted(delta&battle),changedStatic=sorted(delta-battle),alphaChanges=[],rgbMAE=err,build=digest(out/'build.json'),allow=digest(out/'allow.json'),recovery=digest(out/'recovery.json'),fingerprints=fp))
 stage('audit passed; review pending',names,'review.py',[out/'audit.json'])
if __name__=='__main__':
 init(pkg);verify(pkg,P)
 if not (out/'recovery.json').exists():recover()
 else:
  verify(dest,F);assert read(out/'recovery.json')['candidate']==F
 compare()
