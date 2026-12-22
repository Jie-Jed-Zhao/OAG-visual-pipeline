"""Independent reload, inverse and decoded sprite checks."""
from task045_build import *
import task044_base as r

def scan(folder,keys,locks):
    r.switch(folder)
    result={}
    for k in sorted(keys,key=lambda k:r.inv['sprites'].get(k,[None,None,k])[2]):
        if len(r.textures)>3:r.textures.clear()
        im=r.get(k)[0]
        result[k]=[r.pixels[k],hashlib.sha256(r.alpha(im).tobytes()).hexdigest()]
        if k in locks:assert r.pixels[k]==locks[k],k
    return result

def audit():
    b=read(base/'build.json')
    t.check(pkg,b['candidate'])
    assert digest(undo)==b['undo']
    raw=zlib.decompress(undo.read_bytes())
    data=bytearray((pkg/stream).read_bytes())
    addresses=offsets(parent/stream,pkg/stream)
    assert len(raw)==20*len(addresses)==20*b['blocks']
    for j,(p,size,old) in zip(addresses,struct.iter_unpack('<QI8s',raw)):
        assert j==p and size==8
        data[p:p+8]=old
    restored=dict(b['candidate'])
    restored[stream]=hashlib.sha256(data).hexdigest()
    del data
    assert restored==B==b['parent']
    r.start()
    locks=read(root/'artifacts/task040/review.json')['protected']
    audits=[read(d/'audit.json') for d in sources]
    keys=set(locks).union(*(a['fingerprints'] for a in audits))
    textures=set().union(*(v['textures'] for v in b['inputs'].values()))
    keys.update(k for k,v in r.inv['sprites'].items() if v[2] in textures)
    before=scan(parent,keys,locks)
    after=scan(pkg,keys,locks)
    changed={k for k in keys if before[k]!=after[k]}
    assert changed==set(b['targets']) and all(before[k][1]==after[k][1] for k in keys)
    for a in audits:
        for k,v in a['fingerprints'].items():
            assert v==(after if k in a['changed'] else before)[k],k
    assert history()==b['history']
    t.check(pkg,b['candidate'])
    save(base/'audit.json',dict(build=digest(base/'build.json'),candidate=b['candidate'],restored=restored,
        undo=digest(undo),protected=len(locks),checked=len(keys),changed=sorted(changed),alphaUnchanged=True,fingerprints=after))
    print(len(keys),len(changed),len(locks))
if __name__=='__main__':audit()
