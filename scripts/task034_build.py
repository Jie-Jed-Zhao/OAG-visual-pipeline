"""Task034: exact shoulder block restoration, no re-encoding of the atlas."""
from pathlib import Path
exec(Path('scripts/task033_base.py').read_text('utf-8-sig').rsplit("if __name__==",1)[0].replace('artifacts/task033','artifacts/task034'))
prior=out.parent/'task033';src=prior/'package';pkg=out/'package'
pkg.mkdir(exist_ok=True)
expected={k:v['candidate'] for k,v in read(prior/'build.json')['files'].items()}
verify(game,parent['originalSHA256']);verify(src,expected)
rawskin=get('R:3319')[0]
use(src)
before=get('R:3319')[0]
rec=records['R:3319'];assert rec['texture']==189 and rec['translation']==[872,-46]
t=o('R:189').read();st=t.m_StreamData
n=orig['R'].name
assert t.m_Width==t.m_Height==2048 and st.path==n and t.m_TextureFormat==12
for name in expected:shutil.copyfile(src/name,pkg/name)
verify(pkg,expected)
# y goes up on the atlas. Restore RGB endpoints/indices in the shoulder window only.
box=(304,765,491,897)
x,y=rec['translation'];l,u,r,b=box
pos=st.offset;counts=[]
with (game/n).open('rb') as vanilla,(pkg/n).open('r+b') as target:
 for mip in range(3):
  a=4<<mip;w=2048>>mip;changed=0
  for j in range((y+1300-b)//a,(y+1300-u+a-1)//a):
   for i in range((x+l)//a,(x+r+a-1)//a):
    off=pos+(j*(w//4)+i)*16
    vanilla.seek(off);target.seek(off);old=vanilla.read(16);new=target.read(16)
    assert old[:8]==new[:8] and len(old)==len(new)==16
    if old!=new:
     target.seek(off+8);target.write(old[8:]);changed+=1
  counts.append(changed);pos+=w*w
assert pos<=st.offset+st.size and min(counts)>0
candidate=expected.copy();candidate[n]=digest(pkg/n)
print(counts,candidate[n],flush=True)
assert candidate[n]!=expected[n]
verify(pkg,candidate)
palette()
normal=colors.copy()
def portraits():
 result={}
 for i in (1,6):
  for tag,changes in [('base',{}),('warm',dict(base=(216,157,120,255),shade=(171,113,91,255))),('dark',dict(base=(167,113,78,255),shade=(122,73,53,255))),('custom',dict(eye=(255,176,47,255),hair=(123,68,49,255)))]:
   colors.update(normal);colors.update(changes)
   result[str(i)+tag]=static(layers(i))
 colors.update(normal)
 return result
old=portraits()
use(pkg)
after=get('R:3319')[0]
assert not diff(after.crop(box),rawskin.crop(box))
assert not diff(alpha(after),alpha(before))
new=portraits();boxes={}
for k,val in new.items():
 rect=diff(old[k],val);assert rect and rect[0]>=300 and rect[1]>=760 and rect[2]<499 and rect[3]<904,rect
 boxes[k]=rect
 val.save(out/(k+'.png'))
 for im,tag in [(old[k],'prior'),(val,'new')]:im.crop((256,640,587,964)).save(out/(tag+k+'.png'))
for i,label in [('1','A1'),('6','B2')]:
 assert not diff(old[i+'base'],Image.open(prior/(label+'.png')))
 assert not diff(new[i+'base'],static(layers(int(i))))
 assert diff(new[i+'custom'],new[i+'base'])
assert diff(new['1base'],new['6base'])
print(boxes,flush=True)
for pose,state in {'Idle':'Idle','Attack':'Attack','Hit':'Hit','Casting1':'Chanting','Hostile_Casting':'Chanting'}.items():
 assert not diff(femaleBattle(pose,state)[0],Image.open(prev/(pose+'.png'))),pose
colors.update(hair=rgb(d['HairColor']),eye=rgb(d['EyeColor']))
q=(here/'task032_check.py').read_text('utf-8-sig')
exec(q[q.index("hair=d['Hair']"):q.index('base=static')])
assert not diff(portrait(hair)[0],Image.open(prior/'male.png'))
report=dict(task='Task034',original=parent['originalSHA256'],parent=expected,candidate=candidate,blocks=counts,box=box,changes=boxes,male=list(poses),femaleFace01=list(poses),skin=rec,alphaUnchanged=True)
(out/'audit.json').write_text(json.dumps(report,indent=2))
print('verified')
