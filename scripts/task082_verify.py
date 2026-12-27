"""Task082 fresh-process readback. No encoder or builder import.
The only writes are local review PNGs and the final technical evidence.
"""
import gc
import hashlib
import json
from PIL import Image, ImageChops, ImageDraw, ImageFont
from task082_base import (v, parents, package, identity, P, BASE, Q, A, R, S, D, V, B, stream,
    CP, PARENT, HEAD, ALISSA, DELTA81, ROWS, CODES, key, addresses81, reverse,
    sha, digest, pixels, png, safe, read, mkdir, emit, Package, extract, inspect)

def load_png(path):
    with Image.open(safe(path)) as im:
        assert im.format=='PNG' and im.mode=='RGBA' and im.size==(1024,1024) and im.n_frames==1
        return im.copy()

def sheet(contact,code,old,new,levels):
    """v.mips normally magnifies Alissa's original crop. Show each entire decoded mip here."""
    assert contact.size==(740,1020)
    bg=(27,35,47)
    result=Image.new('RGB',(928,1020),bg)
    draw=ImageDraw.Draw(result)
    font=ImageFont.load_default(size=16)
    draw.text((12,12),code,font=font)
    draw.text((170,12),'CP018 = 081   /   dark + light',font=font)
    draw.text((599,12),'Task082   /   dark + light',font=font)
    for idx in range(2,6):
        row=levels[idx]
        w=row['side']
        y=45+(idx-2)*243
        first=row['start']-levels[0]['start']
        end=row['stop']-levels[0]['start']
        draw.text((12,y+92),f'mip{idx}',font=font)
        draw.text((12,y+116),f'{w}px',font=font)
        for j,raw in enumerate((old,new)):
            im=v.decode(raw[first:end],w,w,12).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            tile=im.resize((202,202),Image.Resampling.BILINEAR)
            for b,shade in enumerate(((45,55,69),(235,229,212))):
                paper=Image.new('RGB',tile.size,shade)
                paper.paste(tile,mask=tile.getchannel('A'))
                result.paste(paper,(88+j*420+b*207,y))
    return png(result)

def mark_check(frames):
    box=(426,468,463,522)
    eye=(388,379,485,453)
    def crimson(im):
        tile=im.crop(box)
        return {i for i,(r,g,b,a) in enumerate(tile.get_flattened_data())
                if r>180 and g<90 and b<150 and r-b>40}
    metrics={}
    for idx,name in enumerate(['source','selected','reloaded']):
        marked=crimson(frames['02'][idx])
        clear=crimson(frames['03'][idx])
        assert len(marked)>len(clear) and marked,name
        x,y=frames['02'][idx],frames['03'][idx]
        different_alpha=v.nz(ImageChops.difference(x.getchannel('A'),y.getchannel('A')))
        eye_error=v.rgbmax(x.crop(eye),y.crop(eye))
        assert different_alpha==6836
        metrics[name]=dict(marked=len(marked),unmarked=len(clear),alphaDifference=different_alpha,
                           eyeRGBDifference=v.nz(eye_error),eyePeak=eye_error.getextrema()[1])
        if idx==0:assert (len(marked),len(clear))==(278,0)
        if idx==1:assert (len(marked),len(clear))==(318,0) and not eye_error.getbbox()
        if idx==1:mask=marked
        if idx==2:
            assert len(mask & marked)>0
            metrics[name]['overlapWithSelected']=len(mask & marked)
    return dict(box=box,eye=eye,filter='R>180, G<90, B<150, R-B>40. Counts are a diagnostic, not a tracing of every stroke.',
                counts=metrics)

def compare_recovery(hc,hp,cp,addresses,expected_delta,old):
    """Keep only one mutable stream. Compare every recovered byte against each disk reference."""
    delta=safe(A/'undo.zlib').read_bytes()
    prev=safe(DELTA81).read_bytes()
    assert digest(delta)==expected_delta and digest(prev)==old['recovery']['sha256']
    previous=addresses81()
    assert len(previous)==old['changedBlocks'] and sorted(set(previous))==previous
    assert addresses==sorted(set(addresses)) and set(addresses).isdisjoint(previous)
    restored=bytearray(safe(Q/stream).read_bytes())
    assert digest(restored)==hc[stream]
    one={};two={}
    # The other five candidate files must be identical to both earlier packages.
    for n in v.names:
        if n==stream:continue
        h=hashlib.sha256()
        with safe(Q/n).open('rb') as c,safe(P/n).open('rb') as p,safe(BASE/n).open('rb') as b:
            while True:
                row=c.read(4<<20)
                assert row==p.read(4<<20)==b.read(4<<20),n
                if not row:break
                h.update(row)
        one[n]=two[n]=h.hexdigest()
    def match(folder):
        view=memoryview(restored)
        with safe(folder/stream).open('rb') as f:
            for pos in range(0,len(view),4<<20):
                assert view[pos:pos+(4<<20)]==f.read(4<<20),(folder,pos)
            assert not f.read(1)
        return digest(view)
    # reverse rejects short/extra records, wrong positions and unequal candidate values.
    # Exact stream comparison after reversal proves both old RGB and off-allowlist bytes.
    reverse(restored,delta,addresses)
    one[stream]=match(P)
    assert one==hp and identity(one)==PARENT
    reverse(restored,prev,previous)
    two[stream]=match(BASE)
    assert two==cp and identity(two)==CP
    return dict(method='Two successive in-memory reversals of candidate RGB at absolute block + 8. No disk rollback.',
                to081=dict(files=one,identity=identity(one),records=len(addresses),sha256=digest(delta),bytes=len(delta)),
                toCP018=dict(files=two,identity=identity(two),records=len(previous),sha256=digest(prev),bytes=len(prev)))

def audit_frame(src,art,after,face):
    assert src.size==art.size==after.size==(1024,1024)
    assert pixels(src.getchannel('A'))==pixels(art.getchannel('A'))==pixels(after.getchannel('A'))
    assert src.getbbox()==art.getbbox()==after.getbbox()
    def fit(a,b,c):
        error=v.visible_difference(b,c)
        previous=v.visible_difference(a,b)
        visible=v.visible_difference(a,c)
        assert visible['nonzero'] and error['meanMaxChannel']<previous['meanMaxChannel']
        return dict(compression=error,visibleDelta=visible,sourceToArt=previous)
    result=fit(src,art,after)
    result['face']=dict(box=face,**fit(*(im.crop(face) for im in (src,art,after))))
    for side in (512,96):
        result['scaled'+str(side)]=fit(*(im.resize((side,side),Image.Resampling.LANCZOS) for im in (src,art,after)))
    return result

def main():
    cp,hp=parents()
    hc=package(Q)
    assert [n for n in v.names if hp[n]!=hc[n]]==[stream]
    assert len({(s.st_dev,s.st_ino) for folder in (BASE,P,Q) for n in v.names
                for s in [safe(folder/n).stat()]})==18
    for n in v.names:assert (P/n).stat().st_size==(Q/n).stat().st_size==(BASE/n).stat().st_size
    pre=read(R/'preflight.json')
    allow=read(R/'allowlist.json')
    build=read(R/'build.json')
    old=read('reports/task081/verification.json')
    assert pre['head']==HEAD and pre['base']==cp and pre['parent']==hp
    assert pre['identity']==allow['parent']==PARENT and pre['cp']==CP
    assert allow['files']==hp and allow['expected']==build['files']==hc
    assert identity(hc)==allow['expectedIdentity']==build['identity']
    assert allow['deltaSHA256']==build['deltaSHA256']==sha(A/'undo.zlib')
    assert sha(R/'allowlist.json')==build['allowlistSHA256']
    assert set(allow['rows'])==set(CODES)
    assert sha(B)==old['selectedSHA256']
    ledger={}
    for person in ('daryl','misasa','selene','elan'):
        p=read(R/(person+'.json'))
        assert ledger.keys().isdisjoint(p['rows'])
        ledger.update(p['rows'])
    assert set(ledger)==set(CODES)
    original=Package(P,hp)
    originals={k:extract(original,k) for k in ROWS}
    assert {k:r for k,(_,_,r) in originals.items()}==pre['entries']
    del original
    gc.collect()
    current=Package(Q,hc)
    chain,num=inspect(current)
    assert chain==pre['ownership'] and num==pre['streamReferences']
    changed={key(ROWS[k][2]) for k in CODES}
    assert len(old['controls'])==135 and changed==pre['moved'].keys() and 'S2:1562' not in old['controls']
    assert pre['moved']=={s:old['controls'][s] for s in changed}
    keep={s:r for s,r in old['controls'].items() if s not in changed}
    assert len(keep)==130 and 'R:3001' in keep
    assert pre['protected']['S2:1562'][2]==ALISSA
    keep['S2:1562']=pre['protected']['S2:1562']
    assert pre['protected']==keep
    fp=current.fingerprints(keep,{})
    assert fp==keep and len(fp)==131
    moved=current.fingerprints(changed,{})
    for s,entry in moved.items():
        oldrow=old['controls'][s]
        assert entry[:2]==oldrow[:2] and entry[2]!=oldrow[2] and entry[3]==oldrow[3],s
    print('131 protected and five changed Sprite identities confirmed',flush=True)
    rows={};frames={};payloads={};addresses=[]
    for k in ROWS:
        src,previous,prior=originals[k]
        after,raw,row=extract(current,k)
        assert all(row[x]==prior[x] for x in prior if x not in ('texture','rgba')),k
        assert pixels(load_png(S/(k+'.png')))==prior['rgba']
        sprite=key(ROWS[k][2])
        path=D/(k+'.png') if k in CODES else B
        art=load_png(path)
        if k=='06':
            assert raw==previous and row['rgba']==fp[sprite][2]==ALISSA
            levels=[]
            for m,ref in zip(row['levels'],old['levels'],strict=True):
                i=m['offset']-row['start']
                part=raw[i:i+m['size']]
                assert digest(part)==ref['candidate']
                levels.append(dict(level=m['level'],side=m['width'],start=m['offset'],stop=m['offset']+m['size'],
                                   parent=digest(part),candidate=digest(part),changedBytes=0,changedBlocks=0))
            fit=dict(compression=v.visible_difference(art,after),visibleDelta=v.visible_difference(src,after))
        else:
            spec=allow['rows'][k]
            assert sha(path)==spec['selectedSHA256']==ledger[k]['selected']
            assert pixels(art)==ledger[k]['rgba'] and pixels(src)==ledger[k]['source']
            assert prior['rgba']==old['controls'][sprite][2] and row['rgba']==moved[sprite][2]
            assert prior['texture']==spec['textureSHA256'] and row['texture']==spec['expectedTextureSHA256']
            levels,touched,contact=v.mips(previous,raw,src,art,spec['levels'],row['start'])
            assert touched and sum(m['changedBytes'] for m in levels)==spec['changedBytes']
            assert all(m['changedBytes']==plan['expectedChangedBytes'] for m,plan in zip(levels,spec['levels'],strict=True))
            assert not any(m['changedBlocks'] for m in levels[7:])
            addresses.extend(touched)
            payloads[V/('mip'+k+'.png')]=sheet(contact,k,previous,raw,levels)
            fit=audit_frame(src,art,after,ledger[k]['face'])
        frames[k]=(src,art,after)
        payloads[V/(k+'.png')]=png(after)
        rows[k]={**row,'levels':levels,'sourceRGBA':prior['rgba'],'selectedSHA256':sha(path),
                 'selectedRGBA':pixels(art),'parentTextureSHA256':prior['texture'],
                 'changedBlocks':sum(m['changedBlocks'] for m in levels),
                 'changedBytes':sum(m['changedBytes'] for m in levels),**fit}
        print(k,rows[k]['changedBlocks'],rows[k]['changedBytes'],fit['compression']['meanMaxChannel'],flush=True)
    del current
    gc.collect()
    marks=mark_check(frames)
    recovery=compare_recovery(hc,hp,cp,sorted(addresses),allow['deltaSHA256'],old)
    assert parents()==(cp,hp) and package(Q)==hc
    for k in ROWS:assert sha(D/(k+'.png') if k in CODES else B)==rows[k]['selectedSHA256']
    assert sha(A/'undo.zlib')==recovery['to081']['sha256']
    report=dict(status='OFFLINE_VERIFIED',head=HEAD,base=cp,baselineIdentity=CP,parent=hp,parentIdentity=PARENT,
        files=hc,identity=identity(hc),changedFiles=[stream],allSizesPreserved=True,independentOrdinaryFiles=18,
        rows=rows,protectedCount=len(fp),controls=fp,changedSpriteFingerprints=moved,ownership=chain,
        streamReferences=num,alissaMip0=ALISSA,alissaAllMipBytesPreserved=True,misasa=marks,
        changedBlocks=len(addresses),changedBytes=sum(row['changedBytes'] for row in rows.values()),
        bytesOutsideAllowlist='identical',recovery=recovery,diskRechecked=True,
        allowlistSHA256=sha(R/'allowlist.json'),preflightSHA256=sha(R/'preflight.json'),buildSHA256=sha(R/'build.json'),
        deltaSHA256=sha(A/'undo.zlib'),pending=['HUMAN_ART_REVIEW_PENDING','NOT_DEPLOYED','RUNTIME_NOT_TESTED'],
        metric='Per-visible-pixel max absolute RGB channel error weighted by alpha. Scales use full canvas. Edge values are interpolation diagnostics.',
        outputs={p.as_posix():digest(data) for p,data in payloads.items()})
    payloads[R/'verification.json']=(json.dumps(report,ensure_ascii=False,indent=1)+'\n').encode()
    mkdir(V)
    for path,data in payloads.items():
        if path.exists():assert sha(path)==digest(data),path
    for path,data in payloads.items():emit(path,data)
    for k in ROWS:assert pixels(load_png(V/(k+'.png')))==rows[k]['rgba']
    print('OFFLINE_VERIFIED',report['identity'],report['changedBlocks'],report['changedBytes'])
    return list(payloads)
