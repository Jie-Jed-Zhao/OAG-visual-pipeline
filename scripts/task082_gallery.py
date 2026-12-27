"""Task082 contact sheets. All inputs and outputs are in memory."""
from io import BytesIO
from html.parser import HTMLParser
from PIL import Image,ImageDraw,ImageFont
import re

ORDER=('01','02','04','05','06','03')
ZH=dict(zip(ORDER,('达瑞尔','弥砂莎 · 有印记','塞琳','艾兰','艾莉莎 · B','弥砂莎 · 无印记')))
EN=dict(zip(ORDER,('Daryl','Misasa / Mark','Selene','Elan','Alissa / B','Misasa / No mark')))
VERSIONS=('original','selected','reloaded')
COLUMNS=('CP018','Art','082 / BC3')
PAPER='#495f77'
PAGE='#101b28'
DARK,LIGHT='#233041','#eee7d6'
LABEL='#f4dfb6'
GAP,HEAD=12,34
L=Image.Resampling.LANCZOS
# Daily portrait cells share one scale and baseline. A horizontal shift moves
# unused margins, never the art within one person's original/selected/readback.
def daily_box(img):
    x0,y0,x1,y1=img.getbbox()
    x=(x0+x1)//2
    assert x0>=x-396 and x1<=x+396 and y0>=112 and y1==1024
    return x-396,112,x+396,1024

def name(k):
    return k+'   '+EN[k]

def flat(im,bg=PAPER):
    tile=Image.new('RGB',im.size,bg)
    tile.paste(im,(0,0),im.getchannel('A'))
    return tile

def daily(im,box,size=(396,456),color=PAPER):
    return flat(im.crop(box),color).resize(size,L)

def cirbox(k,faces):
    # Deliberately trim the ponytail in a round *icon* to keep the eye visible.
    x0,y0,x1,y1=faces[k]
    if k in ('02','03'):return (222,179,640,597)
    mid=(x0+x1)//2
    side=max(x1-x0,y1-y0)
    x=mid-side//2
    return x,y0,x+side,y0+side

def mask96():
    mask=Image.new('L',(384,384))
    ImageDraw.Draw(mask).ellipse((0,0,383,383),fill=255)
    return mask.resize((96,96),L)

def avatar(im,box):
    tile=Image.new('RGB',(96,96),PAGE)
    tile.paste(flat(im.resize((96,96),L,box=box)),(0,0),mask96())
    return tile

def battle(full,pose,box):
    panel=Image.new('RGB',(234,440),PAPER)
    panel.paste(daily(full,box,(198,228)),(18,0))
    panel.paste(PAGE,(0,228,234,236))
    mini=pose.crop(pose.getbbox())
    mini.thumbnail((210,191),L)
    panel.paste(mini,((234-mini.width)//2,236+(204-mini.height)//2),mini)
    return panel

def sheet(n,items):
    assert len(items)%n==0
    w,h=items[0][1].size
    result=Image.new('RGB',(n*(w+GAP)-GAP,(len(items)//n)*(h+HEAD+GAP)-GAP),PAGE)
    draw=ImageDraw.Draw(result)
    for pos,(tag,im) in enumerate(items):
        assert im.size==(w,h) and im.mode=='RGB'
        x=pos%n*(w+GAP);y=pos//n*(h+HEAD+GAP)
        font=ImageFont.load_default(size=15 if w<150 else 17)
        assert draw.textlength(tag,font=font)<w
        draw.text((x+w//2,y+16),tag,font=font,fill=LABEL,anchor='mm')
        result.paste(im,(x,y+HEAD))
    stream=BytesIO()
    result.save(stream,'PNG')
    return stream.getvalue()

def build(images,faces,identity):
    assert re.fullmatch('[0-9a-f]{64}',identity)
    boxes={k:daily_box(images[k]['original']) for k in ORDER}
    files={}
    for k in ORDER:
        cols=[images[k][v] for v in VERSIONS]
        assert all(im.mode=='RGBA' and im.size==(1024,1024) for im in cols)
        assert all(im.getchannel('A').tobytes()==cols[0].getchannel('A').tobytes() for im in cols)
        assert all(0<=coord<=1024 for coord in faces[k])
        tags=[k+'   '+tag for tag in COLUMNS]
        files['daily'+k+'.png']=sheet(3,list(zip(tags,[daily(im,boxes[k]) for im in cols])))
        files['face'+k+'.png']=sheet(3,list(zip(tags,[flat(im.crop(faces[k])) for im in cols])))
        edges=[(k+'   '+tag+' / '+bg,daily(im,boxes[k],(297,342),color))
              for bg,color in [('Dark',DARK),('Light',LIGHT)] for tag,im in zip(('Art','BC3'),cols[1:])]
        files['edges'+k+'.png']=sheet(4,edges)
    files['overview.png']=sheet(3,[(name(k),daily(images[k]['reloaded'],boxes[k])) for k in ORDER])
    files['battle.png']=sheet(5,[(name(k),battle(images[k]['reloaded'],images[k]['pose'],boxes[k])) for k in ORDER[:5]])
    files['circles.png']=sheet(6,[(k+'  '+('CP018' if v=='original' else '082'),avatar(images[k][v],cirbox(k,faces)))
                                  for v in ('original','reloaded') for k in ORDER])
    # State identity, eye and mark at the same native coordinates in every column.
    files['states.png']=sheet(3,[(k+'   '+label,flat(images[k][v].crop((326,318,535,559))).resize((376,434),L))
                              for k in ('02','03') for label,v in zip(COLUMNS,VERSIONS)])
    files['index.html']=html(identity).encode('utf8')
    return files

def links(k):
    if k=='06':return ('../../task081/source.png','../../task080/B.png','06.png')
    return ('../source/'+k+'.png','../selected/'+k+'.png',k+'.png')

def fig(file,description):
    return f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{description}"></a><figcaption>{description}</figcaption></figure>'

def html(identity):
    gallery=''.join(f'<a href="#p{k}"><b>{k}</b> {ZH[k]}</a>' for k in ORDER)
    sections=[]
    for k in ORDER:
        refs=''.join(f'<a href="{url}">{label}</a>' for url,label in zip(links(k),['CP018 原版','选稿原图','包内回读']))
        note='继承 Task081 的 B 稿，原压缩数据保持不变。' if k=='06' else '独立静态专像'
        mip='' if k=='06' else f'<a class="mip" href="mip{k}.png">查看实际解码的 mip 对照</a>'
        sections.append(f"""
<section id="p{k}">
<div class="line"><h2><b>{k}</b>　{ZH[k]}</h2><a href="#top">返回总览 ↑</a></div>
<p>{EN[k]}　／　{note}</p>
{fig('daily'+k+'.png',k+'　左为 CP018 原版，中为压缩前选稿，右为 Task082 包内回读')}
<nav class="native" aria-label="{k} 全幅原图">{refs}</nav>
{fig('face'+k+'.png',k+'　脸部与发束 · 保持三列顺序和同一原图坐标')}
<details><summary>边缘与压缩检查</summary>
{fig('edges'+k+'.png',k+'　深、浅底两组，各组左为选稿，右为包内回读')}
{mip}</details></section>""")
    return """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
<title>固定队员 · 六张专像集中审图</title>
<style>
*{box-sizing:border-box}body{max-width:1260px;background:#101b28;color:#eef2f4;font:15px/1.68 "Microsoft YaHei",sans-serif;margin:auto;padding:18px 20px 44px}
h1,h2,figure,p{margin:0}h1{font-size:23px;font-weight:500}h2{font-size:20px;font-weight:500}header,.line{display:flex;align-items:center;gap:12px;justify-content:space-between}
small,p,figcaption,footer{color:#b9cad8;font-size:14px}small{text-align:right}b,summary,a{color:#f4dfb6}b{font:normal 20px Georgia,serif}
a{text-underline-offset:4px}a:hover,summary:hover{color:white}a:focus-visible,summary:focus-visible{outline:2px solid white}
img{display:block;margin:auto;max-width:100%;height:auto}section,footer{padding-top:16px;margin-top:24px;border-top:1px solid #37495a;scroll-margin-top:14px}
figure{margin-top:9px}figcaption{text-align:center;margin:6px auto}summary{cursor:pointer;padding:8px 0}details{margin-top:12px;border-top:1px solid #293d50}
nav{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:12px auto}nav a{text-decoration:none;padding:7px 2px;text-align:center;background:#1b2c3f;border-radius:4px}
nav b{font-size:16px}.native{grid-template-columns:repeat(3,1fr);max-width:880px}.native a{font-size:14px}.mip{display:block;text-align:center}
#opinion p{max-width:66em;margin:10px 0}code{overflow-wrap:anywhere;font-size:12px}
@media(max-width:840px){nav{grid-template-columns:repeat(3,1fr)}h1,h2{font-size:18px}body{padding:12px 8px 28px}small,figcaption,nav a,.native a{font-size:12px}p{font-size:13px}}
</style></head>
<body id="top">
<header><h1>固定队员 · 专像审图</h1><small>Task082　离线模拟<br>未部署 · 显示路径未验证</small></header>
<main>
<figure><a href="overview.png"><img src="overview.png" width="1212" height="992" alt="Task082 包内回读，第一排 01 达瑞尔、02 弥砂莎有印记、04 塞琳，第二排 05 艾兰、06 艾莉莎 B、03 弥砂莎无印记"></a>
<figcaption>五名队员与另列的 03 无印记版 · 同一缩放与下沿，保留每张专像完整轮廓。点击图片可查看原尺寸。</figcaption></figure>
<nav aria-label="跳到逐张对照">"""+gallery+"""</nav>
<p>页面中的 082 与 BC3 均为候选包回读，Art 为压缩前选稿。全幅链接保留 1024 × 1024 透明画布。日常图只裁去外围空白，每组前后同尺度、同裁区。</p>
<section><h2>小头像 · 96 px 圆形模拟</h2>"""+fig('circles.png','上排 CP018 原版，下排 Task082 包内回读。圆形裁区为模拟，实际界面待验证。')+"""</section>
<section><h2>弥砂莎 · 两种状态</h2>"""+fig('states.png','上排 02 有印记，下排 03 无印记 · 左为原版，中为选稿，右为回读。放大相同面颊区域。')+"""</section>
<section><h2>身份联检 · 五名队员</h2>"""+fig('battle.png','上排为包内静态专像，下排为 Task078 的 Q 版离线战斗示意。战斗资源未改，服装和武器可能随职业变化。')+"""</section>
""" + ''.join(sections) + """
<section id="opinion"><h2>审图意见与观察边界</h2>
<p>我建议先以日常图判断性格和整体轮廓，再放大查看细线。01 看单侧挑眉与围巾，02、03 看单眼与颊纹，04 看半睁眼和雀斑，05 看短发分组和胸甲，06 看 B 稿的眼睑开度及唇线。极小头像不宜单独用来判断印记、雀斑或细微表情。</p>
<p>达瑞尔和弥砂莎在 AA 中另有同图或对应链，运行时优先级未知。AA 与 DLC 原样保留。另获部署授权后，可从已有存档中可见的队员核对角色页与编队图。存档未覆盖的状态、其他界面选图与实机缩放均待核，无需转职、推进剧情或编辑存档。</p>
<p>建议按「编号＋部位＋意见」集中反馈。若整批均可保留，可直接确认无需返工。</p><a href="#top">返回总览 ↑</a></section></main>
<footer>仅供本地审图　·　候选包 SHA-256<br><code>""" + identity + """</code></footer></body></html>"""

class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs=[]
        self.imgs=[]
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        assert tag not in ('iframe','object','script','base')
        if 'id' in d:
            assert d['id'] not in self.ids
            self.ids.add(d['id'])
        if tag=='a':self.hrefs.append(d['href'])
        if tag=='img':
            self.imgs.append(d['src'])
            assert d.get('alt')

def validate(images,faces,files):
    """Independently reconstruct label and panel pixels from the checked images."""
    order=['01','02','04','05','06','03']
    names=['01   Daryl','02   Misasa / Mark','04   Selene','05   Elan','06   Alissa / B','03   Misasa / No mark']
    versions=['original','selected','reloaded']
    types=['CP018','Art','082 / BC3']
    info={}
    def compare(file,cols,labels,tiles):
        im=Image.open(BytesIO(files[file]))
        im.load()
        w,h=tiles[0].size
        assert im.mode=='RGB' and len(tiles)==len(labels)
        assert im.size==((w+12)*cols-12,(h+46)*(len(labels)//cols)-12)
        for i,(tag,tile) in enumerate(zip(labels,tiles)):
            x=i%cols*(w+12); y=i//cols*(h+46)
            top=Image.new('RGB',(w,34),(16,27,40))
            font=ImageFont.load_default(size=15 if w==96 else 17)
            ImageDraw.Draw(top).text((w//2,16),tag,font=font,fill=(244,223,182),anchor='mm')
            assert im.crop((x,y,x+w,y+34)).tobytes()==top.tobytes(),(file,tag)
            assert im.crop((x,y+34,x+w,y+34+h)).tobytes()==tile.tobytes(),(file,tag)
        info[file]=dict(labels=labels,size=im.size,panel=(w,h),columns=cols)
    def opaque(im,bg=(73,95,119)):
        return Image.composite(im.convert('RGB'),Image.new('RGB',im.size,bg),im.getchannel('A'))
    crops={}
    gallery=[]
    battle_tiles=[]
    state_tiles=[]
    icons={}
    m=Image.new('L',(384,384))
    ImageDraw.Draw(m).ellipse((0,0,383,383),fill=255)
    m=m.resize((96,96),Image.Resampling.LANCZOS)
    for k in order:
        source=images[k]['original']
        x,y,r,b=source.getchannel('A').getbbox()
        mid=(x+r)//2
        box=(mid-396,112,mid+396,1024)
        assert box[0]<=x<r<=box[2] and box[1]<=y<b<=box[3]
        crops[k]=dict(daily=box,face=faces[k],circle=cirbox(k,faces))
        cols=[images[k][v] for v in versions]
        dailies=[opaque(im).crop(box).resize((396,456),L) for im in cols]
        gallery.append(dailies[2])
        compare('daily'+k+'.png',3,[k+'   '+tag for tag in types],dailies)
        compare('face'+k+'.png',3,[k+'   '+tag for tag in types],[opaque(im).crop(faces[k]) for im in cols])
        compare('edges'+k+'.png',4,[k+'   '+tag for tag in ('Art / Dark','BC3 / Dark','Art / Light','BC3 / Light')],
                [opaque(im,color).crop(box).resize((297,342),L) for color in [(35,48,65),(238,231,214)] for im in cols[1:]])
        for v in ['original','reloaded']:
            square=images[k][v].resize((96,96),L,box=crops[k]['circle'])
            icons[k,v]=Image.composite(opaque(square),Image.new('RGB',(96,96),PAGE),m)
        if k!='03':
            tile=Image.new('RGB',(234,440),(73,95,119))
            tile.paste(opaque(cols[2]).crop(box).resize((198,228),L),(18,0))
            tile.paste((16,27,40),(0,228,234,236))
            pose=images[k]['pose']
            sprite=pose.crop(pose.getchannel('A').getbbox())
            sprite.thumbnail((210,191),L)
            tile.paste(opaque(sprite),((234-sprite.width)//2,236+(204-sprite.height)//2))
            battle_tiles.append(tile)
        if k in ('02','03'):
            state_tiles.extend(opaque(im).crop((326,318,535,559)).resize((376,434),L) for im in cols)
    compare('overview.png',3,names,gallery)
    compare('battle.png',5,names[:5],battle_tiles)
    compare('circles.png',6,[k+'  '+v for v in ('CP018','082') for k in order],
            [icons[k,v] for v in ('original','reloaded') for k in order])
    compare('states.png',3,[k+'   '+tag for k in ('02','03') for tag in types],state_tiles)
    assert set(files)==set(info)|{'index.html'}
    page=_Links()
    page.feed(files['index.html'].decode('utf8'));page.close()
    assert set(page.imgs)==set(info) and page.imgs[0]=='overview.png'
    assert len(page.imgs)==len(set(page.imgs))
    assert all(ref[1:] in page.ids for ref in page.hrefs if ref.startswith('#'))
    relative=[ref for ref in page.hrefs if not ref.startswith('#')]
    native=[ref for ref in relative if ref not in info and not ref.startswith('mip')]
    assert native==[path for k in order for path in links(k)]
    assert set(relative)==set(info)|set(native)|{'mip'+k+'.png' for k in order if k!='06'}
    return dict(sheets=info,sourceCrops=crops,panels=sum(len(d['labels']) for d in info.values()),
        pixelsMatch=True,labelsMatch=True,anchorsMatch=True,localTargets=sorted(set(relative)),
        topDown=True,ratios=dict(daily=.5,edge=.375),sampling='LANCZOS',stateCrop=[326,318,535,559])
