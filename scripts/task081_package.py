"""CP018 -> Task081. Use Task079's checked geometry reader and BC3 encoder only.
The Task079 build entry point expects its own selected.png and is never called.
"""
import hashlib, io, json, shutil, stat, sys, zlib, struct
from pathlib import Path
from PIL import Image, ImageChops

ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
assert __debug__ and sys.dont_write_bytecode and ROOT==Path.cwd()==ROOT.resolve(strict=True)
old=Path('scripts/task079_package.py')
for f in (ROOT,old.parent,old):
    assert f.resolve(strict=True)==ROOT/f and not f.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT
assert old.stat().st_nlink==1
assert hashlib.sha256(old.read_bytes()).hexdigest()=='77a9fdb37dc238b0bd590fe414bded6d9cd159951e52ba4bb8df3d0880f8df0c'
import task079_package as legacy
assert Path(legacy.__file__).resolve(strict=True)==ROOT/old
from task079_package import check,sha,j,digest,identity,directory,emit,save,P,STREAM,HEAD,PARENT
ART=legacy.A=Path('artifacts/task081')
R=legacy.R=Path('reports/task081')
Q=legacy.Q=ART/'package'
B=Path('artifacts/task080/B.png')
B_SHA='4abb197ad48ae9b412f2d9d729d2a6facf3d438aa3af670b11ccea0ab061c195'
assert P==Path('artifacts/task076/package') and PARENT=='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
assert HEAD=='3b1787b7365a70cb5a320069c6beac8d20441baa'

def selected():
    raw=check(B).read_bytes()
    assert digest(raw)==B_SHA==j('reports/task080/resume.json')['outputs'][B.as_posix()]
    im=Image.open(io.BytesIO(raw))
    assert im.format=='PNG' and im.size==(1024,1024) and im.mode=='RGBA' and im.n_frames==1
    im.load()
    return im

def compare(src,im):
    alpha=src.getchannel('A')
    assert alpha.tobytes()==im.getchannel('A').tobytes()
    assert alpha.getbbox()==(129,225,671,1024)
    rgb=ImageChops.difference(src.convert('RGB'),im.convert('RGB'))
    channels=rgb.split()
    active=ImageChops.darker(alpha,ImageChops.lighter(ImageChops.lighter(*channels[:2]),channels[2]))
    regions={'crown':(305,240,578,355),'face':(370,374,542,520),'braids':(345,500,551,615),
             'cape':(178,622,350,753),'claspGlove':(368,636,561,824),'belt':(282,940,590,1024)}
    changed={name:sum(active.crop(box).histogram()[1:]) for name,box in regions.items()}
    assert all(changed.values()) and active.getbbox()==alpha.getbbox()
    return dict(path=B.as_posix(),sha256=B_SHA,mode=im.mode,size=list(im.size),rgba=digest(im.tobytes()),
        parent=PARENT,baselinePixels=digest(src.tobytes()),coordinates='PNG top-down, same mesh area and exact alpha as CP018. Flip once for BC3.',
        maskBox=alpha.getbbox(),alpha=digest(alpha.tobytes()),alphaDifferences=0,visiblePixels=sum(alpha.histogram()[1:]),
        fullImageDifference=sum(active.histogram()[1:]),sampleBoxes=regions,samples=changed)

def preflight():
    # The pinned preflight writes only A/source.png and R/preflight.json.
    assert legacy.A==ART and legacy.R==R and legacy.Q==Q and not Q.exists()
    for directory0,names in [(R,{'preflight.json','input.json','resume.tmp'}),(ART,{'source.png'})]:
        if directory0.exists():
            check(directory0,True)
            assert {p.name for p in directory0.iterdir()}<=names
    im=selected()
    legacy.preflight()
    pre=j(R/'preflight.json')
    previous=j('reports/task079/preflight.json')
    for field in ['files','parent','geometry','overlaps','users','nonSpriteAlignedCandidates','levels','protectedObjects','chain']:
        assert pre[field]==previous[field],field
    assert pre['users']==['S2:1562'] and pre['overlaps']==[[245274848,246672976,'S2:400']]
    assert pre['format']=='BC3 DXT5' and pre['stream']==STREAM
    src=Image.open(check(ART/'source.png'))
    assert sha(ART/'source.png')==pre['sourceSHA256'] and digest(src.tobytes())==pre['geometry']['meshRGBA']
    info=compare(src,im)
    save('input',info)
    print('B top-down/full',info['fullImageDifference'],info['samples'])

def build():
    pre=j(R/'preflight.json')
    h=pre['files']
    assert h==j('reports/checkpoint018/evidence.json')['verified']['fullPackage'] and identity(h)==PARENT==pre['parent']
    assert pre['head']==HEAD and pre['stream']==STREAM
    assert pre['overlaps']==[[245274848,246672976,'S2:400']] and pre['users']==['S2:1562']
    assert sha(ART/'source.png')==pre['sourceSHA256']
    src=Image.open(check(ART/'source.png'))
    im=selected()
    assert json.loads(json.dumps(compare(src,im)))==j(R/'input.json')
    assert digest(src.tobytes())==pre['geometry']['meshRGBA']
    start=245274848
    end=start
    assert len(pre['levels'])==11
    for i,row in enumerate(pre['levels']):
        w=1024>>i
        assert row==dict(level=i,width=w,height=w,offset=end,size=max(w,4)**2)
        end+=row['size']
    assert end==246672976
    blob=bytearray(check(P/STREAM).read_bytes())
    assert digest(blob)==h[STREAM]
    oldtex=bytes(blob[start:end])
    assert digest(oldtex)==pre['geometry']['textureSHA256']
    data,levels,delta=legacy.encode(pre,src,im,oldtex)
    assert len(data)==len(oldtex)
    # Check the proposed edits and range representation before any game file is opened for writing.
    records=iter(struct.iter_unpack('<I8s8s',zlib.decompress(delta)))
    rebuilt=bytearray(oldtex)
    for i,row in enumerate(levels):
        slots=row['blocks']
        assert sorted(set(slots))==slots and (i<=6 or not slots)
        row['expectedChangedBytes']=0
        for address in slots:
            assert row['offset']<=address<=row['offset']+row['size']-16 and (address-start)%16==0
            key,prior,new=next(records)
            idx=address-start+8
            assert key==address and prior==rebuilt[idx:idx+8] and new==data[idx:idx+8] and prior!=new
            row['expectedChangedBytes']+=sum(a!=b for a,b in zip(prior,new))
            rebuilt[idx:idx+8]=new
    assert next(records,None) is None and rebuilt==data
    blob[start:end]=data
    expected=dict(h);expected[STREAM]=digest(blob)
    assert expected[STREAM]!=h[STREAM]
    undo=ART/'undo.zlib'
    allow=dict(task='Task081',head=HEAD,parent=PARENT,files=h,stream=STREAM,
        selected=B.as_posix(),selectedSHA256=B_SHA,sourceSHA256=pre['sourceSHA256'],
        preflightSHA256=sha(R/'preflight.json'),inputReportSHA256=sha(R/'input.json'),
        chain=pre['chain'],protectedObjects=pre['protectedObjects'],targets=['S2:9040','S2:10724','S2:1562','S2:400'],
        levels=levels,expected=expected,expectedIdentity=identity(expected),expectedChangedBytes=sum(row['expectedChangedBytes'] for row in levels),
        allowedBytes=dict(base='levels[].blocks absolute stream addresses',startInclusive=8,endExclusive=16,blockBytes=16),
        selection='CP018 visible RGB change to full Task080 B. Project by 2x2 OR and intersect nonzero parent alpha at each mip 0–6.',
        method='BC3 RGB only. Preserve original mip alpha. Keep a color block only if it reduces alpha-weighted squared error.',
        protection='All serialized files, every byte outside the declared ranges, mip 7–10, fully transparent blocks and all BC3 alpha bytes are frozen.',
        delta=str(undo),deltaSHA256=digest(delta),deltaFormat='zlib LE <I8s8s> absolute block address, parent RGB, candidate RGB')
    manifest=R/'allowlist.json'
    if Q.exists():
        check(Q,True)
        assert manifest.exists() and j(manifest)==allow and sha(undo)==digest(delta)
        assert {f.name for f in Q.iterdir()}<=h.keys()
        for f in Q.iterdir():assert sha(f)==expected[f.name]
    save('allowlist',allow)
    assert j(manifest)==allow and sha(B)==B_SHA
    emit(undo,delta)
    assert sha(undo)==allow['deltaSHA256']
    directory(Q)
    for name in sorted(h):
        target=Q/name
        if not target.exists():
            check(Q,True)
            with target.open('xb') as out:
                if name==STREAM:out.write(blob)
                else:
                    with check(P/name).open('rb') as f:shutil.copyfileobj(f,out,1024**2)
        assert sha(target)==expected[name] and target.stat().st_size==(P/name).stat().st_size
    assert len({(s.st_dev,s.st_ino) for folder in (P,Q) for name in h for s in [check(folder/name).stat()]})==12
    assert {p.name for p in Q.iterdir()}==set(h) and sha(B)==B_SHA
    save('build',dict(parent=PARENT,files=expected,identity=identity(expected),allowlistSHA256=sha(manifest),
        selected=B.as_posix(),selectedSHA256=B_SHA,delta=str(undo),deltaSHA256=digest(delta),deltaBytes=len(delta),
        blocks=sum(len(z['blocks']) for z in levels),candidate=str(Q),state='BUILT_AWAITING_INDEPENDENT_VERIFICATION'))
    print('candidate',identity(expected),'bytes',allow['expectedChangedBytes'],'blocks',[len(row['blocks']) for row in levels])
