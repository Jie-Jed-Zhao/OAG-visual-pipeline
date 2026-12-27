"""Five CP018 offline default-root review thumbnails. No game execution or save access."""
from pathlib import Path
import ast, functools, hashlib, io, json, math, struct, sys
import UnityPy, texture2ddecoder
from UnityPy.helpers.MeshHelper import MeshHandler
from PIL import Image, ImageDraw, ImageChops

if not __debug__: raise RuntimeError('assertions required')
inputs, records, textures, skinlog = {}, {}, {}, {}
out = Path('reports/task078/assembly.json')
dest = Path('artifacts/task078/review/img')
folder = Path('artifacts/task076/package')

def load(path,expected=None):
    p = Path(path)
    raw = p.read_bytes()
    inputs[str(p)] = hashlib.sha256(raw).hexdigest()
    assert not expected or inputs[str(p)] == expected, p
    return raw

def report(n): return json.loads(load(f'reports/{n}.json').decode('utf-8-sig'))

# Only reviewed pure read/draw function definitions are compiled. No imports or top-level code from these files.
def functions(script,signature,selection):
    body = ast.parse(load(script,signature).decode('utf-8-sig')).body
    defs = [n for n in body if isinstance(n,ast.FunctionDef) and n.name in selection.split()]
    assert {n.name for n in defs} == set(selection.split())
    exec(compile(ast.Module(body=defs,type_ignores=[]),script,'exec'),globals())

functions('scripts/task024_assemble.py','73013baee77333dc369a2b90da2f3c4c24e98540e32661ec863c31159d35d1b8',
          'sprite local combine world tr uv raster')
functions('scripts/task075.py','0c65eaae363d84ab28bede0f72346f3a831af9707f8ec122bf5cc4cf12fd495e',
          'axes basis skin')
base, c = report('task078/baseline'), report('task078/components')
assert base['identity']['CP018']=='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
hist, poses = report('task023/inventory'), report('task075/poses')
files, streams = {}, {}
for n,a in c['scope']['files'].items():
    if a not in ('S1','S2','R'): continue
    p = folder/n
    stream = streams[a] = folder/(n+'.resS')
    for path in (p,stream):
        assert path.resolve(strict=True).parent==folder.resolve(strict=True) and not path.is_symlink()
    with stream.open('rb') as f: inputs[str(stream)] = hashlib.file_digest(f,'sha256').hexdigest()
    assert inputs[str(stream)]==base['inputs'][str(stream)]
    env = UnityPy.Environment()
    files[a] = env.load_file(load(p,base['inputs'][str(p)]),name=n)
    env.load_file(stream.open('rb'),name=stream.name)

def o(k):
    a,i = k.split(':')
    return files[a].objects[int(i)]

def screen(p): return complex(520+p.real*100,630-p.imag*100)*2

def render(ch,d):
    u = d[d['sex']]
    root = u['root']
    manager = c['mounts'][root]
    mount = world(tr(o(manager['hair']).read()))
    assert mount==world(tr(o(manager['face']).read()))
    pose, = [p for p in poses[u['ledger']] if 'Idle' in p or p=='Archer_Armor_01_Male']
    body = hist['trees'][root]
    # The 075 ledger also has sample face/hair, intentionally excluded. Recheck each selected renderer.
    selected = {k for k,s in body['renderers'].items() if s and
                ('/Head_Template/' in body['paths'][k] or body['paths'][k].startswith('WholeBody/'+pose+'/'))}
    parts = [(k,s,z,tint,sk,'defaultWeapon' if s in hist['buckets']['weapon'] else 'class')
             for k,s,z,tint,sk in poses[u['ledger']][pose] if k in selected]
    assert {i[0] for i in parts}==selected
    for role in ('face','hair'):
        item = c['records'][d[role]]
        g, = item['roots']
        a = tr(o(g).read())
        assert local(a)==(1,0) and o(g).read().m_IsActive
        for k,s in hist['trees'][g]['renderers'].items():
            r = o(k).read()
            if role=='face' and s not in item['states']['Idle'] and s!='S2:1139': continue
            tint = 'eye' if k in item['control'].get('EyeColorRenders',[]) else None
            parts.append((k,s,r.m_SortingOrder,tint,False,role))
    # Task013 SkinColorStruct then EyeColor, XP + pending point count + level flag before CharacterClass.
    raw, p = o(ch).get_raw_data(), d['offsets']['CharacterClass']-88
    assert raw[p:p+8]==struct.pack('<i4s',4,b'PALE') and p==d['offsets']['Face']+460
    colors = {k:tuple(round(255*v) for v in struct.unpack_from('<4f',raw,p+i))
              for k,i in [('base',8),('shade',24),('eye',60)]}
    panel = Image.new('RGBA',(2080,1800))
    log = []
    for k,s,z,tint,sk,role in sorted(parts,key=lambda row:row[2]):
        r = o(k).read()
        go = r.m_GameObject.deref_parse_as_object()
        assert r.m_Enabled and go.m_IsActive and z==r.m_SortingOrder
        assert all(getattr(r.m_Color,i)==1 for i in 'rgba')
        f = r.m_Sprite.m_FileID
        alias = c['scope']['files'][Path(o(k).assets_file.externals[f-1].path).name] if f else k.split(':')[0]
        assert s==f'{alias}:{r.m_Sprite.m_PathID}'
        x,y,t = basis(k,go)
        if role in ('hair','face'):
            x,t = combine(mount,(x,t))
            y *= mount[0]
        image,obj,mesh = sprite(alias,r.m_Sprite.m_PathID)
        if tint: image = ImageChops.multiply(image,Image.new('RGBA',image.size,colors[tint]))
        vertices = [complex(i,j) for i,j,_ in mesh.m_Vertices]
        dst = skin(k,go,obj,mesh) if sk else [screen(x*(-v.real if r.m_FlipX else v.real)+
            y*(-v.imag if r.m_FlipY else v.imag)+t) for v in vertices]
        assert vertices and all(0<v.real<panel.width and 0<v.imag<panel.height for v in dst)
        raster(panel,image,[uv(obj,v) for v in vertices],dst,[tri for group in mesh.get_triangles() for tri in group])
        log.append([k,s,z,tint,sk,role])
    return panel, dict(character=ch,root=root,pose=pose,face=d['face'],hair=d['hair'],colors=colors,
                       colorOffset=p,mount=[mount[0].real,mount[0].imag,mount[1].real,mount[1].imag],layers=log)

images, examples = {}, {}
for k,d in c['fixed'].items():
    images[k],examples[k] = render(k,d)
    print(k,examples[k]['pose'],images[k].getbbox(),len(examples[k]['layers']),flush=True)
bounds = [image.getbbox() for image in images.values()]
crop = (min(b[0] for b in bounds)-24,min(b[1] for b in bounds)-24,
        max(b[2] for b in bounds)+24,max(b[3] for b in bounds)+24)
assert 0<crop[0]<crop[2]<2080 and 0<crop[1]<crop[3]<1800
assert len(set(records)&set(c['specialSprites']))==12  # 10 hair, Idle face, freckles
payloads = {}
for k,image in images.items():
    z = image.crop(crop)
    z.thumbnail((400,400),Image.Resampling.LANCZOS)
    box = z.getbbox()
    assert 0<box[0]<box[2]<z.width and 0<box[1]<box[3]<z.height
    output = io.BytesIO()
    z.save(output,'PNG')
    path = dest/('pose_'+k.split(':')[1]+'.png')
    payloads[path] = output.getvalue()
    examples[k].update(image=path.as_posix(),size=z.size,bbox=box,sha256=hashlib.sha256(payloads[path]).hexdigest())
reportData = dict(inputs=inputs,identity=base['identity']['CP018'],examples=examples,commonCrop=crop,
    layerFields=['renderer','sprite','order','tint','skinned','role'],skinning=skinlog,
    description='CP018 默认职业离线示意。五人使用相同尺度和并集裁框。职业根及挂点见 components.json。按 075 姿态记录、当前配套流、Sprite 网格、骨骼和节点重建。脸取 FaceMonoB.Idle，Selene 保留常驻雀斑候选。色值由 PALE 块和相邻字段推定。发型染色列表为空，保留原色。',
    limits='无实机截图。09M 使用不带 Idle 后缀的主组。武器均为预制默认件，不推定实际装备。未采样动画、特殊状态、材质、运行时显隐、进阶职业或预览路径。相同排序值沿用预制遍历顺序。')
payloads[out] = json.dumps(reportData,ensure_ascii=False,allow_nan=False).encode()
if sys.argv[1:]==['--write']:
    for path,raw in payloads.items():
        assert path.resolve().is_relative_to(Path.cwd()) and not any(p.is_junction() or p.is_symlink() for p in [path,*path.parents])
        if path.exists(): assert path.read_bytes()==raw, path
    dest.mkdir(exist_ok=True,parents=True)
    for path,raw in payloads.items():
        if not path.exists():
            with path.open('xb') as f: f.write(raw)
        assert path.read_bytes()==raw
        if path.suffix=='.png':
            with Image.open(path) as z: z.verify()
print('skin',len(skinlog),'irregular',sum(len(row[2]) for row in skinlog.values()),'crop',crop,'size',examples[k]['size'])
