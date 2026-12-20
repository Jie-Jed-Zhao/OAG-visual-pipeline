"""Task027: verify both reverse steps in memory without writing game or baseline files."""
from pathlib import Path
import json,hashlib,struct,zlib
root=Path(__file__).resolve().parents[1]
out=root/'artifacts/task027';prev=root/'artifacts/task026'
def read(p):return json.loads(p.read_text())
def sha(blob):return hashlib.sha256(blob).hexdigest()
def reverse(blob,p,meta):
 data=p.read_bytes();assert sha(data)==meta['delta'] and sha(blob)==meta['candidate']
 data=zlib.decompress(data);pos=0;last=0;count=0
 while pos<len(data):
  offset,n=struct.unpack_from('<QB',data,pos);pos+=9
  assert last<=offset and n>0 and offset+n<=len(blob) and pos+n*2<=len(data)
  assert blob[offset:offset+n]==data[pos+n:pos+2*n]
  blob[offset:offset+n]=data[pos:pos+n];pos+=2*n;last=offset+n;count+=1
 assert sha(blob)==meta['original'] and count==meta['records']
checks={}
for k,name in zip(['R','S1','S2'],['resources.assets.resS','sharedassets1.assets.resS','sharedassets2.assets.resS']):
 blob=bytearray((out/'package'/name).read_bytes());steps=[sha(blob)]
 reverse(blob,out/(k+'.delta.zlib'),read(out/'verification.json')['hashes'][k])
 steps.append(sha(blob))
 if k!='S1':
  reverse(blob,prev/(k+'.delta.zlib'),read(prev/'verification.json')['streams'][k]);steps.append(sha(blob))
 src=Path(read(root/'reports/task020/deployment-proposal.json')['target']).parent/name
 with src.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==steps[-1]
 checks[k]=steps;del blob
(out/'rollback.json').write_text(json.dumps(checks,indent=2))
print('Three original hashes matched')
