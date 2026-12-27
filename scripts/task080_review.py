"""Create the local A/B/C contact sheets and page entirely in memory."""
from html import escape
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

PAPER = '#495f77'
PAGE = '#101b28'
FACE = (270, 213, 612, 570)
SAMPLE = Image.Resampling.LANCZOS


def paper(im):
    rgb = Image.new('RGB', im.size, PAPER)
    rgb.paste(im, (0, 0), im.getchannel('A'))
    return rgb


def strip(labels, panels):
    """RGB panels in source order. Labels are separate from all sampled pixels."""
    w, h = panels[0].size
    board = Image.new('RGB', ((w + 12) * len(panels) - 12, h + 36), PAGE)
    font = ImageFont.load_default(size=18)
    draw = ImageDraw.Draw(board)
    for i, (name, panel) in enumerate(zip(labels, panels, strict=True)):
        assert panel.size == (w, h) and panel.mode == 'RGB'
        x = i * (w + 12)
        draw.text((x + w // 2, 17), name, font=font, anchor='mm', fill='#f2e1c2')
        board.paste(panel, (x, 36))
    out = BytesIO()
    board.save(out, format='PNG')
    return out.getvalue()


def build(images, config, verdict):
    box = config['cropsTopDown']
    assignment = config['assignment']
    assert config['background'] == PAPER and tuple(assignment['size']) == (38, 43)
    assert tuple(box['detail']) == (102, 190, 702, 1024)
    assert tuple(box['circle']) == (234, 194, 646, 606)
    for key in ('A', 'B', 'C', 'original', 'reloaded'):
        assert images[key].size == (1024, 1024) and images[key].mode == 'RGBA'
    originals = [images[k] for k in 'ABC']
    mask = Image.new('L', (384, 384))
    ImageDraw.Draw(mask).ellipse((0, 0, 383, 383), 255)
    mask = mask.resize((96, 96), SAMPLE)

    def tiny(im):
        tile = Image.new('RGB', (96, 159), PAGE)
        circle = im.resize((96, 96), SAMPLE, box=tuple(box['circle']))
        task = im.resize((38, 43), SAMPLE, box=tuple(assignment['box1024']))
        tile.paste(paper(circle), (0, 0), mask)
        tile.paste(paper(task), (29, 116))
        return tile

    daily = [paper(im.crop(box['detail'])).resize((300, 417), SAMPLE) for im in originals]
    faces = [paper(im.crop(FACE)) for im in originals]
    # A common crop across the original illustration and all three studies.
    identity = [paper(im.crop(box['detail'])).resize((200, 278), SAMPLE)
                for im in [images['original'], *originals]]
    chibi = Image.new('RGB', (200, 278), PAPER)
    pose = paper(images['pose'])
    pose.thumbnail(chibi.size, SAMPLE)
    chibi.paste(pose, ((200 - pose.width) // 2, (278 - pose.height) // 2))
    style = [paper(images[k]).resize((200, 200), SAMPLE)
             for k in ('mage', 'A', 'B', 'C', 'bishop')]
    return {
        'daily.png': strip('ABC', daily),
        'faces.png': strip('ABC', faces),
        'small.png': strip('ABC', [tiny(im) for im in originals]),
        'identity.png': strip(('Original', 'A', 'B', 'C', 'Chibi'), [*identity, chibi]),
        'style.png': strip(('Mage', 'A', 'B', 'C', 'Bishop'), style),
        'compression.png': strip(('A', 'A / BC3'), [faces[0], paper(images['reloaded'].crop(FACE))]),
        'index.html': HTML.replace('@VERDICT@', escape(verdict)).encode('utf-8'),
    }


HTML = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
<title>艾莉莎 · 三稿对照</title>
<style>
*{box-sizing:border-box}
body{margin:auto;padding:22px 14px 46px;max-width:1078px;background:#101b28;color:#ecf0f4;font:15px/1.65 "Microsoft YaHei",sans-serif}
header,nav{max-width:924px;margin:auto;display:flex;justify-content:space-between;align-items:center;gap:12px}
h1,h2,p,figure{margin:0}h1{font-size:23px;font-weight:500}h1 i{font:normal 30px Georgia,serif;margin-right:12px}
header span,figcaption,p{color:#bfd0de;font-size:14px}header span{text-align:right}
img{display:block;max-width:100%;height:auto;margin:auto}
a,summary{color:#f2d7aa;text-underline-offset:4px}a:hover,summary:hover{color:white}
nav a{flex:1;text-align:center;padding:8px 0}
section,details{border-top:1px solid #354457;margin-top:22px;padding-top:16px}
h2{font-size:18px;font-weight:500}h2 span{font-size:14px;color:#b1c4d5;margin-left:10px}
figcaption{text-align:center;margin-top:8px}summary{cursor:pointer;font-size:17px}
details p{white-space:pre-line;max-width:48em;margin-top:12px;color:#ecf0f4;font-size:15px}
@media(max-width:590px){body{padding:14px 8px 32px}header span,figcaption,nav a{font-size:12px}h1 i{display:block;font-size:22px}h1{font-size:17px}h2 span{display:block;margin:0}nav{gap:4px}}
</style>
</head>
<body>
<header><h1><i>Alissa</i>艾莉莎</h1><span>080　专像选稿<br>未压缩三稿 · 离线模拟</span></header>
<main>
<figure>
<a href="daily.png"><img src="daily.png" width="924" height="453" alt="日常立绘，左 A、中 B、右 C"></a>
<nav aria-label="原尺寸透明 PNG"><a href="../../task079/selected.png">A　全幅</a><a href="../B.png">B　全幅</a><a href="../C.png">C　全幅</a></nav>
<figcaption>日常立绘每列 300 × 417，点击对照图可查看原尺寸。全幅为 1024 × 1024 透明 PNG。</figcaption>
</figure>
<section>
<h2>面部近景<span>同一画布坐标 · 每列 342 × 357</span></h2>
<a href="faces.png"><img src="faces.png" width="1050" height="393" alt="A、B、C 相同裁框的发带、眉眼、下颌和辫根"></a>
</section>
<section>
<h2>小头像<span>固定裁框与采样</span></h2>
<figure>
<a href="small.png"><img src="small.png" width="312" height="195" alt="三稿上排为 96 像素圆形头像，下排为 38 乘 43 任务分派头像"></a>
<figcaption>上排为 96 px 圆形模拟。下排按任务分派预制遮罩模拟 38 × 43 小像，假定整图拉伸。实际界面裁切待核。</figcaption>
</figure>
</section>
<section>
<h2>身份参照<span>左端为原版专像，右端为未改动的 Q 版法师离线组装</span></h2>
<a href="identity.png"><img src="identity.png" width="1048" height="314" alt="原版艾莉莎、A、B、C、Task078 战斗小人"></a>
</section>
<section>
<h2>画风参照<span>CP018 女性法师与主教 · 全画布等比缩放</span></h2>
<a href="style.png"><img src="style.png" width="1048" height="236" alt="法师离线合成、A、B、C、主教离线合成"></a>
</section>
<section>
<h2>压缩参照<span>仅看 Task079 的 A 稿</span></h2>
<figure>
<a href="compression.png"><img src="compression.png" width="696" height="393" alt="左为未压缩的 A 稿，右为上轮 A 稿封包后回读"></a>
<figcaption>左侧为 A 原稿，右侧为 A 的 BC3 回读。上方三稿对照均使用压缩前图像，B 与 C 尚未封包。</figcaption>
</figure>
</section>
<details><summary>独立审图后展开 Codex 的判断</summary><p>@VERDICT@</p></details>
</main>
</body>
</html>"""
