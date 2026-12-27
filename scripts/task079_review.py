"""Offline review using only hash-matched CP018 and independently reloaded portrait pixels."""
import io
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image, ImageDraw
from task079_package import ROOT, A, R, PARENT, check, sha, digest, j, emit, save

out = A/'review'
bg = '#495f77'
pose = Path('artifacts/task078/review/img/pose_9040.png')
pose_link = '../../task078/review/img/pose_9040.png'
crops = dict(detail=(102,190,702,1024), face=(274,217,612,548),
             braids=(326,453,568,692), hand=(368,636,561,824), circle=(234,194,646,606))

def paper(im):
    canvas = Image.new('RGB', im.size, bg)
    canvas.paste(im, (0,0), im.getchannel('A'))
    return canvas

def png(img):
    b = io.BytesIO()
    img.save(b, format='PNG')
    return b.getvalue()

def compare(ims, circle=False):
    w,h = ims[0].size
    strip = Image.new('RGB',(2*w+12,h),'#101b28')
    mask = None
    if circle:
        mask = Image.new('L',(w*4,h*4))
        ImageDraw.Draw(mask).ellipse((0,0,w*4-1,h*4-1),255)
        mask = mask.resize((w,h),Image.Resampling.LANCZOS)
    for x,im in zip((0,w+12),ims,strict=True):
        assert im.size==(w,h)
        strip.paste(paper(im),(x,0),mask)
    return png(strip)

class CheckPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = {}
        self.links = {}
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        assert tag not in ('script','iframe','base','object')
        for key in ('href','src'):
            if key not in d:continue
            url = d[key]
            assert ':' not in url and not url.startswith(('/', '\\'))
            path = (out/url).resolve(strict=True).relative_to(ROOT)
            assert path.is_relative_to(A) or path==pose or path==R/'verification.json'
            self.links[url] = sha(path)
            if tag=='img':
                assert d['alt']
                with Image.open(check(path)) as im:
                    im.load()
                    self.images[url] = im.size

def main():
    verification = j(R/'verification.json')
    ref = j(R/'reference.json')
    assert verification['status']=='OFFLINE_VERIFIED'
    assert ref['parent']==verification['parentIdentity']==PARENT
    assert verification['identity']==j(R/'build.json')['identity']
    assert sha(pose)==j('reports/task078/assembly.json')['examples']['S2:9040']['sha256']
    for path,h in verification['outputs'].items():assert sha(Path(path))==h
    for row in ref['references'].values():assert sha(Path(row['image']))==row['sha256']
    images = [Image.open(check(p)).convert('RGBA') for p in (A/'source.png',out/'reloaded.png')]
    assert [digest(im.tobytes()) for im in images]==[verification['meshParent'],verification['meshCandidate']]
    sim = ref['simulated']
    thumb = lambda im,sz,box:im.resize(sz,Image.Resampling.LANCZOS,box=tuple(box))
    files = {key+'.png':compare([im.crop(box) for im in images]) for key,box in crops.items() if key!='circle'}
    files['circle.png'] = compare([thumb(im,(96,96),crops['circle']) for im in images], True)
    files['assignment.png'] = compare([thumb(im,tuple(sim['size']),sim['box1024']) for im in images])
    files['portrait.png'] = png(paper(images[1].crop(crops['detail'])).resize((300,417),Image.Resampling.LANCZOS))
    files['index.html'] = page.replace('@SHA@',verification['identity']).replace('@POSE@',pose_link).encode('utf8')
    for name,data in files.items():
        if (out/name).exists():assert sha(out/name)==digest(data),name
    for name,data in files.items():emit(out/name,data)
    parser = CheckPage()
    parser.feed(check(out/'index.html').read_text('utf8'))
    parser.close()
    assert len(parser.images)==12 and 'selected.png' not in page
    assert parser.images['assignment.png']==(88,43) and parser.images['circle.png']==(204,96)
    assert parser.images['style-mage.png']==parser.images['style-bishop.png']==(512,512)
    save('review',dict(parent=PARENT,candidate=verification['identity'],inputs=[verification['meshParent'],verification['meshCandidate']],
        background=bg,cropsTopDown=crops,assignment=sim,linksSHA256=parser.links,imageSizes=parser.images,
        index=sha(out/'index.html'),check='HTMLParser local links, all image decodes, matched mesh RGBA, no browser or game'))
    print('Local links',len(parser.links),'images',len(parser.images),'matched',verification['identity'])

page = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
<title>Alissa · CP018 专像对照</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;max-width:920px;padding:22px 18px;background:#101b28;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",sans-serif}
h1,h2,p,figure{margin:0}h1{font:normal 32px/1.15 Georgia,serif}h2{font-size:18px;margin-bottom:10px}
header,.row,.labels{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{margin-bottom:14px}small,figcaption,p,footer{color:#b7c9db;font-size:14px}strong,small,a{color:#f6ce8f}
a{text-decoration-thickness:1px;text-underline-offset:4px}img{max-width:100%;height:auto;display:block;margin:auto}
section,details,footer{border-top:1px solid #34465a;margin-top:20px;padding-top:16px}
.hero{max-width:748px;margin:auto}.labels>*{text-align:center;flex:1}.labels{margin-bottom:6px}
figcaption{text-align:center;margin:7px 0 3px}.row>*{min-width:0;flex:1}.center{text-align:center;margin:9px auto}
.grid{display:grid;gap:14px;grid-template-columns:1fr 1fr}.small figure{display:flex;flex-direction:column;align-items:center;justify-content:center}
.small{padding:12px 0;align-items:center}.small img{margin:0}.small b{font-size:13px;margin-bottom:5px}
.full img{background:#495f77}.battle{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:568px;margin:0 auto 10px}
.battle img{height:clamp(160px,44vw,310px);object-fit:contain;width:100%}summary{cursor:pointer;color:#f6ce8f}
code{overflow-wrap:anywhere;color:#b7c9db;font-size:12px}footer{margin-bottom:22px}
@media(max-width:640px){body{padding:12px 10px;font-size:14px}.grid{grid-template-columns:1fr}h1{font-size:26px}header small,figcaption{font-size:12px}.row{gap:5px}}
</style>
<header><h1>Alissa <small>／ 专像</small></h1><small>079　离线审图 · 待人审</small></header>
<main>
<figure class="hero">
<div class="labels"><b>CP018 原图</b><strong>推荐稿 · 候选包回读</strong></div>
<a href="detail.png"><img src="detail.png" width="1212" height="834" alt="左侧为原专像，右侧为重绘的栗棕双辫、蓝披肩和握扣手套"></a>
<figcaption>角色详情模拟 · 同一网格、裁区和底色 · 点击放大　<a href="../source.png">原图全幅</a>　<a href="reloaded.png">回读全幅</a></figcaption>
</figure>
<p class="center">保留原有目光和服装。可先看额带三角纹的细金边，再看金扣向两肩展开的深蓝褶影。</p>
<section><h2>缩小后还能认出她吗</h2>
<div class="grid small">
<figure><b>原图　　　回读</b><img src="circle.png" alt="96 像素圆形模拟，左原右新"><figcaption>96 px 圆形模拟 · 自选裁区</figcaption></figure>
<figure><b>原　　新</b><img src="assignment.png" alt="任务分派几何模拟，左原右新"><figcaption>38 × 43 · 任务分派预制几何模拟</figcaption></figure>
</div>
<p>任务分派图按 94 × 88 的头像区域与遮罩估算，假定整图拉伸。编队和详情的实际裁区、缩放及专像调用尚未确认。</p></section>
<section><h2>局部对照　<small>每组左为 CP018，右为回读</small></h2>
<figure><a href="face.png"><img src="face.png" alt="双眼、头骨与发流"></a><figcaption>保留眉眼角度，分段画出发丝高光，给下眼缘加一点暖色反光。</figcaption></figure>
<div class="grid">
<figure><a href="braids.png"><img src="braids.png" alt="双辫和领口"></a><figcaption>辫股交叠与领口投影。辫尾纹理仍稍规整。</figcaption></figure>
<figure><a href="hand.png"><img src="hand.png" alt="金扣、指节与皮革"></a><figcaption>指节压住金扣，区分皮革和金属的反光。</figcaption></figure></div></section>
<section><h2>同一角色 · 战斗素材未改</h2>
<div class="battle full">
<figure><img src="portrait.png" alt="候选包专像缩图"><figcaption>回读专像</figcaption></figure>
<figure><a href="@POSE@"><img src="@POSE@" alt="Task078 Alissa 法师离线组装"><figcaption>Task078 法师 · 离线组装</figcaption></a></figure>
</div>
<p>棕发、额带和双辫相符。法袍与法杖随职业出现。战斗示例的眼睛偏冷，专像原有的棕瞳保留，实机色差待核。</p></section>
<section><h2>CP018 画风参照　<small>同画布比例 · 离线合成</small></h2>
<div class="row full">
<figure><a href="style-mage.png"><img src="style-mage.png" alt="已接受的女性法师"></a><figcaption>法师</figcaption></figure>
<figure><a href="reloaded.png"><img src="reloaded.png" alt="等比显示候选包全图"></a><figcaption>Alissa · 回读</figcaption></figure>
<figure><a href="style-bishop.png"><img src="style-bishop.png" alt="已接受的女性主教"></a><figcaption>主教</figcaption></figure>
</div></section>
<details><summary>检查深浅底与多级贴图 · 左原右新</summary><img src="mips.png" alt="实际解码的 mip 2 至 5 局部放大对照">
<p>细亮线在 BC3 下略有色阶，缩小时优先看眼形与发色。图中未模拟游戏材质及自动选层。</p></details>
<footer>仅供本地审阅 · 未部署，未启动游戏 · <a href="../../../reports/task079/verification.json">独立验证记录</a><br>
候选包 SHA-256　<code>@SHA@</code></footer></main></html>"""

if __name__=='__main__':main()
