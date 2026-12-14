"""Offline CP007 integration. Run with the project venv, -I -B."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json, shutil, struct
import UnityPy
import texture2ddecoder
from PIL import Image, ImageChops, ImageDraw, ImageFont
from UnityPy.helpers.MeshHelper import MeshHandler

if not __debug__:
    raise RuntimeError("Assertions required")
root = Path(__file__).resolve().parents[1]
art, rep = root/'artifacts', root/'reports'
out, report = art/'task022', rep/'task022'
pkg = out/'package'
assets = 'sharedassets2.assets'
stream = assets+'.resS'
hair = art/'task020/runs/candidate-v2/package'
face = art/'task021/candidate-v2'
orig = art/'task020/install-backup'/stream
v1 = face.parent/'candidate-v1'/stream

def read(name):
    return json.loads((root/name).read_text('utf8'))

def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for data in iter(lambda:f.read(4194304), b''):
            h.update(data)
    return h.hexdigest()

hv = read('reports/task020/runs/candidate-v2/validation.json')
fv = read('reports/task021/validation-v2.json')
first = read('reports/task021/validation.json')
paths = [orig,hair/stream,face/stream,v1]
hashes = [digest(p) for p in paths]
assert hashes == [hv['source_stream_sha256'],hv['candidate_stream_sha256'],
                  fv['candidate_sha256'],first['candidate_sha256']]
assert hashes[0]==first['rollback_sha256'] and hashes[3]==fv['inverse_to_v1']
assert all(digest(p/assets)==hv['source_assets_sha256']==first['companion_sha256']
           for p in (hair,face,v1.parent))
objects = UnityPy.load((hair/assets).read_bytes()).file.objects
assert len(objects)==11716
fm = read('reports/task021/mapping.json')
expected = {c['pid']:c['texture'] for c in read('reports/task018/components.json')}
expected.update({int(k):v['texture'] for k,v in fm['sprites'].items() if v['file']==2})
def render_data(s):
    if not s.m_SpriteAtlas:
        return s.m_RD
    atlas = s.m_SpriteAtlas.deref_parse_as_object()
    rd, = [v for k,v in atlas.m_RenderDataMap if k==s.m_RenderDataKey]
    return rd

for pid,tid in expected.items():
    s = objects[pid].read()
    rd = render_data(s)
    assert (rd.texture.m_FileID,rd.texture.m_PathID)==(0,tid)
    assert s.m_SpriteAtlas.m_PathID == ({126:7040,50:0}.get(tid) if tid in (126,50)
                                      else fm['sprites'][str(pid)]['atlas'])
for pid, name in [(7487,'Hair_01'),(7468,'Face01')]:
    assert objects[pid].parse_monobehaviour_head().m_Name==name
    raw = objects[pid].get_raw_data()
    for ref in ([3559,1308,1488] if pid==7487 else [3343,2130,1896,2197,1438]):
        assert struct.pack('<iq',0,ref) in raw
assert struct.unpack_from('<iqiq',objects[11300].get_raw_data(),36)==(0,6114,0,5827)
for rid,pid in [(6199,1098),(6114,2364),(5827,968)]:
    assert objects[rid].read().m_Sprite.m_PathID==pid

ranges = {}
levels = []
targets = {50,126,56,119}
for i,obj in objects.items():
    if obj.type.name!='Texture2D':
        continue
    t=obj.read()
    st=t.m_StreamData
    if st.path!=stream:
        continue
    ranges[i]=(st.offset,st.offset+st.size)
    if i in targets:
        assert t.m_TextureFormat==12
        pos=st.offset
        for m in range(3):
            w,h=t.m_Width>>m,t.m_Height>>m
            levels.append((i,m,pos,pos+w*h,w,h))
            pos+=w*h
        assert pos<=st.offset+st.size
for i in targets:
    a,b=ranges[i]
    assert all(j==i or end<=a or start>=b for j,(start,end) in ranges.items())
print('verified ranges', {i:ranges[i] for i in targets}, flush=True)
hp=read('reports/task020/runs/candidate-v2/patch.json')['patches']
fp=read('artifacts/task021/candidate-v2/inverse-original.json')['offset_current_restore']
changes=[]
blocks=[set(),set()]
counts=Counter()
for owner,rows in enumerate(([(r['offset'],bytes.fromhex(r['old_hex']),bytes.fromhex(r['new_hex'])) for r in hp],
                             [(p,bytes([old]),bytes([new])) for p,new,old in fp])):
    for p,old,new in rows:
        (tid,m,start,end,w,h),=[l for l in levels if l[2]<=p and p+len(old)<=l[3]]
        assert tid in ({50,126} if owner==0 else {56,119})
        if tid!=119:
            assert (p-start)%16>=8
        if tid==56:
            assert m==0
        block=(tid,m,(p-start)//16)
        blocks[owner].add(block)
        changes.append((p,old,new,owner))
changes.sort()
assert not blocks[0]&blocks[1]
assert all(p+len(old)<=q for (p,old,*_), (q,*_) in zip(changes,changes[1:]))
print(list(map(len,blocks)),flush=True)
assert list(map(len,blocks))==[hv['patch_count'],sum(sum(r['blocks'].values()) for r in fv['metrics'])+sum(sum(r['changed_blocks'].values()) for r in first['metrics'])]
for tid,m,b in blocks[0]|blocks[1]:
    counts[f'{tid}/mip{m}']+=1
base=bytearray(orig.read_bytes())
assert sha256(base).hexdigest()==hashes[0]
for owner in range(2):
    trial=base.copy()
    for p,old,new,k in changes:
        assert base[p:p+len(old)]==old and len(old)==len(new)
        if k==owner:
            trial[p:p+len(old)]=new
    assert sha256(trial).hexdigest()==hashes[owner+1]
    del trial
a,b=ranges[119]
with v1.open('rb') as f:
    middle=f.read(len(base))
assert sha256(middle).hexdigest()==hashes[3]
with (face/stream).open('rb') as f:
    assert f.read(a)==middle[:a]
    f.seek(b)
    assert f.read()==memoryview(middle)[b:]
del middle
print('preflight passed',counts,flush=True)
out.mkdir(exist_ok=True)
report.mkdir(exist_ok=True)
inverse=[]
for p,old,new,k in changes:
    base[p:p+len(old)]=new
    inverse.extend([p+j,y,x] for j,(x,y) in enumerate(zip(old,new)) if x!=y)
assert len(inverse)==63451
joint=sha256(base).hexdigest()
if not pkg.exists():
    pkg.mkdir()
    shutil.copyfile(hair/assets,pkg/assets)
    (pkg/stream).write_bytes(base)
del base
assert digest(pkg/assets)==hv['source_assets_sha256']
restored=bytearray((pkg/stream).read_bytes())
assert sha256(restored).hexdigest()==joint
invfile=out/'inverse-original.json'
invfile.write_text(json.dumps(dict(before=joint,after=hashes[0],offset_current_restore=inverse)))
for p,new,old in json.loads(invfile.read_text())['offset_current_restore']:
    assert restored[p]==new
    restored[p]=old
assert sha256(restored).hexdigest()==hashes[0]
del restored
fresh=UnityPy.load(str(pkg/assets)).file.objects
for tid,m,start,end,w,h in levels:
    with (pkg/stream).open('rb') as f:
        f.seek(start)
        buf=f.read(end-start)
    with ((hair if tid in (50,126) else face)/stream).open('rb') as f:
        f.seek(start)
        assert buf==f.read(end-start)
    decoded=Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(buf,w,h),'raw','BGRA')
    if m==0:
        assert decoded.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()==fresh[tid].read().image.convert('RGBA').tobytes()
evidence=dict(inputs=hashes,companion=hv['source_assets_sha256'],candidate=joint,
              restored=hashes[0],changed_bytes=len(inverse),ranges={i:ranges[i] for i in targets},
              changed_blocks=counts,byte_overlap=0,block_overlap=0,objects=len(objects),
              sprite_textures=expected,independent_reload=sorted(targets))
(report/'validation.json').write_text(json.dumps(evidence,indent=2))
print(joint,flush=True)
