from task070_audit import *
from task059_base import P,parent,prior,D,C
def restore():
 load6(pkg);valid={};metadata=dict(edits())
 for t in a['groups']:
  for pos,w,h,ok,full in blocks(t):
   for i,flag in enumerate(ok):
    if flag:
     valid[pos+16*i+(0 if full[i] else 8)]=16 if full[i] else 8
 chain=[(work,F),(old,p68.F),(p68.old,p67.F),(p67.old,p65.F),(p65.old,p64.F),(p64.old,prev63.F),(prev63.old,prev.F),(prev.old,P),(parent,D),(prior,C)]
 stages=[{} for _ in chain];original=proof['companionSHA256'];counts=[]
 for n in F:
  buf=bytearray((target/n).read_bytes());assert sha(buf)==candidate[n]
  for j,(folder,expected) in enumerate(chain):
   comp=n=='resources.assets' and j==4
   book=read(folder/'build.json');rec=book['companion'] if comp else book['files'][n]
   assert sha(buf)==rec['candidate']
   if 'undo' in rec:
    f=folder/(n+'.undo');assert digest(f)==rec['undo']
    data=zlib.decompress(f.read_bytes());p=end=num=0
    while p<len(data):
     off,size=struct.unpack_from('<QI',data,p);p+=12
     assert end<=off and off+size<=len(buf) and p+size<=len(data)
     if j==0:
      if n.endswith('resS'):assert valid.pop(off)==size
      else:assert metadata.pop(off)==buf[off:off+size]
     if comp:assert size==4
     end=off+size;buf[off:end]=data[p:p+size];p+=size;num+=1
    assert num==rec['ranges']
   h=sha(buf)
   if comp:
    assert h==original and num==8;break
   assert h==expected[n];stages[j][n]=h
  del buf
 assert not metadata and [len(x) for x in stages]==[6,6,6,6]+[5]*6
 put(work/'recovery.json',dict(candidate=candidate,stages=dict(zip(['068','067r3','065','064','063','062','059','058r3','055','CP016'],stages)),companion064toOriginal=original,manifests=hashes([p/'build.json' for p,h in chain])))
 mark('4 x six + companion transition + six historical steps passed',[work/'recovery.json'],'mips.py','offline only')
if __name__=='__main__':restore()
