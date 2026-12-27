"""Pure in-memory review of the selected portrait and its disk readback.

The caller owns all paths, input authentication and file writes. Crop, label
and resampling conventions follow the Task079/080 review sheets.
"""
from io import BytesIO
import re

from PIL import Image, ImageChops, ImageDraw, ImageFont

PAPER, PAGE = '#495f77', '#101b28'
DETAIL = (102, 190, 702, 1024)
FACE = (270, 213, 612, 570)
CIRCLE = (234, 194, 646, 606)
FEATURES = ((294, 340, 614, 540), (290, 620, 610, 820), (260, 824, 580, 1024))
EDGES = ((409, 262, 653, 562), (118, 748, 362, 1024))
BACKS = ((45, 55, 69), (235, 229, 212))
L = Image.Resampling.LANCZOS


def paper(im, bg=PAPER):
    panel = Image.new('RGB', im.size, bg)
    panel.paste(im, (0, 0), im.getchannel('A'))
    return panel


def stack(im, crops, bg=PAPER):
    tiles = [paper(im.crop(box), bg) for box in crops]
    panel = Image.new('RGB', (tiles[0].width, sum(t.height for t in tiles) + 8*(len(tiles)-1)), PAGE)
    y = 0
    for tile in tiles:
        panel.paste(tile, (0, y))
        y += tile.height + 8
    return panel


def strip(labels, panels):
    w, h = panels[0].size
    board = Image.new('RGB', ((w + 12) * len(panels) - 12, h + 36), PAGE)
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=18)
    for i, (name, panel) in enumerate(zip(labels, panels, strict=True)):
        assert panel.size == (w, h) and panel.mode == 'RGB'
        x = i * (w + 12)
        assert draw.textlength(name, font=font) <= w
        draw.text((x + w // 2, 17), name, font=font, anchor='mm', fill='#f2e1c2')
        board.paste(panel, (x, 36))
    buf = BytesIO()
    board.save(buf, 'PNG')
    return buf.getvalue()


def build(images, config, identity):
    assert re.fullmatch('[0-9a-f]{64}', identity)
    assert config['background'] == PAPER
    assert tuple(config['cropsTopDown']['detail']) == DETAIL
    assert tuple(config['cropsTopDown']['circle']) == CIRCLE
    cols = [images[k] for k in ('original', 'B', 'reloaded')]
    for im in [*cols, images['A']]:
        assert im.mode == 'RGBA' and im.size == (1024, 1024)
        assert im.getchannel('A').tobytes() == cols[0].getchannel('A').tobytes()
    daily = [paper(im.crop(DETAIL)).resize((300, 417), L) for im in cols]
    faces = [paper(im.crop(FACE)) for im in cols]
    tiny = []
    mask = Image.new('L', (384, 384))
    ImageDraw.Draw(mask).ellipse((0, 0, 383, 383), 255)
    mask = mask.resize((96, 96), L)
    for im in cols:
        tile = Image.new('RGB', (96, 96), PAGE)
        tile.paste(paper(im.resize(tile.size, L, box=CIRCLE)), (0, 0), mask)
        tiny.append(tile)
    before, after = [stack(im, FEATURES) for im in cols[1:]]
    error = ImageChops.difference(before, after)
    r, g, b = error.split()
    peak = ImageChops.lighter(r, ImageChops.lighter(g, b))
    delta = peak.point(lambda x: min(255, x*4)).convert('RGB')
    edges = [stack(im, EDGES, color) for color in BACKS for im in cols[1:]]
    main = ('CP018', '080 / B', '081 / BC3')
    return {
        'daily.png': strip(main, daily),
        'faces.png': strip(main, faces),
        'circle.png': strip(main, tiny),
        'history.png': strip(('079 / A', *main[1:]), [paper(images['A'].crop(FACE)), *faces[1:]]),
        'compression.png': strip(('080 / B', '081 / BC3', 'Max |RGB| x4'), [before, after, delta]),
        'edges.png': strip(('B / Dark', 'BC3 / Dark', 'B / Light', 'BC3 / Light'), edges),
        'index.html': HTML.replace('@SHA@', identity).encode('utf8'),
    }


def validate(images, config, files):
    """Decode every strip and check its labels and panels at fixed pixel offsets."""
    assert __debug__ and config['background'] == '#495f77'
    standard = ['CP018', '080 / B', '081 / BC3']
    spec = {
        'daily': (300, 417, standard),
        'faces': (342, 357, standard),
        'circle': (96, 96, standard),
        'history': (342, 357, ['079 / A', '080 / B', '081 / BC3']),
        'compression': (320, 616, ['080 / B', '081 / BC3', 'Max |RGB| x4']),
        'edges': (244, 584, ['B / Dark', 'BC3 / Dark', 'B / Light', 'BC3 / Light']),
    }
    assert set(files) == {'index.html', *(key+'.png' for key in spec)}
    panels = {}
    for key, (w, h, labels) in spec.items():
        board = Image.open(BytesIO(files[key+'.png']))
        board.load()
        assert board.mode == 'RGB' and board.size == (len(labels)*(w+12)-12, h+36)
        for i, label in enumerate(labels):
            x = i*(w+12)
            head = Image.new('RGB', (w, 36), (16, 27, 40))
            ImageDraw.Draw(head).text((w//2, 17), label, anchor='mm',
                font=ImageFont.load_default(size=18), fill=(242, 225, 194))
            assert head.tobytes() == board.crop((x, 0, x+w, 36)).tobytes(), (key, label)
            panels[key, i] = board.crop((x, 36, x+w, board.height))

    def flat(im, color=(73, 95, 119)):
        return Image.composite(im.convert('RGB'), Image.new('RGB', im.size, color), im.getchannel('A'))

    def equal(im, target):
        assert im.mode == target.mode and im.size == target.size and im.tobytes() == target.tobytes()

    mask = Image.new('L', (384, 384))
    ImageDraw.Draw(mask).ellipse((0, 0, 383, 383), fill=255)
    mask = mask.resize((96, 96), Image.Resampling.LANCZOS)
    for i, name in enumerate(('original', 'B', 'reloaded')):
        im = images[name]
        full = flat(im)
        equal(panels['daily', i], full.crop(config['cropsTopDown']['detail']).resize((300, 417), L))
        equal(panels['faces', i], full.crop((270, 213, 612, 570)))
        tiny = im.resize((96, 96), L, box=tuple(config['cropsTopDown']['circle']))
        equal(panels['circle', i], Image.composite(flat(tiny), Image.new('RGB', (96, 96), PAGE), mask))
        equal(panels['history', i], (full if i else flat(images['A'])).crop((270, 213, 612, 570)))
        if i:
            for n, crop in enumerate(FEATURES):
                equal(panels['compression', i-1].crop((0, n*208, 320, n*208+200)), full.crop(crop))
            for j, color in enumerate(BACKS):
                edge = panels['edges', i-1+j*2]
                equal(edge.crop((0, 0, 244, 300)), flat(im.crop(EDGES[0]), color))
                equal(edge.crop((0, 308, 244, 584)), flat(im.crop(EDGES[1]), color))
    errors = ImageChops.difference(panels['compression', 0], panels['compression', 1])
    expected = bytes(min(255, 4*max(pixel)) for pixel in errors.get_flattened_data())
    assert all(channel.tobytes() == expected for channel in panels['compression', 2].split())
    assert images['mips'].size == (740, 1020)
    assert files['index.html'].decode('utf8').count('CP018 原版') >= 1
    return dict(checkedPanels=len(panels), labels={k:v[2] for k,v in spec.items()},
                labelPixelsMatch=True, sourcePixelsMatch=True, background=PAPER,
                dailyCrop=DETAIL, faceCrop=FACE, circleCrop=CIRCLE, resize='LANCZOS',
                errorCrops=FEATURES, edgeCrops=EDGES, edgeBackgrounds=BACKS,
                difference='max(abs(RGB_B - RGB_BC3)) after background compositing, x4 clamped to 255')


HTML = """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
<title>艾莉莎 · B 稿封包审图</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:20px 14px 44px;max-width:1078px;background:#101b28;color:#edf1f6;font:15px/1.65 "Microsoft YaHei",sans-serif}
header,.hero{max-width:924px;margin:auto}header,.labels{display:flex;align-items:center;justify-content:space-between;gap:12px}
h1,h2,p,figure{margin:0}h1{font-size:21px;font-weight:500}h1 i{font:normal 30px Georgia,serif;margin-right:12px}
header span,figcaption,p,footer{color:#b9cbdd;font-size:14px}header span{text-align:right}
img{display:block;max-width:100%;height:auto;margin:auto}a,summary{color:#f2d7aa;text-underline-offset:4px}a:hover,summary:hover{color:white}
.labels{margin-top:6px}.labels>*{flex:1;text-align:center}section,details,footer{border-top:1px solid #354457;margin-top:22px;padding-top:14px}
h2{font-size:18px;font-weight:500}h2 span{font-size:14px;color:#b1c4d5;margin-left:10px}
figcaption{text-align:center;margin-top:7px}summary{cursor:pointer;font-size:17px}details p{margin:6px 0 10px}
code{overflow-wrap:anywhere;font-size:12px}
@media(max-width:620px){body{padding:12px 8px 32px}header span,figcaption,.labels{font-size:12px}h1 i{display:block;font-size:23px}h1{font-size:16px}h2 span{display:block;margin:0}.labels{gap:3px}}
</style></head>
<body>
<header><h1><i>Alissa</i>艾莉莎 · B 稿封包审图</h1><span>Task081　离线模拟<br>未部署 · 待目视验收</span></header>
<main>
<figure class="hero">
<a href="daily.png"><img src="daily.png" width="924" height="453" alt="左为 CP018 原版，中为 Task080 B 稿，右为 Task081 包内回读"></a>
<div class="labels"><span>CP018 原版</span><span>Task080 B 稿</span><span>Task081 包内回读</span></div>
<figcaption>日常立绘模拟 · 每列 300 × 417 · <a href="reloaded.png">查看 1024 × 1024 透明回读原图</a></figcaption>
</figure>
<section><h2>脸部近景<span>原版、选定 B 稿、回读 · 同一裁区，原始像素</span></h2>
<a href="faces.png"><img src="faces.png" width="1050" height="393" alt="同一裁框检查额带、刘海、眉眼、鼻唇、下颌和辫根"></a></section>
<section><h2>圆形头像<span>每列 96 px · 同一裁区缩放，实际界面裁切待核</span></h2>
<a href="circle.png"><img src="circle.png" width="312" height="132" alt="从左到右为 CP018 原版、B 稿、候选回读"></a></section>
<section><h2>BC3 压缩差异<span>眼缘与发丝、胸扣与手套、衣料与腰带</span></h2>
<p>左为 B 稿，中为回读。右列是合底后逐像素最大的 RGB 通道绝对差，放大四倍。越亮代表误差越大。</p>
<a href="compression.png"><img src="compression.png" width="984" height="652" alt="选定 B 稿与包内回读的三组局部及其灰度误差图"></a></section>
<details><summary>深浅底边缘 · 发梢与颈侧、披肩与袖口</summary>
<p>每组左为 B 稿，右为回读。注意轮廓、透明交界处和负形。</p>
<a href="edges.png"><img src="edges.png" width="1012" height="620" alt="深底与浅底分别对照 B 稿和回读边缘"></a></details>
<details><summary>实际解码的 mip 2–5 · 深浅底</summary>
<p>左组 CP018，右组 Task081。使用相同裁区放大比较，游戏材质和选层行为仍待实机确认。</p>
<a href="mips.png"><img src="mips.png" width="740" height="1020" alt="两包实际 mip 层对照"></a></details>
<details><summary>选稿核对 · 历史 A、选定 B、包内回读</summary>
<p>仅在此处以 Task079 的 A 稿作历史参照。可比较眼睛开度、眼睑与虹膜关系，以及鼻尖和唇线。</p>
<a href="history.png"><img src="history.png" width="1050" height="393" alt="历史 A 稿、选定 B 稿、Task081 回读"></a></details>
</main>
<footer>仅供本地审阅 · 候选六文件整体 SHA-256<br><code>@SHA@</code></footer>
</body></html>"""
