"""Independent block bounds, decoding, Archer/Mage dry merge and reversal."""
import task044_base as a
import sys
def sha(data):return hashlib.sha256(data).hexdigest()
def delta(dest):
 b=read(dest/'build.json')
 n='resources.assets.resS';u=dest/(n+'.undo')
 assert digest(u)==b['files'][n]['undo']
 raw=zlib.decompress(u.read_bytes());ranges={}
 for k in {inv['sprites'][k][2] for k in b['targets']}:
  t=o(k).read();pos=t.m_StreamData.offset
  assert t.m_TextureFormat==12 and t.m_StreamData.path==n
  for m in range(min(t.m_MipCount,5)):
   end=pos+(t.m_Width>>m)*(t.m_Height>>m)
   ranges[pos]=(end,k,m);pos=end
 assert set(b['files'])==set(proof['jointSHA256'])
 for k,v in b['files'].items():
  assert v['before']==proof['jointSHA256'][k]
  if k!=n:assert v['candidate']==v['before']==digest(dest/'package'/k)
 buf=bytearray((dest/'package'/n).read_bytes());assert sha(buf)==b['files'][n]['candidate']
 diffs={};prev=-1;counts=collections.Counter()
 for i in range(0,len(raw),20):
  p,size=struct.unpack_from('<QI',raw,i)
  assert size==8 and p>=prev and len(raw[i+12:i+20])==8
  match=[(k,m) for lo,(hi,k,m) in ranges.items() if lo<=p and p+8<=hi and (p-lo)%16==8]
  assert len(match)==1
  counts[match[0][1]]+=1
  old=raw[i+12:i+20];new=bytes(buf[p:p+8]);assert new!=old
  diffs[p]=(old,new);buf[p:p+8]=old;prev=p+8
 assert sha(buf)==proof['jointSHA256'][n] and len(diffs)==b['files'][n]['ranges']
 return diffs,dict(counts)
def simulate():
 name='resources.assets.resS'
 mageD,counts=delta(dest);archD,_=delta(archer)
 overlap=mageD.keys()&archD.keys();conflicts=[p for p in overlap if mageD[p]!=archD[p]]
 print('overlap',len(overlap),'conflicts',len(conflicts),flush=True)
 result=dict(mageBlocks=len(mageD),archerBlocks=len(archD),byMip=counts,overlap=len(overlap),conflictCount=len(conflicts),sharedTextures=sorted(set(build['stats'])&set(read(archer/'build.json')['stats'])))
 if conflicts:return result
 buf=bytearray((cp/name).read_bytes())
 combined={**mageD,**archD}
 for p,(old,new) in combined.items():
  assert buf[p:p+8]==old
  buf[p:p+8]=new
 result['simulatedStream']=sha(buf)
 for p,(old,new) in mageD.items():
  if p not in overlap:buf[p:p+8]=old
 assert sha(buf)==archsig['candidate'][name]
 for p,(old,new) in archD.items():buf[p:p+8]=old
 assert sha(buf)==proof['jointSHA256'][name]
 result['reverseViaArcher']=True
 return result
def fingerprint():
 result={}
 for k in sorted(checks,key=lambda x:inv['sprites'].get(x,[0,0,x])[2]):
  if len(textures)>3:textures.clear()
  im=get(k)[0];result[k]=(pixels[k],sha(alpha(im).tobytes()))
  if k in locks:assert pixels[k]==locks[k]
 return result
if __name__=='__main__':
 a.start()
 from task044_base import *
 assert re.fullmatch('v[0-9]+',sys.argv[1])
 dest=out/sys.argv[1];pkg=dest/'package';build=read(dest/'build.json');sig={n:x['candidate'] for n,x in build['files'].items()}
 keys=set(build['targets'])
 assert keys==({'R:3001'}|set(paint))-{'R:'+str(i) for i in (4021,3860,2259,4437,1957)}
 assert keys.isdisjoint(protected|ward)
 merge=simulate()
 locks=read('artifacts/task040/review.json')['protected'];assert len(locks)==120
 checks=set(locks)|protected|ward|{k for k,v in inv['sprites'].items() if v[2] in build['stats']}
 for c in ('S1:44428','S1:44431','S1:44433','S1:44426','S1:44452'):
  for g in rows[c]['roots']:checks.update(trees[g]['parts']['body'])
  checks.update(k for k in rows[c]['M']+rows[c]['F'] if k)
 switch(cp);before=fingerprint();switch(pkg);after=fingerprint()
 assert all(before[k][1]==after[k][1] for k in checks)
 changed={k for k in checks if before[k]!=after[k]}
 print('checked',len(checks),'changed',len(changed),changed-keys,keys-changed,flush=True)
 assert changed==keys
 assert check()==read(out/'start.json')
 verify(pkg,sig)
 dump(dest/'audit.json',dict(build=digest(dest/'build.json'),candidate=sig,restored=proof['jointSHA256'],changed=sorted(changed),checked=len(checks),protected=len(locks),fingerprints=after,merge=merge,savesUnchanged=True))
 print('PASS')
