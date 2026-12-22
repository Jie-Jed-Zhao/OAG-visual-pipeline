"""CP013-relative union. No installation writes."""
import hashlib, struct, shutil, zlib
from task041_install import root, read, original, t, pkg as parent, save
if not __debug__: raise RuntimeError("Assertions required")
base=root/'artifacts/task045'
pkg=base/'package'
stream='resources.assets.resS'
undo=base/(stream+'.undo')
cp=read(root/'reports/checkpoint013/evidence.json')
B=cp['jointSHA256']
sources=[root/'artifacts/task043/r1/v2',root/'artifacts/task044/v1']
digest=t.w.digest
def history():
    assert cp['originalSHA256']==original and cp['companionSHA256']==t.prev.companions[0]
    t.check(parent,B)
    hashes={'CP013':digest(root/'reports/checkpoint013/evidence.json')}
    for i,d in enumerate(sources,43):
        path=root/f'reports/task0{i}/summary.json'
        s=read(path)
        hashes[str(i)]=digest(path)
        for n,h in s.get('proof',s.get('bound')).items():
            p=d/n if n in ('audit.json','build.json','sample.json','plates.json','review.json','neck.json','fit.json') else d.parent/n
            assert digest(p)==h,p
        for n,h in s['images'].items():
            assert digest((d if i==43 else d/'plates')/n)==h,n
        b=read(d/'build.json')
        a=read(d/'audit.json')
        assert a['build']==digest(d/'build.json')
        assert a['candidate']==s['candidate']=={n:v['candidate'] for n,v in b['files'].items()}
        assert a['restored']==s['restored']==B=={n:v['before'] for n,v in b['files'].items()}
        assert {n for n in B if B[n]!=s['candidate'][n]}=={stream}
        assert set(a['changed'])==set(b['targets'])==set(s['changed'])
        assert digest(d/undo.name)==b['files'][stream]['undo']
        t.check(d/'package',s['candidate'])
    return hashes

def offsets(p,q):
    result=[]
    with p.open('rb') as f,q.open('rb') as g:
        pos=0
        while True:
            a=f.read(8<<20)
            b=g.read(8<<20)
            assert len(a)==len(b)
            if not a:return result
            for i in range(0,len(a),1024):
                if a[i:i+1024]!=b[i:i+1024]:
                    result.extend(pos+j for j in range(i,min(i+1024,len(a)),8)
                                  if a[j:j+8]!=b[j:j+8])
            pos+=len(a)

def build():
    import task044_base as r
    import task044_audit as audit
    t.w.no_reparse(base)
    base.mkdir(exist_ok=True)
    if not (base/'.gitignore').exists():(base/'.gitignore').write_text('*\n')
    h=history()
    r.start()
    # Historical decoder validates texture format, mip ranges and BC3 color offsets.
    for n in ('read','digest','inv','o','proof','collections','struct','hashlib','zlib'):
        setattr(audit,n,getattr(r,n))
    combined={}
    keys=set()
    info={}
    for d in sources:
        b=read(d/'build.json')
        positions=offsets(parent/stream,d/'package'/stream)
        changes,mips=audit.delta(d)
        assert positions==sorted(changes) and not combined.keys() & changes.keys()
        assert keys.isdisjoint(b['targets'])
        keys.update(b['targets'])
        combined.update(changes)
        info[d.parent.name+'/'+d.name]=dict(blocks=len(positions),mips=mips,textures=sorted(b['stats']),sprites=len(b['targets']))
    buf=bytearray((parent/stream).read_bytes())
    reverse=bytearray()
    for p,(old,new) in sorted(combined.items()):
        assert buf[p:p+8]==old
        reverse.extend(struct.pack('<QI8s',p,8,old))
        buf[p:p+8]=new
    C=dict(B)
    C[stream]=hashlib.sha256(buf).hexdigest()
    assert C[stream]==read(root/'reports/task044/summary.json')['merge']['simulatedStream']
    pkg.mkdir()
    for n in B:
        if n!=stream:shutil.copyfile(parent/n,pkg/n)
    with (pkg/stream).open('xb') as f:f.write(buf)
    with undo.open('xb') as f:f.write(zlib.compress(reverse))
    t.check(pkg,C)
    save(base/'build.json',dict(history=h,original=original,parent=B,candidate=C,inputs=info,overlap=0,
         blocks=len(combined),targets=sorted(keys),undo=digest(undo),saves=t.prev.savehash()))
    print(info,C[stream])
if __name__=='__main__':build()
