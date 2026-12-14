"""Render offline four-way comparisons using Task021 sprite reconstruction."""
from pathlib import Path
import json
from hashlib import sha256
import UnityPy
import texture2ddecoder
from PIL import Image, ImageDraw, ImageFont, ImageChops
from UnityPy.helpers.MeshHelper import MeshHandler

if not __debug__:
    raise RuntimeError("Assertions required")
root=Path(__file__).resolve().parents[1]
out=root/'artifacts/task022'
rep=root/'reports/task022'
def read(name):
    return json.loads((root/name).read_text('utf8'))
game=Path(read('reports/task020/deployment-proposal.json')['target']).parent
sources=read('reports/task013/containers/sources.json')
ev=read('reports/task022/validation.json')
files={}
records={}
textures={}
streams={}
for index,name in [(1,'sharedassets1.assets'),(2,'sharedassets2.assets'),(0,'resources.assets')]:
    data=((out/'package' if index==2 else game)/name).read_bytes()
    if index:
        assert sha256(data).hexdigest()==sources[index]['sha256']
    files[index]=UnityPy.load(data).file
    streams[index]=game/(name+'.resS')
assert sources[1]['externals'][3]=='resources.assets'
def sprite(index, pid):
    obj = files[index].objects[pid]
    s = obj.read()
    rd = s.m_RD
    if s.m_SpriteAtlas:
        atlas = s.m_SpriteAtlas.deref_parse_as_object()
        rd = next(v for k, v in atlas.m_RenderDataMap if k == s.m_RenderDataKey)
    tid = rd.texture.m_PathID
    assert not rd.texture.m_FileID and not ((rd.settingsRaw >> 2) & 15)
    key = index, tid
    if key not in textures:
        t = rd.texture.deref_parse_as_object()
        stream = t.m_StreamData
        assert t.m_TextureFormat == 12 and stream.path == streams[index].name
        with streams[index].open('rb') as file:
            file.seek(stream.offset)
            raw = file.read(stream.size)
        pixels = texture2ddecoder.decode_bc3(raw, t.m_Width, t.m_Height)
        textures[key] = Image.frombytes('RGBA', (t.m_Width, t.m_Height), pixels, 'raw', 'BGRA')
    width, height = round(s.m_Rect.width), round(s.m_Rect.height)
    x = round(rd.uvTransform.y - width*s.m_Pivot.x)
    y = round(rd.uvTransform.w - height*s.m_Pivot.y)
    image = textures[key].crop((x, y, x+width, y+height))
    mesh = MeshHandler(s.m_RD, obj.version)
    mesh.process()
    vertices = [(vx*s.m_PixelsToUnits + width*s.m_Pivot.x,
                 vy*s.m_PixelsToUnits + height*s.m_Pivot.y) for vx, vy, _ in mesh.m_Vertices]
    mask = Image.new('L', image.size)
    draw = ImageDraw.Draw(mask)
    for group in mesh.get_triangles():
        for tri in group:
            draw.polygon([vertices[i] for i in tri], fill=255)
    image=Image.composite(image,Image.new('RGBA',image.size),mask)
    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    records[pid] = dict(file=index, name=s.m_Name, texture=tid, atlas=s.m_SpriteAtlas.m_PathID,
                        size=image.size, translation=[x,y], bbox=image.getbbox())
    return image

fm=read('reports/task021/mapping.json')
def children(index,pid):
    tr=files[index].objects[pid].read().m_Component[0].component.deref_parse_as_object()
    return [c.deref_parse_as_object() for c in tr.m_Children]

mounts={c.m_GameObject.deref_parse_as_object().m_Name:c for c in children(1,2952)}
for key in ('Head_Template','Hair','Face'):
    p=mounts[key].m_LocalPosition
    assert p.x==p.y==p.z==0
assert mounts['Head_Template'].m_GameObject.m_PathID==8797
def renderers(index,pid):
    rows=[]
    for tr in children(index,pid):
        for c in tr.m_GameObject.deref_parse_as_object().m_Component:
            if c.component.deref().type.name!='SpriteRenderer':
                continue
            r=c.component.deref_parse_as_object()
            assert r.m_Sprite.m_FileID==(4 if index==1 else 0)
            rows.append((r.m_SortingOrder,r.m_Sprite.m_PathID,tr.m_LocalPosition.x,tr.m_LocalPosition.y))
    return rows
head=renderers(1,8797)
hair=renderers(2,3559)
assert {r[1] for r in head}=={4242,4639,1730}
assert {r[1] for r in hair}=={1097,1098,2505,2441}
states={}
for pid in (3792,3697,2682,3458):
    name=files[2].objects[pid].read().m_Name
    states[name]=renderers(2,pid)
    assert sorted(states[name])==sorted((r['order'],r['sprite'],*r['xy']) for r in fm['states'][name])
common={pid:sprite(1,pid) for pid in (1796,1862,2423)}
common.update({pid:sprite(0,pid) for _,pid,x,y in head})
stream='sharedassets2.assets.resS'
variants=['Original','Hair-only','Face-only','Hair+Face']
paths=['task020/install-backup','task020/runs/candidate-v2/package','task021/candidate-v2','task022/package']
layers=[]
for folder,check in zip(paths,ev['inputs'][:3]+[ev['candidate']]):
    streams[2]=root/'artifacts'/folder/stream
    with streams[2].open('rb') as f:
        import hashlib
        assert hashlib.file_digest(f,'sha256').hexdigest()==check
    textures.clear()
    layers.append({**common,**{int(pid):sprite(2,int(pid)) for pid in ev['sprite_textures']}})
def diff(a,b):
    return ImageChops.difference(a,b).getbbox(alpha_only=False)
changed=[]
for pid,im in layers[0].items():
    col=1 if pid in (1308,1488,1098) else 2 if pid in (2130,2197,1896,2364,968) else 0
    assert not diff(layers[col][pid],layers[3][pid]),pid
    if col:
        assert diff(im,layers[col][pid]) and not diff(im,layers[3-col][pid])
        changed.append(pid)
def compose(layer,mode,haircolor,eye,skin,shade):
    colors={1308:haircolor,1098:haircolor,1896:eye,2364:eye,968:eye,
            1796:skin,1730:skin,1862:shade,4639:shade,2052:shade,2505:shade}
    def tinted(pid):
        im=layer[pid]
        return ImageChops.multiply(im,Image.new('RGBA',im.size,colors[pid])) if pid in colors else im
    if mode=='Portrait':
        panel=Image.new('RGBA',(1024,1024))
        for pid in (1796,1862,2052,2423,2130,1896,2197,1438,1308,1342):
            panel.alpha_composite(tinted(pid).resize(panel.size,Image.Resampling.LANCZOS))
    else:
        panel=Image.new('RGBA',(160,160))
        for order,pid,x,y in sorted(head+hair+states[mode],key=lambda r:r[0]):
            s=files[records[pid]['file']].objects[pid].read()
            assert s.m_PixelsToUnits==100
            im=tinted(pid)
            panel.alpha_composite(im,(round(80+x*100-s.m_Pivot.x*im.width),
                                      round(180-y*100-(1-s.m_Pivot.y)*im.height)))
    return panel

palettes=[('#ffffff','#12b900','#ffe1d4','#be8976'),('#bd3935','#4ca3ef','#9e6a4d','#75462f')]
checks={}
for mode in ('Portrait',*states):
    images=[compose(l,mode,*palettes[0]) for l in layers]
    assert diff(images[2],images[3])
    assert bool(diff(images[1],images[3]))==(mode not in ('Hit','Chanting'))
    checks[mode]={}
    for j,key in enumerate(('Hair','Eye','Skin')):
        colors=list(palettes[0])
        colors[j]=palettes[1][j]
        if j==2:
            colors[3]=palettes[1][3]
        box=diff(images[3],compose(layers[3],mode,*colors))
        assert bool(box)==(j!=1 or mode not in ('Hit','Chanting'))
        checks[mode][key]=box
    print(mode,images[3].getbbox(),checks[mode])

def sheet(name,rows):
    w=400
    canvas=Image.new('RGB',(4*w+50,64+sum(row[-1]+44 for row in rows)),'#101d2a')
    d=ImageDraw.Draw(canvas)
    for i,label in enumerate(variants):
        d.text((210+i*410,31),label,anchor='mm',font=ImageFont.load_default(size=24),fill='#77e4d0' if i==3 else 'white')
    y=64
    for mode,k,box,h in rows:
        d.text((12,y),mode+'    /    Hair '+palettes[k][0]+'    Eye '+palettes[k][1]+'    Skin '+palettes[k][2],
               fill='#bcd4e5',font=ImageFont.load_default(size=17))
        y+=28
        for i,l in enumerate(layers):
            panel=compose(l,mode,*palettes[k]).crop(box)
            panel=panel.resize((w,h),Image.Resampling.LANCZOS if mode=='Portrait' else Image.Resampling.NEAREST)
            tile=Image.new('RGB',(w,h),'#35475a')
            tile.paste(panel,mask=panel.getchannel('A'))
            canvas.paste(tile,(10+i*410,y))
        y+=h+16
    canvas.save(out/name)
sheet('portrait.png',[('Portrait',k,box,h) for k in range(2) for box,h in [((233,140,673,580),400),((378,360,588,465),200)]])
sheet('battle.png',[(s,k,box,h) for s,k in [('Idle',0),('Attack',1)] for box,h in [((2,0,142,126),360),((62,63,112,88),200)]])
(rep/'review.json').write_text(json.dumps(dict(changed=changed,colors=checks,head=head,hair=hair,states=states,
    palette=palettes,sprites=records),indent=2))
