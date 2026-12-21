"""Independent undo and separable comparison, using only decoded resources."""
from task040_study import *
build=read(out/'build.json')
verify(package,{n:r['candidate'] for n,r in build['files'].items()})
result={}
for n,r in build['files'].items():
 if 'undo' not in r:assert r['candidate']==hashes[n];continue
 u=package.parent/(n+'.undo')
 assert digest(u)==r['undo']
 data=zlib.decompress(u.read_bytes());buf=bytearray((package/n).read_bytes())
 j=end=0
 while j<len(data):
  off,count=struct.unpack_from('<QI',data,j);j+=12
  assert end<=off and count==16 and off+count<=len(buf)
  buf[off:off+count]=data[j:j+count];end=off+count;j+=count
 assert j==len(data) and hashlib.sha256(buf).hexdigest()==hashes[n]
 result[n]=j//28
 del buf
k=beardid(4);old=layer(k)
cells=[]
for label,p,ch in [('039',before,{}),('040 nose only',package,{k:old}),('040 both',package,{})]:
 switch(p)
 for i in (1,5,6):
  style(2 if i==5 else 0)
  cells.append((f'{label}   F{i:02}',view('M',i,23,4,ch,(461,434,719,672))))
sheet('split','B04    /    decoded layers    /    middle row uses 039 B04',3,cells,412,380)
style(0)
sheet('women','040 reload    /    same head pixels as 039    /    H03',5,[(f'F{i:02}',view('F',i,3,box=(182,80,1012,1290))) for i in F],318,464)
print(result)
(out/'undo-check.json').write_text(json.dumps(dict(blocks=result,restored=hashes),indent=2))
