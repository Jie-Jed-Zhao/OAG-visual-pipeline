"""Recompose both real loadouts from each approved source and the union."""
from task045_build import *
import task043_render as ar
import task044_render as ma
def pixels(im):
    assert im.getbbox()
    return hashlib.sha256(im.tobytes()).hexdigest()
def frames(r,path):
    r.use(path) if r is ar else r.switch(path)
    result={}
    for i,s in enumerate([ar.role] if r is ar else ma.samples):
        args=[] if r is ar else [s]
        result[str(i)+'Portrait']=pixels(r.still(*args))
        for p in r.poses:
            im,log=r.unit(*args,p)
            assert log
            result[str(i)+p]=[pixels(im),log]
    return result
def controls(path):
    ma.switch(path)
    ma.style(ma.samples[0])
    return [pixels(ma.static(ma.parts(*args))) for args in [('M',1,3,2),('F',3,6)]]
if __name__=='__main__':
    b=read(base/'build.json')
    t.check(pkg,b['candidate'])
    results={}
    for r,d in [(ar,sources[0]),(ma,sources[1])]:
        if r is ar:ar.init('r1')
        else:ma.init()
        t.check(d/'package',read(d/'audit.json')['candidate'])
        expected=frames(r,d/'package')
        actual=frames(r,pkg)
        assert actual==expected
        results[r.__name__]=actual
        print(r.__name__,len(actual),flush=True)
        r.textures.clear()
    controlsB=controls(parent)
    assert controlsB==controls(pkg)
    t.check(pkg,b['candidate'])
    assert b['saves']==t.prev.savehash()
    save(base/'frames.json',dict(candidate=b['candidate'],build=digest(base/'build.json'),matches=results,controls=controlsB))
