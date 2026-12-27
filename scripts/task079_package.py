"""Task079. CP018 only. No fallback to UnityPy's automatic companion discovery."""
import hashlib, json, struct, subprocess, sys, stat, os, zlib, io, shutil
from pathlib import Path
from collections import defaultdict, Counter
from PIL import Image,ImageDraw,ImageChops,ImageFilter
import UnityPy,texture2ddecoder as bc
from UnityPy.helpers.MeshHelper import MeshHandler

if not __debug__:raise RuntimeError('assertions required')
ROOT=Path(r'__WORK_VOLUME__\OAG-Workspace')
assert Path.cwd()==ROOT==ROOT.resolve(strict=True)
P=Path('artifacts/task076/package')
A=Path('artifacts/task079')
R=Path('reports/task079')
Q=A/'package'
STREAM='sharedassets2.assets.resS'
HEAD='3b1787b7365a70cb5a320069c6beac8d20441baa'
PARENT='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
files={'resources.assets':'R','sharedassets1.assets':'S1','sharedassets2.assets':'S2'}
def check(p,folder=False):
    p=ROOT/p
    assert p.is_relative_to(ROOT) and '..' not in p.parts
    for d in [p,*p.parents]:
        if d==ROOT:break
        st=d.lstat()
        assert not (st.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT) and d.resolve(strict=True)==d,d
        if d!=p or folder:assert stat.S_ISDIR(st.st_mode)
        else:assert stat.S_ISREG(st.st_mode) and st.st_nlink==1,d
    return p
def directory(p):
    check(p.parent,True)
    if not p.exists():p.mkdir()
    check(p,True)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with check(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def j(p):return json.loads(check(Path(p)).read_text('utf-8-sig'))
def emit(p,b):
    check(p.parent,True)
    if p.exists():assert check(p).read_bytes()==b,('unknown or different output',p)
    else:
        with p.open('xb') as f:f.write(b)
    assert sha(p)==digest(b)
def save(n,d):emit(R/(n+'.json'),json.dumps(d,ensure_ascii=False,indent=1,sort_keys=True).encode('utf8'))
def identity(h):return digest(json.dumps(h,sort_keys=True,separators=(',',':')).encode())
def verify():
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD','HEAD^'],text=True).split()==[HEAD,'4b5db0ad1220ae4af887658cdf03bdf9f61d731d']
    e=j('reports/checkpoint018/evidence.json')['verified']
    assert Path(e['package'])==P and e['identitySHA256']==PARENT
    check(P,True)
    assert {p.name for p in P.iterdir()}==set(e['fullPackage'])=={f+s for f in files for s in ('','.resS')}
    h={f:sha(P/f) for f in sorted(e['fullPackage'])}
    assert h==e['fullPackage'] and identity(h)==PARENT
    return h
def source(o,t):
    s=o.read();rd=s.m_RD
    assert not s.m_SpriteAtlas.m_PathID and rd.texture.m_FileID==0 and rd.texture.m_PathID==400
    assert s.m_Name=='AlissaPortrait' and (s.m_Rect.width,s.m_Rect.height)==(1024,1024)
    assert (s.m_Pivot.x,s.m_Pivot.y)==(.5,.5) and rd.settingsRaw==64
    uv=[getattr(rd.uvTransform,a) for a in 'xyzw']
    assert uv==[100,512,100,512] and s.m_PixelsToUnits==100
    assert t.m_Width==t.m_Height==1024 and t.m_TextureFormat==12 and t.m_MipCount==11
    st=t.m_StreamData
    assert (st.path,st.offset,st.size)==(STREAM,245274848,1398128)
    with (P/STREAM).open('rb') as f:
        f.seek(st.offset);tex=f.read(st.size)
    old=j('reports/task078/coverage.json')
    assert digest(tex)==old['textures']['S2:400']['CP'][-1]
    mesh=MeshHandler(rd,o.version);mesh.process()
    verts=[(x*100+512,y*100+512) for x,y,z in mesh.m_Vertices]
    tris=[list(t) for group in mesh.get_triangles() for t in group]
    mask=Image.new('L',(1024,1024));draw=ImageDraw.Draw(mask)
    for tri in tris:draw.polygon([verts[i] for i in tri],fill=255)
    img=Image.frombytes('RGBA',mask.size,bc.decode_bc3(tex,1024,1024),'raw','BGRA')
    masked=Image.composite(img,Image.new('RGBA',mask.size),mask).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    assert digest(masked.tobytes())==old['sprites']['S2:1562']['CP']
    rect=rd.textureRect
    geometry=dict(uv=uv,pivot=[.5,.5],textureRect=[rect.x,rect.y,rect.width,rect.height],packing=rd.settingsRaw,atlas=None,
        vertices=verts,triangles=tris,maskSHA256=digest(mask.tobytes()),meshPixels=mask.histogram()[255],visibleBBoxTop=masked.getbbox(),visiblePixels=sum(masked.getchannel('A').histogram()[1:]),
        orientation='Unity bottom-up XY, pixel UV = local * 100 + (512,512), vertical flip for review PNG',meshRGBA=digest(masked.tobytes()),textureSHA256=digest(tex))
    return masked,geometry,tex
def preflight():
    h=verify()
    print('verified',identity(h),flush=True)
    directory(A);directory(R)
    objs={};ext={}
    for n,a in files.items():
        data=(P/n).read_bytes();assert digest(data)==h[n]
        f=UnityPy.load(data).file
        ext[a]=[a]+[files.get(Path(x.path).name,Path(x.path).name) for x in f.externals]
        for i,o in f.objects.items():objs[f'{a}:{i}']=o
    def ptr(k,p):
        f,i=struct.unpack_from('<iq',objs[k].get_raw_data(),p)
        return f'{ext[k.split(":")[0]][f]}:{i}'
    chain=[['S2:8021',48,'S2:9040'],['S2:9041',216,'S2:9040'],['S2:9040',260,'S2:10724'],['S2:8024',120,'S2:10724'],['S2:10724',88,'S2:1562'],['R:19888',272,'R:3124']]
    assert all(ptr(k,p)==v for k,p,v in chain)
    assert objs['S2:9040'].peek_name()=='AlissaCharacter' and objs['S2:10724'].peek_name()=='AlissaPortrait'
    assert objs['R:3124'].peek_name()=='Alissa_Normal01'
    target=objs['S2:400'].read();masked,geom,tex=source(objs['S2:1562'],target)
    src=io.BytesIO();masked.save(src,format='PNG')
    st=target.m_StreamData
    streams=defaultdict(list);uses=[];candidates=[];counts=Counter()
    for k,o in objs.items():
        a=k.split(':')[0];t=o.type.name;counts[t]+=1
        def match(v):return v and v.m_PathID==400 and ext[a][v.m_FileID]=='S2'
        if t=='Sprite':
            v=o.read()
            if match(v.m_RD.texture) or match(v.m_RD.alphaTexture):uses.append(k)
        elif t=='SpriteAtlas':
            for _,rd in o.read().m_RenderDataMap:
                if match(rd.texture) or match(rd.alphaTexture):uses.append(k)
        elif t in ('Texture2D','Mesh','Cubemap','Texture2DArray','Texture3D','CubemapArray'):
            d=getattr(o.read(),'m_StreamData',None)
            if d and d.path:
                assert d.path in h and d.path==next(n+'.resS' for n,ab in files.items() if ab==a),(k,d.path)
                assert d.offset+d.size<=(P/d.path).stat().st_size
                streams[d.path].append([d.offset,d.offset+d.size,k])
        elif 'S2' in ext[a]:
            raw=o.get_raw_data()
            for i in (400,1562,10724):
                sig=struct.pack('<iq',ext[a].index('S2'),i);p=raw.find(sig)
                while p>=0:
                    if p%4==0:candidates.append([k,t,p,'S2:'+str(i)])
                    p=raw.find(sig,p+1)
    assert uses==['S2:1562'],uses
    users=[r for r in streams[STREAM] if r[0]<st.offset+st.size and r[1]>st.offset]
    assert users==[[st.offset,st.offset+st.size,'S2:400']],users
    print('candidates',len(candidates),candidates[:15],flush=True)
    protection={k:digest(objs[k].get_raw_data()) for k in ['R:3001','S2:400','S2:1562','S2:9040','S2:10724','S2:8021','S2:8024','S2:9041','R:19888','R:3124','S2:7484','S2:7469','S1:44428']}
    levels=[];off=st.offset
    for i in range(11):
        w=1024>>i;size=max(1,w//4)**2*16
        levels.append(dict(level=i,width=w,height=w,offset=off,size=size));off+=size
    assert off==st.offset+st.size
    emit(A/'source.png',src.getvalue())
    save('preflight',dict(head=HEAD,parent=PARENT,files=h,chain=chain,geometry=geom,format='BC3 DXT5',levels=levels,bytes=st.size,stream=st.path,
        inputs={str(p):sha(p) for p in map(Path,['reports/checkpoint018/evidence.json','reports/task078/inventory.json','reports/task078/coverage.json'])},
        external=ext,counts=counts,users=uses,streamEntries={n:len(v) for n,v in streams.items()},overlaps=users,nonSpriteAlignedCandidates=candidates,
        protectedObjects=protection,sourceSHA256=digest(src.getvalue())))
    print('source',masked.getbbox(),flush=True)

if __name__=='__main__' and sys.argv[1:]==['preflight']:preflight()

def level_pixels(b,w):
    return Image.frombytes('RGBA',(w,w),bc.decode_bc3(b,w,w),'raw','BGRA')

def encode(pre,source0,selected0,tex):
    """Color-only BC3. Keep alpha bytes, transparent padding blocks and the low-detail tail."""
    import etcpak
    src,art=[im.transpose(Image.Transpose.FLIP_TOP_BOTTOM) for im in (source0,selected0)]
    assert src.mode==art.mode=='RGBA' and src.size==art.size==(1024,1024)
    assert src.getchannel('A').tobytes()==art.getchannel('A').tobytes()
    # Preflight source is mesh-masked; preserve all nonvisible input RGB from the parent texture.
    binary=lambda v:v.point(lambda a:255 if a else 0)
    red,green,blue,alpha=ImageChops.difference(src,art).split()
    active=ImageChops.darker(binary(src.getchannel('A')),binary(ImageChops.lighter(red,ImageChops.lighter(green,blue))))
    assert active.getbbox()
    delta=bytearray();levels=[];result=bytearray(tex)
    offset=pre['levels'][0]['offset']
    for row in pre['levels']:
        m=row['level'];w=row['width'];pos=row['offset'];start=pos-offset
        blocks=[];info=dict(row,blocks=blocks)
        levels.append(info)
        if m>6:
            info['status']='preserve <=8px'
            continue
        raw=tex[start:start+row['size']];base=level_pixels(raw,w)
        if m:
            active=binary(active.resize((w,w),Image.Resampling.BOX))
            # RGBA resize in Pillow uses premultiplied alpha. Apply only the art difference,
            # avoiding a replacement of the source's existing edge treatment in lower mips.
            new,old=[im.resize((w,w),Image.Resampling.BOX) for im in (art,src)]
            desired=Image.frombytes('RGBA',(w,w),bytes(max(0,min(255,b+n-o)) for b,n,o in zip(base.tobytes(),new.tobytes(),old.tobytes())))
        else:
            desired=base.copy();desired.paste(art,mask=active)
        assert desired.getchannel('A').tobytes()==base.getchannel('A').tobytes()
        mask=ImageChops.darker(active,binary(base.getchannel('A')))
        eligible=binary(mask.resize((w//4,w//4),Image.Resampling.BOX))
        rawNew=etcpak.compress_bc3(desired.tobytes(),w,w)
        assert len(rawNew)==len(raw)
        bx=base.load();tx=desired.load();nx=level_pixels(rawNew,w).load()
        # Reject a block when color quantization would outweigh the requested change.
        def error(x,y,b):
            r,g,blue,a=tx[x,y];r0,g0,b0,_=b[x,y]
            return ((r-r0)**2+(g-g0)**2+(blue-b0)**2)*a
        before=after=0
        for idx,hit in enumerate(eligible.tobytes()):
            if not hit:continue
            y,x=divmod(idx,w//4);u=idx*16+8
            a=raw[u:u+8];b=rawNew[u:u+8]
            if a==b:continue
            current=trial=0
            for j in range(4*y,4*y+4):
                for i in range(4*x,4*x+4):
                    current+=error(i,j,bx)
                    trial+=error(i,j,nx)
            if current<=trial:continue
            before+=current;after+=trial
            block=pos+u-8
            result[start+u:start+u+8]=b
            delta.extend(struct.pack('<I8s8s',block,a,b))
            blocks.append(block)
        info.update(status='RGB only',eligible=eligible.histogram()[255],priorWeightedSSE=before,
                    encodedWeightedSSE=after,maskSHA256=digest(mask.tobytes()))
    assert levels[0]['blocks'] and len(tex)==len(result)
    return bytes(result),levels,zlib.compress(delta,9)

def build():
    h=verify();pre=j(R/'preflight.json')
    assert h==pre['files'] and pre['parent']==PARENT and pre['head']==HEAD
    assert sha(A/'source.png')==pre['sourceSHA256']
    assert pre['users']==['S2:1562'] and pre['overlaps']==[[245274848,246672976,'S2:400']]
    assert pre['nonSpriteAlignedCandidates']==[['S2:8024','MonoBehaviour',120,'S2:10724'],['S2:9040','MonoBehaviour',260,'S2:10724'],['S2:10724','MonoBehaviour',88,'S2:1562']]
    o=UnityPy.load((P/'sharedassets2.assets').read_bytes()).file.objects
    src,g,tex=source(o[1562],o[400].read())
    assert json.loads(json.dumps(g))==pre['geometry'] and pre['stream']==STREAM
    assert len(pre['levels'])==11
    at=245274848
    for i,row in enumerate(pre['levels']):
        w=1024>>i;size=max(1,w//4)**2*16
        assert row==dict(level=i,width=w,height=w,offset=at,size=size)
        at+=size
    assert at==245274848+len(tex)
    png=check(A/'selected.png').read_bytes()
    art=Image.open(io.BytesIO(png))
    assert art.format=='PNG' and art.mode=='RGBA' and art.size==src.size
    data,levels,delta=encode(pre,src,art,tex)
    start=pre['levels'][0]['offset']
    blob=bytearray((P/STREAM).read_bytes())
    assert digest(blob)==h[STREAM] and blob[start:at]==tex
    blob[start:at]=data
    expected=dict(h);expected[STREAM]=digest(blob)
    assert expected[STREAM]!=h[STREAM]
    deltaPath=A/'undo.zlib'
    allow=dict(parent=PARENT,files=h,stream=STREAM,sourceSHA256=pre['sourceSHA256'],selectedSHA256=digest(png),
               preflightSHA256=sha(R/'preflight.json'),chain=pre['chain'],protectedObjects=pre['protectedObjects'],
               targets=['S2:9040','S2:10724','S2:1562','S2:400'],levels=levels,expected=expected,
               protection='No serialized writes. P0/P1, NPC R:19888 → R:3124, all dialogue, AA/DLC and battle images excluded.',
               format='BC3. Absolute 16-byte block starts, permit only +8..+15. Top-down art flipped to Unity orientation.',
               selection='mip0 alpha-visible RGB difference mask; project by 2x2 OR for mip1-6, intersect nonzero parent alpha. No transparent-only blocks. Preserve mip7-10.',
               method='etcpak BC3 color. Lower levels add alpha-weighted BOX color deltas to original mip. Blocks accepted only on improvement of alpha-weighted squared color error.',
               delta=str(deltaPath),deltaSHA256=digest(delta),deltaFormat='zlib little-endian <I8s8s> stream block start, old RGB bytes, new RGB bytes')
    manifest=R/'allowlist.json'
    if Q.exists():
        check(Q,True)
        assert manifest.exists() and j(manifest)==allow,'unknown package owner'
        assert {p.name for p in Q.iterdir()}<=h.keys()
        for p in Q.iterdir():assert sha(p)==expected[p.name],p
    save('allowlist',allow)
    assert j(manifest)==allow and sha(A/'selected.png')==allow['selectedSHA256']
    emit(deltaPath,delta)
    assert sha(deltaPath)==allow['deltaSHA256']
    directory(Q)
    print('approved RGB blocks', [len(z['blocks']) for z in levels],flush=True)
    for name in sorted(h):
        out=Q/name
        if not out.exists():
            check(Q,True)
            with out.open('xb') as f:
                if name==STREAM:f.write(blob)
                else:
                    with check(P/name).open('rb') as f0:shutil.copyfileobj(f0,f,1024*1024)
        assert not check(out).samefile(P/name) and sha(out)==expected[name] and out.stat().st_size==(P/name).stat().st_size
    assert {p.name for p in Q.iterdir()}==h.keys() and verify()==h
    save('build',dict(parent=PARENT,files=expected,identity=identity(expected),allowlistSHA256=sha(manifest),
                      selectedSHA256=allow['selectedSHA256'],delta=str(deltaPath),deltaSHA256=digest(delta),
                      deltaBytes=len(delta),blocks=sum(len(z['blocks']) for z in levels),candidate=str(Q),
                      state='BUILT_AWAITING_INDEPENDENT_VERIFICATION'))
    print('candidate',identity(expected))
if __name__=='__main__' and sys.argv[1:]==['build']:build()

