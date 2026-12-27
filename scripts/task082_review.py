"""Join the verified disk previews to the historical originals and selected art."""
from task082_base import *

def main():
    helper=T/'task082_gallery.py'
    safe(helper)
    import task082_gallery as gallery
    assert Path(gallery.__file__).resolve(strict=True)==ROOT/helper
    state=read(R/'resume.json')
    vf=read(R/'verification.json')
    assert vf['identity']==state['candidate'] and vf['status']=='OFFLINE_VERIFIED'
    asm=read('reports/task078/assembly.json')['examples']
    old=read('reports/task081/verification.json')
    original=Path('artifacts/task081/source.png')
    assert sha(original)==read('reports/task081/resume.json')['outputs'][original.as_posix()]
    assert identity(old['parent'])==CP and identity(old['files'])==PARENT
    faces={k:r['face'] for person in state['ledger'].values() for k,r in person.items()}
    faces['06']=(270,213,612,570)
    images={};sources={};expected={}
    for k,(entry,_,_,_) in ROWS.items():
        row=vf['rows'][k]
        source=original if k=='06' else S/(k+'.png')
        art=B if k=='06' else D/(k+'.png')
        disk=V/(k+'.png')
        pose=asm[key(entry if k!='03' else 9089)]
        paths=dict(original=source,selected=art,reloaded=disk,pose=Path(pose['image']))
        assert sha(art)==row['selectedSHA256'] and sha(disk)==vf['outputs'][disk.as_posix()]
        assert sha(paths['pose'])==pose['sha256']
        images[k]={tag:Image.open(safe(p)).convert('RGBA') for tag,p in paths.items()}
        assert pixels(images[k]['original'])==(old['meshParent'] if k=='06' else row['sourceRGBA'])
        assert pixels(images[k]['selected'])==row['selectedRGBA']
        assert pixels(images[k]['reloaded'])==row['rgba']
        sources[k]={tag:dict(path=p.as_posix(),sha256=sha(p)) for tag,p in paths.items()}
        for url,p in zip(gallery.links(k),(source,art,disk),strict=True):
            assert (V/url).resolve(strict=True)==safe(p)
            expected[url]=p
        if k!='06':expected['mip'+k+'.png']=V/('mip'+k+'.png')
    files=gallery.build(images,faces,vf['identity'])
    assert all(Path(n).name==n and (n=='index.html' or n.endswith('.png')) for n in files)
    assert not set(files)&set(expected)
    gallery.validate(images,faces,files)
    for n,data in files.items():emit(V/n,data)
    result=gallery.validate(images,faces,{n:safe(V/n).read_bytes() for n in files})
    expected.update({n:V/n for n in files if n!='index.html'})
    assert sorted(expected)==result['localTargets']
    checks={}
    for ref,p in expected.items():
        assert (V/ref).resolve(strict=True)==safe(p)
        with Image.open(safe(p)) as im:
            im.load()
            assert im.format=='PNG'
            checks[ref]=dict(sha256=sha(p),size=im.size)
        if ref.startswith('mip'):assert sha(p)==vf['outputs'][p.as_posix()]
    save('review',dict(**result,identity=vf['identity'],sources=sources,targets=checks,
        indexSHA256=sha(V/'index.html'),mode='offline, no runtime or browser capture'))
    print('panels',result['panels'],'sheets',len(result['sheets']),'links',len(checks))
    return [helper,R/'review.json',*[V/n for n in files]]
