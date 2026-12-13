"""Face01 v2. Add localized lid and brow coverage to the validated v1 stream."""
from pathlib import Path
import hashlib
import json
import math
import shutil

import UnityPy
import etcpak
import texture2ddecoder
from PIL import Image, ImageFilter
from UnityPy.helpers.MeshHelper import MeshHandler

root = Path(__file__).resolve().parents[1]
art = root / 'artifacts/task021'
rep = root / 'reports/task021'
v1 = art / 'candidate-v1'
out = art / 'candidate-v2'
stream = 'sharedassets2.assets.resS'
assets = 'sharedassets2.assets'
baseline = json.loads((rep / 'validation.json').read_text())
mapping = json.loads((rep / 'mapping.json').read_text())['sprites']


def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()


assert digest(v1/stream) == baseline['candidate_sha256']
assert digest(v1/assets) == baseline['companion_sha256']
assert digest(art/'face-gemini.png') == 'ba2c0fcf07cdb4c703bc8386da7a75115b365188f6a6b65ec8a48a2e56585fac'
objects = UnityPy.load((v1/assets).read_bytes()).file.objects
texture = objects[119].read()
st = texture.m_StreamData
assert st.path == stream and texture.m_TextureFormat == 12
with (v1/stream).open('rb') as file:
    file.seek(st.offset)
    data = file.read(st.size)


def decode(raw,w,h):
    return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(bytes(raw),w,h),'raw','BGRA')


def mesh_points(pid):
    obj = objects[pid]
    s = obj.read()
    mesh = MeshHandler(s.m_RD,obj.version)
    mesh.process()
    vertices = [(650+100*x,650-100*y) for x,y,_ in mesh.m_Vertices]
    points = set()
    for group in mesh.get_triangles():
        for tri in group:
            pts = [vertices[i] for i in tri]
            xs,ys = zip(*pts)
            for y in range(math.floor(min(ys)),math.ceil(max(ys))):
                for x in range(math.floor(min(xs)),math.ceil(max(xs))):
                    sides = [(b[0]-a[0])*(y+.5-a[1])-(b[1]-a[1])*(x+.5-a[0])
                             for a,b in zip(pts,pts[1:]+pts[:1])]
                    if min(sides)>=0 or max(sides)<=0:
                        points.add((x,y))
    return points


def atlas_point(pid,x,y):
    dx,dy = mapping[str(pid)]['translation']
    return x+dx,1299-y+dy


rects = {}
for obj in objects.values():
    if obj.type.name != 'Sprite':
        continue
    s = obj.read()
    rd = s.m_RD
    if s.m_SpriteAtlas:
        atlas = s.m_SpriteAtlas.deref_parse_as_object()
        rd = next(v for k,v in atlas.m_RenderDataMap if k==s.m_RenderDataKey)
    if rd.texture.m_PathID == 119 and not rd.texture.m_FileID:
        r = rd.textureRect
        rects[obj.path_id] = (r.x,r.y,r.x+r.width,r.y+r.height)
assert set(rects) == {2130,1896,2197,1438}
width,height = texture.m_Width,texture.m_Height
base = decode(data,width,height)
desired = base.copy()
# The generated head follows the 512px crop at (250,105), scaled to 1024.
guide = Image.open(art/'face-gemini.png').convert('RGB').getchannel('R')
guide = guide.crop((272,523,650,814)).resize((240,185),Image.Resampling.LANCZOS)
alpha = Image.open(art/'2197_original.png').getchannel('A')
wide = alpha.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
points = {pid:mesh_points(pid) for pid in (2197,2130)}
owners = {}
for pid, coords in points.items():
    for x,y in coords:
        pos = atlas_point(pid,x,y)
        r,g,b,a = base.getpixel(pos)
        if pid == 2197:
            if max(r,g,b)>18:
                continue
            extra = 0
            if 505 <= y <= 542 and (531<=x<=616 or 675<=x<=701):
                # Project the crease down into the narrow native upper-lid mesh.
                near = x<650
                u = (x-570)/42 if near else (x-695)/23
                edge = 508+9*u*u if near else 510+8*u*u
                fade = min(1,max(0,(1-abs(u))*5))
                sample_y = round(y-7 if near else y-4)
                shadow = max(0,250-guide.getpixel((x-490,sample_y-465)))
                fold = math.exp(-((y-edge)/1.2)**2)
                extra = fade*(72*fold + min(65,shadow*.5)*math.exp(-((y-edge)/5)**2))
                extra += .33*wide.getpixel((x,y))
            elif y<501 and x<625:
                weight = max(0,min(1,(x-505)/20,(625-x)/65))
                extra = .52*wide.getpixel((x,y))*weight
            elif 610<=y<=633 and 621<=x<=672:
                extra = .21*wide.getpixel((x,y))
            value = round(a+(255-a)*min(1,extra/255))
            if value>a+3:
                desired.putpixel(pos,(r,g,b,value))
                owners[pos]=pid
        elif a>80:
            # Restrict sclera shading to the near-white portions around the iris.
            top = 514+.008*(x-570)**2 if x<650 else 515+.018*(x-698)**2
            shade = round(57*math.exp(-((y-top)/8)**2))
            if shade>3 and min(r,g,b)>200:
                desired.putpixel(pos,(255-shade,255-shade,255-round(.78*shade),a))
                owners[pos]=pid


def alpha_fit(old,values,locked):
    # Reuse the native palette or fit a new one only if protected pixels stay exact.
    best = None
    for hi,lo in [(old[0],old[1]),(255,0),(max(values),min(values)),(0,120),(0,180),(0,80)]:
        codes = [hi,lo]
        n = 7 if hi>lo else 5
        codes.extend(((n-k)*hi+k*lo)//n for k in range(1,n))
        if n==5:
            codes.extend([0,255])
        indices = [min(range(8),key=lambda j:abs(codes[j]-v)) for v in values]
        bits = sum(j<<(3*i) for i,j in enumerate(indices))
        block = bytes([hi,lo])+bits.to_bytes(6,'little')+old[8:]
        actual = list(decode(block,4,4).getchannel('A').get_flattened_data())
        errors = [abs(v-q) for v,q in zip(values,actual)]
        if any(errors[i] for i in locked):
            continue
        score = sum(e*e for e in errors)
        if best is None or score<best[0]:
            best = score,block
    return best[1] if best else old


patches = []
metrics = []
offset = 0
for mip in range(3):
    scale = 2**mip
    w,h = width//scale,height//scale
    length = w*h
    raw = bytearray(data[offset:offset+length])
    before = decode(raw,w,h)
    low = base.resize((w,h),Image.Resampling.BOX)
    target = desired.resize((w,h),Image.Resampling.BOX)
    allowed = set()
    counts = {2197:0,2130:0}
    for bx,by in sorted({(x//(scale*4),y//(scale*4)) for x,y in owners}):
        x,y = bx*4,by*4
        edits = {owners.get((u,v)) for u in range(x*scale,(x+4)*scale)
                 for v in range(y*scale,(y+4)*scale)}-{None}
        if len(edits)!=1:
            continue
        pid = edits.pop()
        if any(x+4>math.floor(l/scale)-2 and x<math.ceil(r/scale)+2 and
               y+4>math.floor(b/scale)-2 and y<math.ceil(t/scale)+2
               for other,(l,b,r,t) in rects.items() if other!=pid):
            continue
        pos = (by*(w//4)+bx)*16
        old = bytes(raw[pos:pos+16])
        tile = before.crop((x,y,x+4,y+4))
        locked = []
        for i in range(16):
            u,v = i%4,i//4
            p = x+u,y+v
            original = before.getpixel(p)
            delta = [t-b for t,b in zip(target.getpixel(p),low.getpixel(p))]
            if pid==2197:
                if delta[3]<=0:
                    locked.append(i)
                tile.putpixel((u,v),original[:3]+(min(255,original[3]+max(0,delta[3])),))
            else:
                rgb = tuple(max(0,min(255,original[j]+delta[j])) for j in range(3))
                tile.putpixel((u,v),rgb+original[3:])
        if pid==2197:
            new = alpha_fit(old,list(tile.getchannel('A').get_flattened_data()),locked)
        else:
            new = old[:8]+etcpak.compress_bc3(tile.tobytes(),4,4)[8:]
        if new==old:
            continue
        raw[pos:pos+16] = new
        counts[pid]+=1
        patches.append((st.offset+offset+pos,old,new))
        allowed.update((x+i%4,y+i//4) for i in range(16))
    after = decode(raw,w,h)
    for p in allowed:
        before.putpixel(p,after.getpixel(p))
    assert before.tobytes()==after.tobytes()
    if not mip:
        final = after
    metrics.append(dict(mip=mip,blocks=counts))
    offset+=length
assert patches
out.mkdir()
shutil.copyfile(v1/assets,out/assets)
shutil.copyfile(v1/stream,out/stream)
with (out/stream).open('r+b') as file:
    for pos,old,new in patches:
        file.seek(pos)
        assert file.read(16)==old
        file.seek(pos)
        file.write(new)
fresh = UnityPy.load(str(out/assets)).file
reload = fresh.objects[119].read().image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
assert reload.tobytes()==final.tobytes()
for pid,coords in points.items():
    im = Image.open(art/f'{pid}_original.png').copy()
    for x,y in coords:
        im.putpixel((x,y),reload.getpixel(atlas_point(pid,x,y)))
    im.save(out/f'{pid}_reloaded.png')
inverse = hashlib.sha256()
with (out/stream).open('rb') as file:
    for pos,old,new in sorted(patches):
        while file.tell()<pos:
            chunk = file.read(min(4194304,pos-file.tell()))
            assert chunk
            inverse.update(chunk)
        assert file.read(16)==new
        inverse.update(old)
    for chunk in iter(lambda:file.read(4194304),b''):
        inverse.update(chunk)
assert inverse.hexdigest()==baseline['candidate_sha256']==digest(v1/stream)
assert digest(out/assets)==baseline['companion_sha256']
result = dict(candidate_sha256=digest(out/stream),inverse_to_v1=inverse.hexdigest(),
              metrics=metrics,changed_bytes_from_v1=sum(a!=b for _,old,new in patches for a,b in zip(old,new)),
              independent_reload=True,protected_sprites=[1896,1438],scope='2197 alpha and 2130 RGB only')
(rep/'validation-v2.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(result)
