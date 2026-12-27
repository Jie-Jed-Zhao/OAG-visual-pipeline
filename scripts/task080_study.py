"""Task080. Run from the project root with the project Python and -B."""
import datetime as dt
import hashlib,io,json,stat,subprocess,sys
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
BASE=Path('artifacts/task079')
DEST=Path('artifacts/task080')
LOG=Path('reports/task080')
STATE=LOG/'resume.json'
HEAD='3b1787b7365a70cb5a320069c6beac8d20441baa'
A='7e919d7f2c7a66aed10aafa1437eeec03eceba59f87aa4743fee0ccb94aa97ea'
RELOAD='69413025140f35e9944c25143addb793432ff1027e1563da415d074e752931cd'
START='2026-12-27T10:31:16+00:00'
PICS=dict(A=BASE/'selected.png',original=BASE/'source.png',reloaded=BASE/'review/reloaded.png',
          pose=Path('artifacts/task078/review/img/pose_9040.png'),mage=BASE/'review/style-mage.png',bishop=BASE/'review/style-bishop.png')
HIST=[Path(x) for x in ['AGENTS.md','docs/current-state.md','docs/task079.md','reports/task079/art.json',
      'reports/task079/review.json','reports/task079/resume.json','scripts/task079_art.py','scripts/task079_review.py']]
STAGES=['inputs','B','C','review','finish']
CMD=r'.\.venv\Scripts\python.exe -B -X utf8 scripts\task080_study.py '
def safe(path,folder=False):
    p=Path(path)
    assert not p.is_absolute() and '..' not in p.parts and p.parts
    d=ROOT
    for i,part in enumerate(p.parts):
        d=d/part
        st=d.lstat()
        assert not st.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT and d.resolve(strict=True)==d,d
        if folder or i<len(p.parts)-1:assert stat.S_ISDIR(st.st_mode)
        else:assert stat.S_ISREG(st.st_mode) and st.st_nlink==1,d
    return p
def mkdir(p):
    safe(p.parent,True)
    if not p.exists():p.mkdir()
    safe(p,True)
def sha(p):return hashlib.sha256(safe(p).read_bytes()).hexdigest()
def load(p):return json.loads(safe(p).read_text('utf-8-sig'))
def data(obj):return (json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode()
def emit(p,b):
    assert p.parent in (LOG,DEST,DEST/'review')
    safe(p.parent,True)
    if p.exists():assert safe(p).read_bytes()==b,('unexpected data',p)
    else:
        with p.open('xb') as f:f.write(b)
    assert safe(p).read_bytes()==b
def inputs():
    assert __debug__ and sys.dont_write_bytecode and ROOT==Path.cwd()==ROOT.resolve(strict=True)
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip()==HEAD
    files={p.as_posix():sha(p) for p in [*HIST,*PICS.values()]}
    prior=load('reports/task079/resume.json')
    assert prior['head']==HEAD and prior['validation']=='OFFLINE_VERIFIED'
    assert sha(PICS['A'])==A and sha(PICS['reloaded'])==RELOAD
    for p in [*PICS.values(),*HIST[3:5],*HIST[6:]]:
        assert sha(p)==(prior['inputs']|prior['outputs'])[str(p)],p
    return files
def update(old,files,stage,paths,record):
    done=old.get('completed',[])+[stage]
    assert done==STAGES[:len(done)]
    todo=STAGES[len(done):]
    now=dt.datetime.now(dt.timezone.utc)
    stamps=old.get('timesUTC',{}).copy()
    stamps[stage]=now.isoformat()
    records=old.get('checks',{}).copy()
    records[stage]=record
    outputs=old.get('outputs',{}).copy()
    for p in paths:outputs[p.as_posix()]=sha(p)
    state=dict(task='Task080',head=HEAD,baseline='CP018',target='S2:9040 → S2:10724 → S2:1562 → S2:400',
        inputs=files,outputs=outputs,completed=done,remaining=todo,checks=records,startedUTC=START,timesUTC=stamps,
        elapsedSeconds=round((now-dt.datetime.fromisoformat(START)).total_seconds()),validation='IN_PROGRESS' if todo else 'ART_STUDY_READY',
        outstanding=['HUMAN_SELECTION_PENDING','PACKAGE_NOT_BUILT','RUNTIME_NOT_TESTED'],externalCost=0,
        check=CMD+'check',next=CMD+todo[0] if todo else '本轮结束，仅交接审图。',commands={k:CMD+k for k in STAGES},
        reuse='task080_art.py 在 Task079 原分层上局部重绘。task080_review.py 统一裁切和采样。只读核验后仅续首个未完成阶段。已有不同内容时停止。')
    temp=LOG/'resume.tmp'
    emit(temp,data(state))
    if old:assert load(STATE)==old
    else:assert not STATE.exists()
    temp.replace(STATE)
    assert load(STATE)==state
    print(stage,state['validation'],state['elapsedSeconds'],record)
def openpic(p):
    with Image.open(safe(p)) as im:
        im.load()
        return im.convert('RGBA')
def main(step):
    files=inputs()
    if STATE.exists():
        old=load(STATE)
        assert old['task']=='Task080' and old['head']==HEAD and files==old['inputs']
        for p,h in old['outputs'].items():assert sha(p)==h,p
    else:
        assert step=='inputs'
        old={}
    if step=='check':
        print(old['completed'],old['validation'],old['next'],len(files),len(old['outputs']));return
    assert step==STAGES[len(old.get('completed',[]))]
    if step=='inputs':
        for p in [LOG,DEST,DEST/'review']:mkdir(p)
        assert not list(LOG.iterdir()) and set(DEST.iterdir())=={DEST/'review'} and not list((DEST/'review').iterdir())
        pics={k:openpic(p) for k,p in PICS.items()}
        assert all(pics[k].size==(1024,1024) for k in ['A','reloaded','original'])
        assert all(pics['A'].getchannel('A').tobytes()==pics[k].getchannel('A').tobytes() for k in ['original','reloaded'])
        update(old,files,step,[],dict(hashMatch=True,sizes={k:list(v.size) for k,v in pics.items()},alphaEqual=True))
    else:
        paths,record=produce(step)
        update(old,files,step,paths,record)

def art_check(im,base):
    assert im.size==base.size==(1024,1024)
    assert im.getchannel('A').tobytes()==base.getchannel('A').tobytes()
    diff=ImageChops.difference(im.convert('RGB'),base.convert('RGB'))
    changed=ImageChops.lighter(ImageChops.lighter(*diff.split()[:2]),diff.split()[2]).point(lambda t:255 if t else 0)
    x,y,r,b=changed.getbbox()
    assert 275<=x<r<=609 and 246<=y<b<=623,(x,y,r,b)
    assert ImageChops.multiply(changed,base.getchannel('A').point(lambda v:255 if v<1 else 0)).getbbox() is None
    assert not diff.crop((368,636,561,824)).getbbox() and not diff.crop((0,623,1024,1024)).getbbox()
    return dict(rgbBox=[x,y,r,b],pixels=changed.histogram()[255],alphaDifference=0,hiddenRGBDifference=0,handDifference=0,artScript=sha('scripts/task080_art.py'))

def produce(step):
    if step in ('B','C'):
        safe('scripts/task080_art.py')
        import task080_art as art
        base=openpic(PICS['A'])
        if step=='B':assert art.a.render(False).tobytes()==base.tobytes()
        else:assert art.render('B').tobytes()==openpic(DEST/'B.png').tobytes()
        im=art.render(step)
        check=art_check(im,base)
        payload=io.BytesIO()
        im.save(payload,'PNG')
        path=DEST/(step+'.png')
        emit(path,payload.getvalue())
        assert openpic(path).tobytes()==im.tobytes()
        return [path],check
    return complete(step)

VERDICT="""我倾向 B。日常尺寸下，上睑收住了 A 的圆睁感，远侧眼睛仍能看出朝向。鼻唇更立体，闭口的分寸和旧刘海都在。代价是比 A 少一点睁大眼睛的直接感。

C 的偏分、露眉和靠近脸颊的长鬓发，在 96 px 仍能区分。它更显警觉，年龄感也略偏成熟。下颌投影稍硬，辫股还有规律感。A 保留了最熟悉的原版轮廓和圆眼。

作为固定角色的共用方法，我会优先迁移 B 的远近眼、眼睑和鼻唇校准。C 的发束布局与收窄脸型适合单独讨论。38 × 43 主要看发色、额带位置和披肩，不用它判定细微表情。"""

def check_page(folder,images,config):
    from html.parser import HTMLParser
    from PIL import ImageFont
    class Page(HTMLParser):
        def __init__(self):
            super().__init__()
            self.links={}; self.sheets={}
        def handle_starttag(self,tag,attrs):
            assert tag not in ['base','script','iframe','object']
            d=dict(attrs)
            if tag not in ('a','img'):return
            ref=d['href' if tag=='a' else 'src']
            assert not ref.startswith(('/','\\')) and ':' not in ref
            path=(folder/ref).resolve(strict=True).relative_to(ROOT)
            assert path in [PICS['A'],DEST/'B.png',DEST/'C.png'] or path.parent==folder
            self.links[ref]=sha(path)
            with Image.open(safe(path)) as im:
                im.load()
                if tag=='img':
                    assert d['alt'] and im.size==(int(d['width']),int(d['height']))
                    self.sheets[ref]=im.convert('RGB')
    page=Page()
    html=safe(folder/'index.html').read_text('utf8')
    page.feed(html);page.close()
    assert list(page.sheets)==['daily.png','faces.png','small.png','identity.png','style.png','compression.png']
    assert html.index('compression.png')<html.index('<details>')<html.index('我倾向')
    assert len(page.links)==9 and page.links['../../task079/selected.png']==A
    assert all(page.links['../'+k+'.png']==sha(DEST/(k+'.png')) for k in 'BC')
    # Reconstruct each labelled tile independently from the three original PNGs.
    def paper(im):
        result=Image.new('RGB',im.size,(73,95,119));result.paste(im,mask=im.getchannel('A'));return result
    def match(key,x,y,tile):
        actual=page.sheets[key+'.png'].crop((x,y,x+tile.width,y+tile.height))
        assert tile.tobytes()==actual.tobytes(),(key,x,y)
    L=Image.Resampling.LANCZOS
    mask=Image.new('L',(384,384))
    ImageDraw.Draw(mask).ellipse((0,0,383,383),255)
    mask=mask.resize((96,96),L)
    for i,key in enumerate('ABC'):
        im=images[key]
        for name,w in [('daily',300),('faces',342),('small',96)]:
            label=Image.new('RGB',(w,36),'#101b28')
            ImageDraw.Draw(label).text((w//2,17),key,anchor='mm',font=ImageFont.load_default(size=18),fill='#f2e1c2')
            match(name,i*(w+12),0,label)
        match('daily',312*i,36,paper(im.crop((102,190,702,1024))).resize((300,417),L))
        match('faces',354*i,36,paper(im.crop((270,213,612,570))))
        circle=paper(im.resize((96,96),L,box=(234,194,646,606)))
        match('small',108*i,36,Image.composite(circle,Image.new('RGB',(96,96),'#101b28'),mask))
        match('small',108*i+29,152,paper(im.resize((38,43),L,box=tuple(config['assignment']['box1024']))))
        match('identity',212*(i+1),36,paper(im.crop((102,190,702,1024))).resize((200,278),L))
        match('style',212*(i+1),36,paper(im).resize((200,200),L))
    for i,k in enumerate(('A','reloaded')):match('compression',354*i,36,paper(images[k].crop((270,213,612,570))))
    return dict(links=page.links,decoded={k:list(v.size) for k,v in page.sheets.items()},labelAndTileMatch=True)

def complete(step):
    if step=='finish':
        doc=Path('docs/task080.md')
        import re
        body=safe(doc).read_text('utf8')
        links=re.findall(r'\]\(([^)]+)\)',body)
        assert links and all(safe((doc.parent/h).resolve(strict=True).relative_to(ROOT)) for h in links)
        assert not (DEST/'package').exists()
        return [doc,Path('scripts/task080_study.py')],dict(docLinks=len(links),handoff=True)
    assert step=='review'
    scripts=[Path('scripts/task080_'+n+'.py') for n in ['art','review']]
    for path in scripts:safe(path)
    import task080_review as review
    import task080_art as art
    images={k:openpic(p) for k,p in {**PICS,'B':DEST/'B.png','C':DEST/'C.png'}.items()}
    shapes={}
    for key in 'BC':
        im=images[key]
        assert art.render(key).tobytes()==im.tobytes()
        shapes[key]=art_check(im,images['A'])
        d=ImageChops.difference(im.convert('RGB'),images['A'].convert('RGB'))
        for area in [(0,620,1024,1024),(0,546,352,620),(395,546,512,620),(556,546,1024,620)]:
            assert d.crop(area).getbbox() is None,area
    config=load('reports/task079/review.json')
    folder=DEST/'review'
    items=review.build(images,config,VERDICT)
    assert set(items)==set('index.html daily.png faces.png small.png identity.png style.png compression.png'.split())
    for name,b in items.items():emit(folder/name,b)
    report=check_page(folder,images,config)
    report.update(shapes=shapes,originalA=sha(PICS['A']),separateBC3=sha(PICS['reloaded']),
        pixelsReproduced=['B','C'],assignment=config['assignment'],circle=config['cropsTopDown']['circle'],
        daily=config['cropsTopDown']['detail'],face=[270,213,612,570],background=config['background'],sampling='LANCZOS',
        rounds=['B 降低虹膜下弧亮度、统一上眼睑深色，保留棕瞳。',
                'C 放缓眉间斜度与阴影，修正眼角遮罩及旧刘海位置内描边，重接辫根并将辫股止于原发绳。'],
        inspection='内存与输出图按日常、近景、小像顺序目检。未启动浏览器或游戏。',opinion=VERDICT)
    path=LOG/'review.json'
    emit(path,data(report))
    return [*scripts,*[folder/k for k in items],path],dict(links=len(report['links']),images=len(report['decoded']),labels=True,alphaIdentical=True)

if __name__=='__main__':main(sys.argv[1])
