"""Task082. Strict local paths, immutable production inputs and disk projection."""
import hashlib,struct,stat,json,sys,subprocess,zlib
from pathlib import Path
from PIL import Image,ImageChops
ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
assert __debug__ and sys.dont_write_bytecode and ROOT==Path.cwd()==ROOT.resolve(strict=True)
for path in [ROOT,ROOT/'scripts',ROOT/'scripts/task079_verify.py']:
    assert path.resolve(strict=True)==path and not path.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT
assert path.stat().st_nlink==1 and hashlib.sha256(path.read_bytes()).hexdigest()=='0697864515d65c19cbed7e0cedb4a72fe93aa9422fca5a262ce843943458c585'
import task079_verify as v
from task079_verify import safe,hashfile as sha,sha as digest,identity,stream,package,Package,mask_rgba,pixels,png
assert Path(v.__file__).resolve(strict=True)==path
BASE=Path('artifacts/task076/package')
P=Path('artifacts/task081/package')
A=Path('artifacts/task082')
R=Path('reports/task082')
Q=A/'package'
T=Path('scripts')
S=A/'source'
D=A/'selected'
V=A/'review'
B=Path('artifacts/task080/B.png')
CP='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
PARENT='dcdcd42fffc63b70f9d00eeca0c7704006949d67d94efa60065dce8d7af185ff'
ALISSA='fa0df339bfadd3e8c57ab8d25986dd2c77be40e122189cae065100a9e0048589'
HEAD='3b1787b7365a70cb5a320069c6beac8d20441baa'
DELTA81=Path('artifacts/task081/undo.zlib')
ROWS={'01':(10937,10725,1631,435),'02':(9089,10728,1598,418),'03':(10282,10727,1776,518),
      '04':(9131,9134,2291,802),'05':(10944,10726,2313,816),'06':(9040,10724,1562,400)}
NAMES=['达瑞尔','弥砂莎 · 有印记','弥砂莎 · 无印记','塞琳','艾兰','艾莉莎 · B']
CODES=list(ROWS)[:5]
def key(i):return 'S2:'+str(i)
def read(p):return json.loads(safe(p).read_text('utf-8-sig'))
def mkdir(p):
    assert p==R or p.is_relative_to(A)
    safe(p.parent,True)
    if not p.exists():p.mkdir()
    safe(p,True)
def emit(p,buf):
    assert (p.is_relative_to(A) or p.is_relative_to(R)) and not p.is_relative_to(Q)
    v.emit(p,buf)
def save(n,obj):emit(R/(n+'.json'),(json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode())
def head():
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip()==HEAD
def parents():
    head()
    cp=package(BASE);hp=package(P)
    assert cp==read('reports/checkpoint018/evidence.json')['verified']['fullPackage'] and identity(cp)==CP
    old=read('reports/task081/verification.json')
    assert old['status']=='OFFLINE_VERIFIED' and old['parent']==cp and hp==old['files'] and identity(hp)==PARENT
    assert [n for n in hp if hp[n]!=cp[n]]==[stream]
    assert sha(DELTA81)==old['recovery']['sha256']=='fd5cf2687c9d871b93c9498beb03d973ac668f7553f01fcae2a84333b737b9ec'
    return cp,hp
def reverse(buf,delta,addresses):
    z=zlib.decompressobj()
    rec=z.decompress(delta,20*len(addresses)+1)
    assert z.eof and not z.unused_data and not z.unconsumed_tail and len(rec)==20*len(addresses)
    for at,(pos,prior,current) in zip(addresses,struct.iter_unpack('<I8s8s',rec),strict=True):
        assert pos==at and prior!=current and buf[pos+8:pos+16]==current
        buf[pos+8:pos+16]=prior
def addresses81():
    m=read('reports/task081/allowlist.json')
    assert m['parent']==CP and m['expectedIdentity']==PARENT and m['deltaSHA256']==sha(DELTA81)
    return [x for level in m['levels'] for x in level['blocks']]
def extract(pkg,k):
    entry,wrap,sprite,tid=map(key,ROWS[k])
    s,rd,tex=pkg.sprite(sprite)
    assert tex==tid and not s.m_SpriteAtlas.m_PathID and rd.settingsRaw==64
    uv=[getattr(rd.uvTransform,i) for i in 'xyzw']
    assert uv==[100,512,100,512] and (s.m_Rect.width,s.m_Rect.height,s.m_PixelsToUnits)==(1024,1024,100)
    t=pkg.obj[tex].read();st=t.m_StreamData
    assert (t.m_Width,t.m_Height,t.m_TextureFormat,t.m_MipCount,st.path)==(1024,1024,12,11,stream)
    raw,img=pkg.tex(tex)
    out,mask,geom=mask_rgba(pkg.obj[sprite],s,rd,img)
    assert not ImageChops.subtract(img.getchannel('A'),mask).getbbox()
    levels=[];at=st.offset
    for m in range(11):
        w=1024>>m;size=max(4,w)**2
        levels.append(dict(level=m,width=w,height=w,offset=at,size=size));at+=size
    assert at==st.offset+st.size and len(raw)==st.size
    geom.update(uv=uv,rect=[getattr(rd.textureRect,f) for f in ['x','y','width','height']],pivot=[s.m_Pivot.x,s.m_Pivot.y],
        bbox=out.getbbox(),atlas=None,mode='1024 BC3, Unity bottom-up to PNG top-down',alpha=pixels(out.getchannel('A')))
    row=dict(name=s.m_Name,ids=ROWS[k],geometry=geom,levels=levels,start=st.offset,stop=at,texture=digest(raw),rgba=pixels(out),
             serialized={i:digest(pkg.obj[i].get_raw_data()) for i in (entry,wrap,sprite,tex)})
    return out,raw,json.loads(json.dumps(row))
def inspect(pkg):
    inv=read('reports/task078/inventory.json')
    chain={};uses={t:[] for *_,t in ROWS.values()};spans=[]
    for k,(e,w,s,t) in ROWS.items():
        ref=inv['portraits'][key(w)]
        assert ref['sprite']==key(s) and pkg.ptr(key(w),ref['offset'])==key(s)
        assert all(pkg.ptr(i,b)==key(w) for i,_,b,_ in ref['consumers'])
        assert any(i==key(e) and kind==('EventDecisionResult' if k=='03' else 'Character') for i,kind,*_ in ref['consumers'])
        chain[k]=ref
    assert pkg.ptr('S2:10282',852)=='S2:10727'
    for i,o in pkg.obj.items():
        tp=o.type.name
        if tp=='Sprite':items=[o.read().m_RD]
        elif tp=='SpriteAtlas':items=[item for _,item in o.read().m_RenderDataMap]
        else:items=[]
        for rd in items:
            for ptr in [rd.texture,rd.alphaTexture,*[x.texture for x in (getattr(rd,'secondaryTextures',None) or [])]]:
                if ptr.m_PathID in uses and pkg.ref(i,ptr)==key(ptr.m_PathID):uses[ptr.m_PathID].append(i)
        if stream.encode() in o.get_raw_data():
            assert tp=='Texture2D'
            st=o.read().m_StreamData
            assert st.path==stream and i.startswith('S2:') and st.offset+st.size<=(pkg.folder/stream).stat().st_size
            spans.append((st.offset,st.offset+st.size,i))
    for k,(_,_,s,t) in ROWS.items():
        assert uses[t]==[key(s)],uses
        st=pkg.obj[key(t)].read().m_StreamData
        matches=[i for p,q,i in spans if p<st.offset+st.size and q>st.offset]
        assert matches==[key(t)],matches
        chain[k]=dict(fields=chain[k],textureUsers=uses[t],overlappingOwners=matches)
    return chain,len(spans)
def preflight():
    cp,hp=parents()
    old=read('reports/task081/verification.json')
    buf=bytearray(safe(P/stream).read_bytes())
    addresses=addresses81()
    reverse(buf,safe(DELTA81).read_bytes(),addresses)
    assert digest(buf)==cp[stream] and len(addresses)==old['changedBlocks']
    del buf
    print('Both package hashes and 081 rollback confirmed',flush=True)
    pkg=Package(P,hp)
    chain,num=inspect(pkg)
    cov=read('reports/task078/coverage.json')
    expected=old['controls']
    changed={key(ROWS[k][2]) for k in CODES}
    assert len(expected)==135 and changed<=expected.keys() and 'S2:1562' not in expected
    assert pkg.fingerprints(expected,cov['sprites'])==expected
    controls={k:row for k,row in expected.items() if k not in changed}
    controls.update(pkg.fingerprints(['S2:1562'],{}))
    assert len(controls)==131 and controls['S2:1562'][2]==ALISSA and 'R:3001' in controls
    frames={};rows={}
    for k in ROWS:
        im,raw,row=extract(pkg,k)
        if k=='06':
            assert row['rgba']==ALISSA
            assert all(digest(raw[r['start']-row['start']:r['stop']-row['start']])==r['candidate'] for r in old['levels'])
        else:
            assert row['rgba']==expected[key(ROWS[k][2])][2]
            assert row['texture']==cov['textures'][key(ROWS[k][3])]['CP'][-1]
        rows[k]=row;frames[k]=png(im)
        print(k,row['name'],row['geometry']['bbox'],row['start'],flush=True)
    assert not Q.exists()
    for d in (A,R,S):mkdir(d)
    assert set(p.name for p in A.iterdir())=={'source'} and {p.name for p in R.iterdir()}<={'preflight.json'}
    assert {p.name for p in S.iterdir()}<={k+'.png' for k in ROWS}
    for k,data in frames.items():emit(S/(k+'.png'),data)
    save('preflight',dict(head=HEAD,base=cp,parent=hp,cp=CP,identity=PARENT,undo81=sha(DELTA81),undo81Records=len(addresses),
         entries=rows,ownership=chain,streamReferences=num,protected=controls,moved={k:expected[k] for k in sorted(changed)}))
if __name__=='__main__':preflight()
