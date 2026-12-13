"""Offline Face01 iris trial. Modify only fully owned BC3 RGB blocks."""
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path

import UnityPy
import texture2ddecoder
from PIL import Image
from UnityPy.helpers.MeshHelper import MeshHandler

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'scripts'))
from task018_art_interface import encode_rgb_block

art = root / 'artifacts/task021'
report = root / 'reports/task021'
mapping = json.loads((report / 'mapping.json').read_text())['sprites']
proposal = json.loads((root / 'reports/task020/deployment-proposal.json').read_text())
source = Path(proposal['backup'])
assets = Path(proposal['companion'])
package = art / 'candidate-v1'
assert not package.exists()


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


assert digest(source) == proposal['original_sha256']
assert digest(assets) == proposal['companion_sha256']
assert digest(art / 'face-gemini.png') == 'ba2c0fcf07cdb4c703bc8386da7a75115b365188f6a6b65ec8a48a2e56585fac'
generated = Image.open(art / 'face-gemini.png').convert('RGB').getchannel('G')
objects = UnityPy.load(assets.read_bytes()).file.objects
targets = {119: [1896], 56: [2364, 968]}
guards = {119: [], 56: []}
for obj in objects.values():
    if obj.type.name != 'Sprite':
        continue
    sprite = obj.read()
    rd = sprite.m_RD
    if sprite.m_SpriteAtlas:
        atlas = sprite.m_SpriteAtlas.deref_parse_as_object()
        rd = next(v for k,v in atlas.m_RenderDataMap if k == sprite.m_RenderDataKey)
    tid = rd.texture.m_PathID
    if tid in targets and not rd.texture.m_FileID and obj.path_id not in targets[tid]:
        r = rd.textureRect
        guards[tid].append((r.x, r.y, r.x+r.width, r.y+r.height))


def decode(data, w, h):
    raw = texture2ddecoder.decode_bc3(bytes(data), w, h)
    return Image.frombytes('RGBA', (w,h), raw, 'raw', 'BGRA')


def iris_pixels(pid):
    obj = objects[pid]
    s = obj.read()
    info = mapping[str(pid)]
    width, height = info['size']
    dx, dy = info['translation']
    mesh = MeshHandler(s.m_RD, obj.version)
    mesh.process()
    vertices = [(x*s.m_PixelsToUnits + width*s.m_Pivot.x,
                 y*s.m_PixelsToUnits + height*s.m_Pivot.y) for x,y,_ in mesh.m_Vertices]
    triangles = [[vertices[i] for i in tri] for group in mesh.get_triangles() for tri in group]
    def inside(x,y):
        for triangle in triangles:
            sides = [(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
                     for a,b in zip(triangle,triangle[1:]+triangle[:1])]
            if min(sides) >= 0 or max(sides) <= 0:
                return True
        return False
    # Register each iris independently. Preserve the native alpha and catchlight layer.
    boxes = [(561,510,592,548),(679,516,693,545)] if pid == 1896 else [(0,3,8,17),(28,0,32,14)]
    for box, crop in zip(boxes, [(379,589,446,655),(565,599,594,649)]):
        x0,y0,x1,y1 = box
        tone = generated.crop(crop).resize((x1-x0,y1-y0),Image.Resampling.LANCZOS)
        for y in range(y0,y1):
            for x in range(x0,x1):
                if inside(x+.5,height-y-.5):
                    yield (x+dx,height-1-y+dy), tone.getpixel((x-x0,y-y0))


patches = []
metrics = []
decoded = {}
for tid, ids in targets.items():
    texture = objects[tid].read()
    st = texture.m_StreamData
    assert texture.m_TextureFormat == 12 and st.path == source.name
    for obj in objects.values():
        if obj.type.name == 'Texture2D' and obj.path_id != tid:
            other = obj.read().m_StreamData
            if other and other.path == st.path:
                assert max(st.offset,other.offset) >= min(st.offset+st.size,other.offset+other.size)
    with source.open('rb') as file:
        file.seek(st.offset)
        data = file.read(st.size)
    w,h = texture.m_Width, texture.m_Height
    base = decode(data,w,h)
    desired = base.copy()
    owners = {}
    for pid in ids:
        for point, level in iris_pixels(pid):
            old = base.getpixel(point)
            if old[3] < 128:
                continue
            assert point not in owners
            owners[point] = pid
            value = round(.24*old[1]+.76*level)
            desired.putpixel(point,(value,value,value,old[3]))
    offset = 0
    for mip in range(min(3,texture.m_MipCount)):
        scale = 1 << mip
        size = (w//scale,h//scale)
        length = math.ceil(size[0]/4)*math.ceil(size[1]/4)*16
        before = decode(data[offset:offset+length],*size)
        old_small = base.resize(size,Image.Resampling.BOX)
        new_small = desired.resize(size,Image.Resampling.BOX)
        patched = bytearray(data[offset:offset+length])
        counts = dict.fromkeys(ids,0)
        allowed = set()
        for bx,by in sorted({(x//(4*scale),y//(4*scale)) for x,y in owners}):
            x,y = bx*4,by*4
            coverage = {owners.get((u,v)) for u in range(x*scale,(x+4)*scale)
                        for v in range(y*scale,(y+4)*scale)}
            if len(coverage)!=1 or None in coverage:
                continue
            if any(x+4 > math.floor(l/scale)-2 and x < math.ceil(r/scale)+2 and
                   y+4 > math.floor(b/scale)-2 and y < math.ceil(t/scale)+2
                   for l,b,r,t in guards[tid]):
                continue
            pos = (by*math.ceil(size[0]/4)+bx)*16
            old = bytes(patched[pos:pos+16])
            tile = before.crop((x,y,x+4,y+4))
            for u in range(4):
                for v in range(4):
                    p = x+u,y+v
                    initial = before.getpixel(p)
                    delta = new_small.getpixel(p)[1]-old_small.getpixel(p)[1]
                    value = max(0,min(255,initial[1]+delta))
                    tile.putpixel((u,v),(value,value,value,initial[3]))
            try:
                encoded = encode_rgb_block(old,tile)
            except ValueError as error:
                if 'max32' not in str(error):
                    raise
                continue
            if encoded == old:
                continue
            assert encoded[:8] == old[:8]
            owner = coverage.pop()
            counts[owner] += 1
            patched[pos:pos+16] = encoded
            patches.append((st.offset+offset+pos+8,old[8:],encoded[8:]))
            allowed.update((x+u,y+v) for u in range(4) for v in range(4))
        after = decode(patched,*size)
        assert before.getchannel('A').tobytes() == after.getchannel('A').tobytes()
        for point in allowed:
            before.putpixel(point,after.getpixel(point))
        assert before.tobytes() == after.tobytes()
        if mip == 0:
            decoded[tid] = after
        metrics.append(dict(texture=tid,mip=mip,changed_blocks=counts,guards=len(guards[tid])))
        offset += length
print(metrics)
assert patches
package.mkdir()
shutil.copyfile(assets,package/assets.name)
candidate = package/source.name
shutil.copyfile(source,candidate)
with candidate.open('r+b') as f:
    for offset,old,new in patches:
        f.seek(offset)
        assert f.read(8)==old
        f.seek(offset)
        f.write(new)
fresh = UnityPy.load(str(package/assets.name)).file
assert digest(package/assets.name) == proposal['companion_sha256']
for tid,ids in targets.items():
    image = fresh.objects[tid].read().image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    assert image.tobytes() == decoded[tid].tobytes()
    for pid in ids:
        original = Image.open(art/f'{pid}_original.png')
        result = original.copy()
        dx,dy = mapping[str(pid)]['translation']
        for (x,y),_ in iris_pixels(pid):
            result.putpixel((x-dx,result.height-1-y+dy),image.getpixel((x,y)))
        assert original.getchannel('A').tobytes()==result.getchannel('A').tobytes()
        result.save(art/f'{pid}_reloaded.png')
# Invert only the RGB patches while hashing the entire candidate stream.
inverse = hashlib.sha256()
changed = 0
with candidate.open('rb') as f:
    for offset,old,new in sorted(patches):
        while f.tell() < offset:
            chunk = f.read(min(4194304,offset-f.tell()))
            assert chunk
            inverse.update(chunk)
        assert f.read(8)==new
        changed += sum(x!=y for x,y in zip(old,new))
        inverse.update(old)
    for chunk in iter(lambda:f.read(4194304),b''):
        inverse.update(chunk)
assert inverse.hexdigest()==proposal['original_sha256']
result = dict(status='offline only',candidate_sha256=digest(candidate),rollback_sha256=inverse.hexdigest(),
              companion_sha256=digest(package/assets.name),changed_bytes=changed,metrics=metrics,
              alpha_preserved=True,independent_reload=True,scope='Face01 male iris and eligible eye states only')
(report/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
