"""Bounded Face01 inspection. Keep head templates in memory for context only."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import struct
import sys

import UnityPy
import texture2ddecoder
from PIL import Image, ImageChops, ImageDraw
from UnityPy.helpers.MeshHelper import MeshHandler

root = Path(__file__).resolve().parents[1]
out = root / 'artifacts/task021'
report = root / 'reports/task021'
preview_v2 = '--preview-v2' in sys.argv
game = Path(json.loads((root / 'reports/task020/deployment-proposal.json').read_text())['target']).parent
sources = json.loads((root / 'reports/task013/containers/sources.json').read_text())
files = {}
for index in (1, 2):
    entry = sources[index]
    data = (game / entry['file']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == entry['sha256']
    files[index] = UnityPy.load(data).file

objects = files[2].objects
face = objects[7468].get_raw_data()
assert len(face) == 240 and objects[7468].parse_monobehaviour_head().m_Name == 'Face01'
assert struct.unpack_from('<iqii', face, 92) == (0, 3343, 0, 5)
portrait = [struct.unpack_from('<iq', face, 112 + 12*i) for i in range(5)]
assert portrait == [(0, i) for i in (0, 2130, 1896, 2197, 1438)]
mono = objects[11300].get_raw_data()
assert struct.unpack_from('<i', mono, 32)[0] == 2
refs = [struct.unpack_from('<iq', mono, 36 + 12*i) for i in range(6)]
assert refs == [(0, i) for i in (6114, 5827, 3697, 2682, 3792, 3458)]
textures = {}
records = {}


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
        assert t.m_TextureFormat == 12 and stream.path == f'sharedassets{index}.assets.resS'
        with (game / stream.path).open('rb') as file:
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
    image.putalpha(ImageChops.multiply(image.getchannel('A'), mask))
    image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    records[pid] = dict(file=index, name=s.m_Name, texture=tid, atlas=s.m_SpriteAtlas.m_PathID,
                        size=image.size, translation=[x,y], bbox=image.getbbox())
    return image


layers = {pid: sprite(2, pid) for _, pid in portrait if pid}
states = {}
for _, state in refs[2:]:
    go = objects[state].read()
    parent = go.m_Component[0].component.deref_parse_as_object()
    rows = []
    for child in parent.m_Children:
        tr = child.deref_parse_as_object()
        for component in tr.m_GameObject.deref_parse_as_object().m_Component:
            renderer = component.component.deref()
            if renderer.type.name != 'SpriteRenderer':
                continue
            d = renderer.read()
            pid = d.m_Sprite.m_PathID
            layers[pid] = sprite(2, pid)
            rows.append(dict(renderer=renderer.path_id, sprite=pid, order=d.m_SortingOrder,
                             eye=renderer.path_id in (6114,5827),
                             xy=[tr.m_LocalPosition.x,tr.m_LocalPosition.y]))
    states[go.m_Name] = sorted(rows, key=lambda row: row['order'])

out.mkdir(exist_ok=True)
report.mkdir(exist_ok=True)
for pid, layer in layers.items():
    if not preview_v2:
        layer.save(out / f'{pid}_original.png')
    x, y = records[pid]['translation']
    left, top, right, bottom = layer.getbbox()
    blocks = Counter(((u+x)//4, (layer.height-1-v+y)//4)
                     for u in range(left, right) for v in range(top, bottom)
                     if layer.getpixel((u,v))[3] >= 128)
    records[pid]['opaque_blocks_before_guards'] = sum(n == 16 for n in blocks.values())


def tint(image, color):
    return ImageChops.multiply(image, Image.new('RGBA', image.size, color))


review = (out / '1896_reloaded.png').exists()
sheet = Image.new('RGB', (960, 790 if review else 395), '#233445')
cases = [
    ((1796,1862,2423),'#ffe1d4','#be8976'),
    ((1796,1862,2423),'#9e6a4d','#75462f'),
    ((1751,2171,1556),'#ffe1d4','#be8976')]
for index, (head, skin, shade) in enumerate(cases * (2 if review else 1)):
    row, col = divmod(index,3)
    canvas = Image.new('RGBA', (1024,1024))
    def add(im, color='white'):
        canvas.alpha_composite(tint(im.resize(canvas.size, Image.Resampling.LANCZOS),color))
    add(sprite(1,head[0]),skin)
    add(sprite(1,head[1]),shade)
    if col != 2:
        add(Image.open(root / 'artifacts/task018/2052_original.png'),shade)
    add(sprite(1,head[2]))
    for pid in (2130,1896,2197,1438):
        layer = Image.open(out / '1896_reloaded.png') if row and pid == 1896 else layers[pid]
        if preview_v2 and pid == 1896:
            layer = Image.open(out / '1896_reloaded.png')
        if preview_v2 and row and pid in (2130,2197):
            layer = Image.open(out / 'candidate-v2' / f'{pid}_reloaded.png')
        eye_color = ('#12b900','#4ca3ef','#b57535')[col] if preview_v2 else '#12b900'
        add(layer, eye_color if pid == 1896 else 'white')
    if col != 2:
        for pid in (1308,1342):
            add(Image.open(root / f'artifacts/task018/{pid}_original.png'))
    if index == 0 and not review:
        reference = Image.new('RGB',(512,512),'#233445')
        head_crop = canvas.crop((250,105,762,617))
        reference.paste(head_crop,mask=head_crop)
        reference.save(out / 'reference.png')
    crop = canvas.crop((256,100,736,692)).resize((320,395))
    sheet.paste(crop,(320*col,395*row),crop)
    if col == 0 and review:
        if row == 0:
            eyes = Image.new('RGB',(800,400),'#233445')
        detail = canvas.crop((382,384,582,434)).resize((800,200))
        if preview_v2:
            if not row:
                eyes = Image.new('RGB',(840,920),'#233445')
            detail = canvas.crop((378,360,588,475)).resize((840,460))
            eyes.paste(detail,(0,460*row),detail)
            continue
        eyes.paste(detail,(0,200*row),detail)
if preview_v2:
    eyes.save(out / 'candidate-v2/eyes.png')
    sheet.save(out / 'candidate-v2/comparison.png')
    sys.exit(0)
if review:
    eyes.save(out / 'eyes.png')
    battle = Image.new('RGBA',(960,400),'#ffe1d4')
    for col, state in enumerate(['Idle','Attack']):
        for row in range(2):
            panel = Image.new('RGBA',(60,25),'#ffe1d4')
            for layer in states[state]:
                pid = layer['sprite']
                im = layers[pid]
                if layer['eye']:
                    if row:
                        im = Image.open(out / f'{pid}_reloaded.png')
                    im = tint(im,'#12b900')
                x,y = layer['xy']
                panel.alpha_composite(im,(round(24+x*100-im.width/2),round(117-y*100-im.height/2)))
            battle.paste(panel.resize((480,200),Image.Resampling.NEAREST),(480*col,200*row))
    battle.save(out / 'battle-eyes.png')
sheet.save(out / ('comparison.png' if review else 'head-context.png'))
(report / 'mapping.json').write_text(json.dumps(dict(face=7468, portrait=portrait, prefab=3343,
    mono=11300, states=states, sprites=records),indent=2),encoding='utf-8')
