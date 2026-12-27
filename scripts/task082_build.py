"""One direct child of Task081. Only colour halves of isolated BC3 blocks may differ."""
from task082_base import *
import shutil,gc
assert sha(T/'task079_package.py')=='77a9fdb37dc238b0bd590fe414bded6d9cd159951e52ba4bb8df3d0880f8df0c'
from task079_package import encode
from task082_fields import inspect_fields

def consumers(hp,pre):
    # Check object-level pointer matches in addition to deserialised Sprite/Atlas and interval checks.
    pkg=Package(P,hp)
    targets={i:[] for row in ROWS.values() for i in row[1:]}
    for i,o in pkg.obj.items():
        ext=pkg.ext[i.split(':')[0]]
        if 'S2' not in ext:continue
        raw=o.get_raw_data()
        for target in targets:
            pat=struct.pack('<iq',ext.index('S2'),target)
            pos=raw.find(pat)
            while pos!=-1:
                if pos%4==0:targets[target].append([i,pos,o.type.name])
                pos=raw.find(pat,pos+1)
    fields_by_sprite=inspect_fields(pkg)
    for k,(e,w,s,t) in ROWS.items():
        fields=pre['ownership'][k]['fields']
        assert sorted((i,p) for i,p,_ in targets[w])==sorted((i,p) for i,_,p,_ in fields['consumers'])
        assert [(i,p) for i,p,_ in targets[s]]==[(key(w),fields['offset'])]
        sprite=fields_by_sprite[key(s)]
        assert sprite['actualTexture']==key(t) and sprite['offset']==[120,120,124,120,116,120][int(k)-1]
        assert [key(s),sprite['offset'],'Sprite'] in targets[t]
        for i,p,tp in targets[t]:
            if i==key(s):continue
            assert tp=='Sprite' and (i,p,t) in [('S2:2136',184,435),('S2:2288',164,400)],(i,p,t)
            rd=fields_by_sprite[i]
            assert not rd['alpha']['m_PathID'] and not rd['secondary']
            if t==435:
                assert rd['words'][:3]==(1,0,435) and rd['indexCount']==435 and rd['actualTexture']=='S2:140'
            else:assert rd['words'][5:7]==(0,400) and rd['vertexCount']==400 and rd['actualTexture']=='S2:800'
    return dict(matches=targets,fields=fields_by_sprite)

def main():
    pre=read(R/'preflight.json')
    hp=pre['parent']
    assert identity(hp)==PARENT and pre['head']==HEAD
    matches=consumers(hp,pre)
    gc.collect()
    rows={};patches=[];intervals=[];ledger={}
    for person in ['daryl','misasa','selene','elan']:
        ledger.update(read(R/(person+'.json'))['rows'])
    assert set(ledger)==set(CODES)
    blob=bytearray(safe(P/stream).read_bytes())
    assert digest(blob)==hp[stream]
    for k in ROWS:
        r=pre['entries'][k]
        lo,hi=r['start'],r['stop']
        assert all(hi<=a or lo>=b for a,b in intervals)
        intervals.append((lo,hi))
        assert digest(blob[lo:hi])==r['texture']
    for k in CODES:
        r=pre['entries'][k]
        lo,hi=r['start'],r['stop']
        src=Image.open(safe(S/(k+'.png')))
        dest=D/(k+'.png')
        art=Image.open(safe(dest))
        assert sha(dest)==ledger[k]['selected'] and pixels(art)==ledger[k]['rgba']
        assert pixels(src)==r['rgba'] and pixels(art.getchannel('A'))==r['geometry']['alpha']
        tex=bytes(blob[lo:hi])
        data,levels,delta=encode(r,src,art,tex)
        assert len(data)==len(tex) and len(levels)==11
        # Reconstruct the putative output from its exact RGB addresses without allowing any other write.
        records=iter(struct.iter_unpack('<I8s8s',zlib.decompress(delta)))
        check=bytearray(tex)
        for m,row in enumerate(levels):
            assert row['blocks']==sorted(set(row['blocks'])) and (m<=6 or not row['blocks'])
            count=0
            for addr in row['blocks']:
                pos,prior,new=next(records)
                assert pos==addr and row['offset']<=addr<=row['offset']+row['size']-16 and (addr-lo)%16==0
                x=pos-lo+8
                assert check[x:x+8]==prior and data[x:x+8]==new and prior!=new
                check[x:x+8]=new
                count+=sum(i!=j for i,j in zip(prior,new))
            row['expectedChangedBytes']=count
        assert next(records,None) is None and data==check and data!=tex
        patches.append((lo,zlib.decompress(delta)))
        blob[lo:hi]=data
        rows[k]=dict(selected=dest.as_posix(),selectedSHA256=sha(dest),source=r['rgba'],objects=r['ids'],
          streamRange=[lo,hi],textureSHA256=r['texture'],expectedTextureSHA256=digest(data),levels=levels,
          changedBytes=sum(m['expectedChangedBytes'] for m in levels))
        print(k,[len(m['blocks']) for m in levels],rows[k]['changedBytes'],flush=True)
    assert digest(blob[intervals[-1][0]:intervals[-1][1]])==pre['entries']['06']['texture']
    delta=zlib.compress(b''.join(data for _,data in sorted(patches)),9)
    expected={**hp,stream:digest(blob)}
    allow=dict(task='Task082',head=HEAD,parent=PARENT,files=hp,preflightSHA256=sha(R/'preflight.json'),stream=stream,
        expected=expected,expectedIdentity=identity(expected),deltaSHA256=digest(delta),rows=rows,
        rawCandidates=matches,protectedCount=len(pre['protected']),unchangedAlissa=pre['entries']['06']['texture'],
        permit=dict(address='rows[code].levels[mip].blocks, absolute byte offsets',startInclusive=8,endExclusive=16,stride=16),
        policy='Visible RGB projection only. Alpha-weighted squared error must decrease. Keep every alpha byte, transparent-only blocks and mip 7–10.',
        reverse='zlib <I8s8s> absolute block address, 081 colour, 082 colour, ascending')
    mf=R/'allowlist.json'
    undo=A/'undo.zlib'
    if Q.exists():
        safe(Q,True)
        assert mf.exists() and read(mf)==json.loads(json.dumps(allow)) and sha(undo)==digest(delta)
        assert {p.name for p in Q.iterdir()}<=hp.keys()
        for p in Q.iterdir():assert sha(p)==expected[p.name]
    save('allowlist',allow)
    assert read(mf)==json.loads(json.dumps(allow))
    emit(undo,delta)
    assert sha(undo)==allow['deltaSHA256']
    mkdir(Q)
    for n in v.names:
        out=Q/n
        if not out.exists():
            safe(Q,True)
            with out.open('xb') as f:
                if n==stream:f.write(blob)
                else:
                    with safe(P/n).open('rb') as src:shutil.copyfileobj(src,f,4<<20)
        assert sha(out)==expected[n] and out.stat().st_size==(P/n).stat().st_size
    assert len({(st.st_dev,st.st_ino) for d in [P,Q,BASE] for n in hp for st in [safe(d/n).stat()]})==18
    assert sorted(p.name for p in Q.iterdir())==v.names
    result=dict(identity=identity(expected),parent=PARENT,files=expected,allowlistSHA256=sha(mf),deltaSHA256=digest(delta),deltaBytes=len(delta),
        changedBlocks=sum(len(m['blocks']) for row in rows.values() for m in row['levels']),changedBytes=sum(row['changedBytes'] for row in rows.values()),
        state='AWAITING_DISK_VERIFICATION')
    save('build',result)
    print(result['identity'],result['changedBlocks'],result['changedBytes'])
    return [R/'build.json',mf,undo,T/'task082_fields.py',*sorted(Q.iterdir())]
