r"""Task081 fresh disk readback, run with .venv Python -B from __WORK_VOLUME__\OAG-Workspace.
Reuse only Task079's read-only primitives, including its independent mip and rollback audits.
No builder import, no historical entry point, no fallback to installation companions.
"""
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

if not __debug__ or not sys.dont_write_bytecode:
    raise RuntimeError('Use -B without -O')
root=Path(r'__WORK_VOLUME__\OAG-Workspace')
assert root==Path.cwd()==root.resolve(strict=True)
helper=Path('scripts/task079_verify.py')
helper_hash='0697864515d65c19cbed7e0cedb4a72fe93aa9422fca5a262ce843943458c585'
for path in (root,root/'scripts',root/helper):
    info=path.lstat()
    assert path.resolve(strict=True)==path and not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
assert stat.S_ISREG(info.st_mode) and info.st_nlink==1
assert hashlib.sha256(helper.read_bytes()).hexdigest()==helper_hash

import task079_verify as audit
from task079_verify import (safe,read,hashfile,sha,identity,package,Package,png,emit,pixels,nz,rgbmax,
                            visible_difference,initialize,mips,undo,inputs,head,cp,parent,stream,names)
assert Path(audit.__file__).resolve(strict=True)==root/helper and hashfile(helper)==helper_hash
assert head=='3b1787b7365a70cb5a320069c6beac8d20441baa' and parent==Path('artifacts/task076/package')
assert cp=='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
art=Path('artifacts/task081')
candidate=art/'package'
report=Path('reports/task081')
# undo() uses a module-level candidate path. Keep all other path defaults isolated too.
audit.art,audit.candidate,audit.report=art,candidate,report
selected=Path('artifacts/task080/B.png')
historical=Path('artifacts/task079/selected.png')
selected_sha='4abb197ad48ae9b412f2d9d729d2a6facf3d438aa3af670b11ccea0ab061c195'
history_sha='7e919d7f2c7a66aed10aafa1437eeec03eceba59f87aa4743fee0ccb94aa97ea'
controls_path=Path('reports/task079/verification.json')
controls_sha='eb293f367a75e81c728c8c69fb423c255606a5047c385af08673278e7687f0a0'

def read_rgba(path,expected):
    data=safe(path).read_bytes()
    inputs[path.as_posix()]=sha(data)
    assert sha(data)==expected
    im=Image.open(io.BytesIO(data))
    assert im.format=='PNG' and im.mode=='RGBA' and im.size==(1024,1024)
    im.load()
    return im

def selection(source,target,after):
    # History is used only here, after independent full-frame validation of CP018 → B.
    a=read_rgba(historical,history_sha)
    assert pixels(a.getchannel('A'))==pixels(target.getchannel('A'))
    delta=rgbmax(a,target)
    assert delta.getbbox()==(363,352,558,533)
    mask=ImageChops.darker(delta,target.getchannel('A')).point(lambda x:255 if x else 0)
    assert nz(mask)==20639
    distances={}
    for label,ref in [('A',a),('B',target)]:
        err=ImageChops.multiply(rgbmax(ref,after),target.getchannel('A'))
        hist=err.histogram(mask=mask)
        distances[label]=round(sum(i*n for i,n in enumerate(hist))/sum(hist),4)
    assert distances['B']<distances['A']
    distances['pixels']=nz(mask)
    boxes=dict(face=(270,213,612,570),eyes=(370,377,549,452),noseMouth=(427,444,484,511),
               hair=(318,244,555,350),braids=(340,512,555,669),cape=(177,574,656,888),
               glove=(368,636,561,824),collar=(373,532,518,671),belt=(258,916,599,1024))
    regions={}
    for key,box in boxes.items():
        result=after.crop(box)
        row={name:visible_difference(ref.crop(box),result)
             for name,ref in [('cp018',source),('A',a),('B',target)]}
        assert row['B']['meanMaxChannel']<row['cp018']['meanMaxChannel'],key
        if key in ('face','eyes','noseMouth'):
            assert row['B']['meanMaxChannel']<row['A']['meanMaxChannel'],key
        if key in ('hair','glove','cape','belt'):
            assert row['B']==row['A'],key
        regions[key]=dict(box=box,**row)
    # Use the same backgrounds, sampling order and top-down boxes as the review sheets.
    def simulate(im,circle):
        box=(234,194,646,606) if circle else (102,190,702,1024)
        tile=im.crop(box)
        if circle:tile=im.resize((96,96),Image.Resampling.LANCZOS,box=box)
        bg=Image.new('RGB',tile.size,'#495f77')
        bg.paste(tile,mask=tile.getchannel('A'))
        if not circle:return bg.resize((300,417),Image.Resampling.LANCZOS).convert('RGBA')
        disc=Image.new('L',(384,384))
        ImageDraw.Draw(disc).ellipse((0,0,383,383),255)
        bg.putalpha(disc.resize((96,96),Image.Resampling.LANCZOS))
        return bg
    scaled={label:visible_difference(simulate(target,circle),simulate(after,circle))
            for label,circle in [('daily300x417',False),('circle96',True)]}
    return dict(selected=selected.as_posix(),historicalOnly=historical.as_posix(),
                changedAB=distances,regions=regions,scaledCompression=scaled,
                metric='每像素 RGB 最大绝对通道差乘 Alpha/255，再对可见像素取均值。changedAB 仅取 A、B 有差异的可见像素。坐标以左上为原点，右下开区间。各区间含周边上下文，可重叠。')

def verify():
    assert sys.argv[1:]==[]
    inputs[helper.as_posix()]=helper_hash
    inputs['scripts/task081_verify.py']=hashfile('scripts/task081_verify.py')
    historical_record=read(controls_path)
    assert inputs[str(controls_path)]==controls_sha and historical_record['parentIdentity']==cp
    target=read_rgba(selected,selected_sha)
    prior=read('reports/task080/resume.json')
    assert prior['head']==head and prior['outputs'][selected.as_posix()]==selected_sha
    assert prior['inputs'][historical.as_posix()]==history_sha
    assert historical_record['selectedSHA256']==history_sha
    hs,cov,pkg,st,ownership,source,raw,mesh,fp=initialize()
    pre,allow,build=[read(report/(n+'.json')) for n in ('preflight','allowlist','build')]
    assert build['parent']==allow['parent']==pre['parent']==cp and pre['files']==allow['files']==hs
    assert allow['stream']==stream and allow['targets']==['S2:9040','S2:10724','S2:1562','S2:400']
    assert allow['preflightSHA256']==hashfile(report/'preflight.json') and build['allowlistSHA256']==hashfile(report/'allowlist.json')
    assert allow['sourceSHA256']==pre['sourceSHA256']==hashfile(art/'source.png')
    assert allow['selectedSHA256']==build['selectedSHA256']==selected_sha==hashfile(selected)
    assert allow['protectedObjects']==pre['protectedObjects'] and allow['chain']==pre['chain']
    assert {'R:3001','R:19888','R:3124','S2:9040','S2:10724','S2:1562','S2:400'}<=set(pre['protectedObjects'])
    assert pre['head']==head and pre['users']==['S2:1562']
    assert pre['overlaps']==[[st.offset,st.offset+st.size,'S2:400']]
    assert pre['geometry']['maskSHA256']==mesh['maskBottomUp']
    for path,h in pre['inputs'].items():
        assert str(path).replace('\\','/').startswith('reports/') and hashfile(path)==h
    assert Path(build['candidate'])==candidate
    cs=package(candidate)
    assert build['files']==allow['expected']==cs and identity(cs)==build['identity']!=cp
    assert [k for k in names if cs[k]!=hs[k]]==[stream]
    assert all((candidate/n).stat().st_size==(parent/n).stat().st_size for n in names)
    assert len({(s.st_dev,s.st_ino) for folder in (parent,candidate) for n in names for s in [(folder/n).stat()]})==12
    current=Package(candidate,cs)
    st1,owner1=current.verify_mapping()
    assert owner1==ownership and st1.offset==st.offset and st1.size==st.size
    for k,h in allow['protectedObjects'].items():
        assert sha(current.obj[k].get_raw_data())==h==sha(pkg.obj[k].get_raw_data())
    after,new,mesh1=current.portrait()
    assert mesh==mesh1 and pixels(source)!=pixels(after) and after.size==source.size
    assert pixels(after.getchannel('A'))==pixels(source.getchannel('A'))
    assert pixels(source)==pixels(Image.open(safe(art/'source.png')))
    assert fp==historical_record['controls'] and len(fp)==135
    assert historical_record['meshParent']==pixels(source)
    assert historical_record['ownership']==ownership and historical_record['mesh']==mesh
    assert historical_record['identity']!=identity(cs)
    assert hashfile(selected)==selected_sha
    assert target.getbbox()==source.getbbox()==after.getbbox()
    levels,touched,contact=mips(raw,new,source,target,allow['levels'],st.offset)
    # Relabel the legacy contact sheet header only. The image rows begin at y=45.
    brush=ImageDraw.Draw(contact)
    brush.rectangle((410,0,739,39),fill=(27,35,47))
    brush.text((450,12),'Task081    /    dark + light',font=ImageFont.load_default(size=16))
    selected_results=selection(source,target,after)
    assert len(touched)==build['blocks']
    # A parent-level change in color outside a 4×4 approved block cannot survive this check.
    delta=safe(art/'undo.zlib').read_bytes()
    assert Path(build['delta'])==Path(allow['delta'])==art/'undo.zlib'
    assert sha(delta)==allow['deltaSHA256']==build['deltaSHA256'] and build['deltaBytes']==len(delta)
    recovery=undo(st,raw,new,touched,hs,delta)
    assert current.fingerprints(fp,cov['sprites'])==fp
    print('Scope, fingerprints, recovery passed',len(touched),flush=True)
    assert package(parent)==hs and package(candidate)==cs and hashfile(selected)==selected_sha
    assert hashfile(historical)==history_sha and hashfile(controls_path)==controls_sha
    alpha=after.getchannel('A');lim=alpha.filter(ImageFilter.MinFilter(3))
    edge=ImageChops.subtract(alpha,lim).point(lambda n:255 if n else 0)
    edgeerr=ImageChops.multiply(rgbmax(target,after),alpha)
    hist=edgeerr.histogram(mask=edge)
    assert nz(edge)>0
    edgeSummary=dict(alphaSHA256=pixels(alpha),visible=nz(alpha),topDownBBox=after.getbbox(),
                     edgePixels=nz(edge),edgeErrorAbove16=sum(hist[17:]),edgeMeanMaxChannel=round(sum(i*n for i,n in enumerate(hist))/nz(edge),4))
    scales={}
    for side in (512,192,96,64,38):
        old,reloaded,goal=[im.resize((side,side),Image.Resampling.LANCZOS) for im in (source,after,target)]
        scales[side]=dict(visible=visible_difference(old,reloaded),compression=visible_difference(goal,reloaded))
    assert all(d['visible']['nonzero']>0 for d in scales.values())
    output=art/'review';safe(art,True)
    if not output.exists():output.mkdir()
    safe(output,True);safe(report,True)
    payloads={output/'reloaded.png':png(after),output/'mips.png':png(contact)}
    evidence=dict(status='OFFLINE_VERIFIED',human='HUMAN_B_SELECTED',art='PACKAGED_ART_REVIEW_PENDING',deployment='NOT_DEPLOYED',runtime='RUNTIME_NOT_TESTED',head=head,parent=hs,parentIdentity=cp,
        files=cs,identity=identity(cs),changedFiles=[stream],independentRegularFiles=6,allSizesPreserved=True,bytesOutsideTarget='identical',
        sourceRechecked=True,selectedRechecked=True,selectionCheck=selected_results,task079ControlMatches=len(fp),inputs=inputs,selectedSHA256=build['selectedSHA256'],mesh=mesh,ownership=ownership,alpha=edgeSummary,scales=scales,
        changedBlocks=len(touched),changedBytes=sum(z['changedBytes'] for z in levels),levels=levels,
        ranges='allowlist.json levels[].blocks 的每一块均逐块核实，仅 [block+8,block+16) 可变。undo.zlib 含全部精确旧新值。所有变更均改善所选稿的投影加权误差，透明块和 BC3 alpha 保留。',
        meshParent=pixels(source),meshCandidate=pixels(after),compression=visible_difference(target,after),changedImage=visible_difference(source,after),
        protectedCount=len(fp),historicalMatches=len(fp.keys()&cov['sprites'].keys()),controls=fp,
        columns=['spriteName','texture','meshMip0RGBA','serializedSpriteSHA256'],recovery=recovery,
        limits=['P0/P1 按 CP018 整包字节保护与重点图回读，不重复全生产。','transition 为相邻 mip 实际图在深浅底上与 BOX 缩小参考的平均最大通道差。审图 mips.png 同一裁区放大，未模拟游戏实际选层和材质。','edgeFilter 按父包、候选顺序记录半像素 2×2 采样，在部分透明边上比较直通 RGB 与预乘插值在黑底的最大通道差，供查晕边。','网格遮罩按 Task078 计算。所有 mip alpha 字节、顶层透明边界、原有底部取景不变。画质和实际分支另行判断。'],
        outputs={str(k):sha(v) for k,v in payloads.items()})
    payloads[report/'verification.json']=json.dumps(evidence,indent=1,ensure_ascii=False,sort_keys=True).encode('utf8')
    for path,data in payloads.items():
        if path.exists():assert hashfile(path)==sha(data),path
    for path,data in payloads.items():emit(path,data)
    assert pixels(Image.open(output/'reloaded.png'))==pixels(after)
    print('Selection',selected_results['changedAB'],selected_results['scaledCompression'])
    print('OFFLINE_VERIFIED',identity(cs),evidence['changedBytes'],edgeSummary,scales[38])

if __name__=='__main__':verify()
