"""Create the Task081 sheets only from authenticated review sources."""
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image,ImageStat
from task081_package import ART,R,B,B_SHA,check,digest,emit,j,save,sha
import task081_review as review

folder=ART/'review'

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets={}
        self.images=[]
    def handle_starttag(self,tag,attrs):
        assert tag not in ('base','iframe','object','script')
        d=dict(attrs)
        if tag not in ('img','a'):return
        ref=d['src' if tag=='img' else 'href']
        assert Path(ref).name==ref and ref.endswith('.png')
        path=folder/ref
        self.targets[ref]=sha(path)
        with Image.open(check(path)) as im:
            im.load()
            if tag=='img':
                assert d['alt'] and im.size==(int(d['width']),int(d['height'])),ref
                self.images.append(ref)

def make_page():
    v=j(R/'verification.json')
    a=j(R/'allowlist.json')
    assert v['identity']==a['expectedIdentity'] and v['status']=='OFFLINE_VERIFIED'
    assert v['changedBytes']==a['expectedChangedBytes']
    assert [row['expectedChangedBytes'] for row in a['levels']]==[row['changedBytes'] for row in v['levels']]
    assert v['changedBlocks']==sum(len(row['blocks']) for row in a['levels'])
    assert a['allowedBytes']==dict(base='levels[].blocks absolute stream addresses',startInclusive=8,endExclusive=16,blockBytes=16)
    assert sha(R/'input.json')==a['inputReportSHA256']
    for p,h in v['inputs'].items():assert sha(p)==h,p
    refs={'original':ART/'source.png','B':B,'reloaded':folder/'reloaded.png','mips':folder/'mips.png','A':Path('artifacts/task079/selected.png')}
    for p,h in v['outputs'].items():assert sha(p)==h,p
    assert sha(B)==v['selectedSHA256']==B_SHA
    imgs={k:Image.open(check(p)).convert('RGBA') for k,p in refs.items()}
    assert digest(imgs['original'].tobytes())==v['meshParent']
    assert digest(imgs['B'].tobytes())==j(R/'input.json')['rgba']
    assert digest(imgs['reloaded'].tobytes())==v['meshCandidate']
    config=j('reports/task079/review.json')
    files=review.build(imgs,config,v['identity'])
    assert set(files)==set('index.html daily.png faces.png circle.png history.png compression.png edges.png'.split())
    for n,b in files.items():
        if (folder/n).exists():assert sha(folder/n)==digest(b),n
    for n,b in files.items():emit(folder/n,b)
    saved={n:check(folder/n).read_bytes() for n in files}
    result=review.validate(imgs,config,saved)
    page=saved['index.html'].decode('utf8')
    links=Links();links.feed(page);links.close()
    assert set(links.targets)=={p for p in files if p.endswith('.png')}|{'mips.png','reloaded.png'}
    assert links.images[:3]==['daily.png','faces.png','circle.png'] and len(links.images)==7
    assert v['identity'] in page
    # Signed channel shift, weighted by exact common alpha, in 8-bit display values.
    def mean(im):
        mask=im.getchannel('A')
        den=ImageStat.Stat(mask).sum[0]
        return [sum(x*y for x,y in zip(ch.get_flattened_data(),mask.get_flattened_data()))/den for ch in im.split()[:3]]
    diff=[a-b for a,b in zip(mean(imgs['reloaded']),mean(imgs['B']))]
    result.update(identity=v['identity'],sources={p.as_posix():sha(p) for p in refs.values()},
        linkHashes=links.targets,index=sha(folder/'index.html'),pageCheck='HTMLParser, all local PNGs decoded, no browser or game',
        alphaWeightedMeanRGBShift=[round(x,4) for x in diff],lumaShift=round(sum(x*k for x,k in zip(diff,(.2126,.7152,.0722))),4))
    save('review',result)
    print('Panels',result['checkedPanels'],'links',len(links.targets),'mean color shift',diff)
    return [R/'review.json',*[folder/n for n in files]]
