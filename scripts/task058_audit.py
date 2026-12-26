from task058_build import *
b=read(out/'build.json')
F={n:v['candidate'] for n,v in b['files'].items()}
old55=read(prior/'audit.json');old16=read(cp.parent/'audit.json')
assert old55['candidate']==D and old16['candidate']==C
def recovery():
 assert digest(out/'allow.json')==b['allow']
 previous=read(prior/'build.json');assert digest(prior/'build.json')==old55['build']
 valid={};restored={};chain={}
 for k in a['meta']:
  obj=o(k);valid['sharedassets2.assets',obj.byte_start]=obj.byte_size
 for t in a['groups']:
  n=o(t).read().m_StreamData.path
  for p,w,h,ok,full in blocks(t):
   for i,v in enumerate(ok):
    if v:valid[n,p+i*16+(0 if full[i] else 8)]=16 if full[i] else 8
 for n in D:
  buf=bytearray((dest/n).read_bytes());assert sha(buf)==F[n]
  for task,rec,expect,table in [(out,b,D,restored),(prior,previous,C,chain)]:
   row=rec['files'][n]
   if 'undo' in row:
    file=task/(n+'.undo');assert digest(file)==row['undo']
    data=zlib.decompress(file.read_bytes());i=end=0
    while i<len(data):
     off,size=struct.unpack_from('<QI',data,i);i+=12
     assert end<=off and off+size<=len(buf) and i+size<=len(data)
     if task==out:
      assert valid.pop((n,off))==size and data[i:i+size]!=buf[off:off+size]
     end=off+size;buf[off:end]=data[i:i+size];i+=size
   table[n]=sha(buf);assert table[n]==expect[n]
  del buf
 bind(out/'recovery.json',dict(candidate=F,parent=restored,CP016=chain,build=digest(out/'build.json'),previous=old55['build']))
 log('逆差分 058 → 055 → CP016 各 5/5。下一步回读。')
def compare():
 init(dest)
 after=scan(a['groups']);geom={};err={}
 for t,items in after.items():
  for item,prev in zip(items,a['entries'][t],strict=True):
   assert item['users']==prev['users']
   k=item['users'][0]
   assert item['rect']==(a['slots'][k]['rect'] if k in moves else prev['rect'])
   if k in moves:
    assert all(not overlap(item['rect'],q['rect'],14) for q in items if q!=item)
 for k,orig0 in a['before'].items():
  g=geo(k);geom[k]=g
  for tag in ['pivot','ppu','size','texture','atlas']:assert list(g[tag])==orig0[tag] if tag=='size' else g[tag]==orig0[tag]
  if k in moves:
   slot=a['slots'][k];assert g['translation']==[u-v for u,v in zip(slot['rect'],slot['origin'])]
   assert len(list(get(k)[2].get_triangles())[0])==2
  im=get(k)[0];target=art(k)
  roi=target.getbbox()
  err[k]=dict(alphaMAE=ImageStat.Stat(ImageChops.difference(alpha(im),alpha(target)).crop(roi)).mean[0],rgbMAE=ImageStat.Stat(ImageChops.difference(im.convert('RGB'),target.convert('RGB')),alpha(target)).mean,box=im.getbbox(),design=roi)
  if k in a['rgb']:assert alpha(im).tobytes()==alpha(target).tobytes()
  else:assert err[k]['alphaMAE']<6,(k,err[k])
 print(err,flush=True)
 bind(out/'geometry.json',dict(candidate=F,geometry=geom,entries=after,error=err))
 old=old55['fingerprints'];other=old16['fingerprints'];fp={}
 assert set(old)==set(other)
 for k in sorted(old,key=lambda k:inv['sprites'].get(k,[0,0,k])[2]):
  if len(textures)>4:textures.clear()
  im=get(k)[0];fp[k]=[pixels[k],sha(alpha(im).tobytes())]
 da={k for k in fp if old[k]!=fp[k]};db={k for k in fp if other[k]!=fp[k]}
 print(da,db,flush=True)
 assert da==set(a['mapping']) and db==set(old55['actual'])|da
 battle=set(read('artifacts/task050/audit.json')['sharedBattle'])
 assert not da&battle and db&battle==set(old55['battleOverlap'])
 assert all(k in fp for items in after.values() for item in items for k in item['users'])
 bind(out/'audit.json',dict(candidate=F,checked=len(fp),battle=len(battle),actual=sorted(da),cumulative=sorted(db),retainedBattle=sorted(db&battle),geometry=digest(out/'geometry.json'),recovery=digest(out/'recovery.json'),fingerprints=fp))
 log('独立回读通过，下一步审图。')
if __name__=='__main__':
 init()
 assert scan(a['groups'])==a['entries']
 recovery();compare()
