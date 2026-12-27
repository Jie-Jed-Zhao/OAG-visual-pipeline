"""Independent CP018 / Task079 readback. No imports of builders or previous entry points.
Run with project Python -B. --probe checks the unmodified parent without writing files."""
import hashlib, io, json, stat, struct, subprocess, sys, zlib
from collections import defaultdict
from pathlib import Path
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
import texture2ddecoder
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter

if not __debug__: raise RuntimeError('Assertions required')
root=Path(r'__WORK_VOLUME__\OAG-Workspace')
assert root==Path.cwd()==root.resolve(strict=True)
parent=Path('artifacts/task076/package')
art=Path('artifacts/task079')
candidate=art/'package'
report=Path('reports/task079')
stream='sharedassets2.assets.resS'
aliases={'sharedassets2.assets':'S2','sharedassets1.assets':'S1','resources.assets':'R'}
names=sorted(n+s for n in aliases for s in ('','.resS'))
cp='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
head='3b1787b7365a70cb5a320069c6beac8d20441baa'
def safe(path,folder=False):
    p=root/path
    assert p.is_relative_to(root) and '..' not in p.parts
    for d in [p,*p.parents]:
        s=d.lstat()
        assert not (s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT) and d.resolve(strict=True)==d,d
        if d!=p or folder: assert stat.S_ISDIR(s.st_mode),d
        else: assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,d
        if d==root:break
    return p
def sha(data):return hashlib.sha256(data).hexdigest()
def hashfile(p):
    with safe(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def identity(files):return sha(json.dumps(files,separators=(',',':'),sort_keys=True).encode())
def package(folder):
    assert sorted(x.name for x in safe(folder,True).iterdir())==names
    return {n:hashfile(folder/n) for n in names}
def emit(path,data):
    safe(path.parent,True)
    if path.exists(): assert safe(path).read_bytes()==data,('unrecognized prior result',path)
    else:
        with path.open('xb') as f:f.write(data)
    assert hashfile(path)==sha(data)
def png(img):
    b=io.BytesIO();img.save(b,'PNG');return b.getvalue()
inputs={}
def read(path):
    data=safe(path).read_bytes()
    inputs[str(path)]=sha(data)
    return json.loads(data.decode('utf-8-sig'))
def segment(folder,n,offset,size):
    assert n in names and n.endswith('.resS') and offset>=0 and size>0
    with safe(folder/n).open('rb') as f:
        f.seek(offset);data=f.read(size)
    assert len(data)==size
    return data
def decode(data,w,h,fmt):
    if fmt in (10,12):
        fun=texture2ddecoder.decode_bc3 if fmt==12 else texture2ddecoder.decode_bc1
        return Image.frombytes('RGBA',(w,h),fun(data,w,h),'raw','BGRA')
    assert fmt in (3,4)
    return Image.frombytes('RGB' if fmt==3 else 'RGBA',(w,h),data).convert('RGBA')
def pixels(image):return sha(image.tobytes())
def nz(mask):return sum(mask.histogram()[1:])
def rgbmax(a,b):
    r,g,bl=ImageChops.difference(a.convert('RGB'),b.convert('RGB')).split()
    return ImageChops.lighter(ImageChops.lighter(r,g),bl)
def mask_rgba(o,s,rd,img):
    w,h=round(s.m_Rect.width),round(s.m_Rect.height)
    assert (rd.settingsRaw >> 2)&15==0 and w*h>0
    x0,y0=w*s.m_Pivot.x,h*s.m_Pivot.y
    x,y=round(rd.uvTransform.y-x0),round(rd.uvTransform.w-y0)
    mesh=MeshHandler(s.m_RD,o.version);mesh.process()
    points=[(u*s.m_PixelsToUnits+x0,v*s.m_PixelsToUnits+y0) for u,v,_ in mesh.m_Vertices]
    mask=Image.new('L',(w,h));brush=ImageDraw.Draw(mask);triangles=0
    for tris in mesh.get_triangles():
        for t in tris:
            brush.polygon([points[j] for j in t],fill=255);triangles+=1
    shown=Image.composite(img.crop((x,y,x+w,y+h)),Image.new('RGBA',(w,h)),mask)
    return shown.transpose(Image.Transpose.FLIP_TOP_BOTTOM),mask,dict(x=x,y=y,vertices=len(points),triangles=triangles,maskBottomUp=pixels(mask))

class Package:
    def __init__(self,folder,files):
        self.folder=folder;self.obj={};self.atlases={};self.ext={};self.companion={}
        for n,short in aliases.items():
            data=safe(folder/n).read_bytes()
            assert sha(data)==files[n] and n+'.resS' in files
            f=UnityPy.load(data).file
            self.companion[short]=n+'.resS'
            self.ext[short]=[short]+[aliases.get(Path(z.path).name,Path(z.path).name) for z in f.externals]
            self.obj.update({f'{short}:{i}':o for i,o in f.objects.items()})
    def ref(self,k,p):return f"{self.ext[k.split(':')[0]][p.m_FileID]}:{p.m_PathID}" if p.m_PathID else None
    def ptr(self,k,offset):
        f,t=struct.unpack_from('<iq',self.obj[k].get_raw_data(),offset)
        return f"{self.ext[k.split(':')[0]][f]}:{t}"
    def tex(self,k):
        t=self.obj[k].read();st=t.m_StreamData
        if st.path:
            assert st.path==self.companion[k.split(':')[0]]
            data=segment(self.folder,st.path,st.offset,st.size)
        else:data=bytes(t.image_data)
        return data,decode(data,t.m_Width,t.m_Height,t.m_TextureFormat)
    def sprite(self,k):
        s=self.obj[k].read()
        atlas=self.ref(k,s.m_SpriteAtlas)
        if atlas:
            if atlas not in self.atlases:self.atlases[atlas]=dict(self.obj[atlas].read().m_RenderDataMap)
            rd=self.atlases[atlas][s.m_RenderDataKey]
        else:rd=s.m_RD
        return s,rd,self.ref(atlas or k,rd.texture)
    def verify_mapping(self):
        for k,off,want in [('S2:9040',260,'S2:10724'),('S2:8024',120,'S2:10724'),('S2:10724',88,'S2:1562'),
                           ('R:19888',272,'R:3124'),('S2:9040',604,'S2:7469'),('S2:9040',616,'S2:7484'),('S2:9040',1152,'S1:44428')]:
            assert self.ptr(k,off)==want
        s,rd,key=self.sprite('S2:1562')
        assert key=='S2:400' and s.m_Name=='AlissaPortrait' and not s.m_SpriteAtlas.m_PathID
        assert (s.m_Rect.width,s.m_Rect.height,s.m_Pivot.x,s.m_Pivot.y,s.m_PixelsToUnits)==(1024,1024,.5,.5,100)
        assert [getattr(rd.uvTransform,a) for a in 'xyzw']==[100,512,100,512] and rd.settingsRaw==64
        t=self.obj[key].read();st=t.m_StreamData
        assert (t.m_Width,t.m_Height,t.m_MipCount,t.m_TextureFormat,st.path,st.offset,st.size)==(1024,1024,11,12,stream,245274848,1398128)
        span=[];streamRefs=0;rawMatches=defaultdict(list)
        for k,o in self.obj.items():
            raw=o.get_raw_data();tag=k.split(':')[0]
            if stream.encode() in raw:
                assert o.type.name=='Texture2D' and self.companion[tag]==stream
                q=o.read().m_StreamData;streamRefs+=1
                assert q.path==stream and 0<=q.offset<q.offset+q.size<=(self.folder/stream).stat().st_size
                if q.offset<st.offset+st.size and q.offset+q.size>st.offset:span.append(k)
            if 'S2' not in self.ext[tag]:continue
            for pid in (400,1562,10724):
                marker=struct.pack('<iq',self.ext[tag].index('S2'),pid)
                off=raw.find(marker)
                while off>=0:
                    rawMatches[str(pid)].append([k,off]);off=raw.find(marker,off+1)
        # An aligned integer 400 in FranNormal01 is a vertex count, not a texture pointer.
        assert span==['S2:400'] and sorted(rawMatches['400'])==[['S2:1562',120],['S2:2288',164]]
        assert rawMatches['1562']==[['S2:10724',88]] and sorted(rawMatches['10724'])==[['S2:8024',120],['S2:9040',260]]
        fran=self.obj['S2:2288'].read_typetree()['m_RD']
        assert fran['m_SubMeshes'][0]['vertexCount']==400 and fran['texture']['m_PathID']==800 and not fran['alphaTexture']['m_PathID'] and not fran['secondaryTextures']
        return st,dict(overlappingOwners=span,streamRefs=streamRefs,rawMatches=rawMatches,
                       textureUsers=['S2:1562'],excluded='S2:2288 +164 为 firstVertex=0 与 vertexCount=400，纹理 S2:800。',objectCount=len(self.obj))
    def portrait(self):
        s,rd,k=self.sprite('S2:1562')
        data,img=self.tex(k)
        out,mask,mesh=mask_rgba(self.obj['S2:1562'],s,rd,img)
        assert mesh['vertices']==115 and mesh['triangles']==113 and mesh['x']==mesh['y']==0
        assert not ImageChops.subtract(img.getchannel('A'),mask).getbbox()
        assert out.getbbox()==(129,225,671,1024)
        return out,data,mesh
    def fingerprints(self,ids,hist):
        cache=defaultdict(list);out={}
        for k in sorted(ids):
            s,rd,key=self.sprite(k)
            if k in hist:assert (key,s.m_Name)==(hist[k]['texture'],hist[k]['name'])
            cache[key].append((k,s,rd))
        for key,rows in cache.items():
            _,img=self.tex(key)
            for k,s,rd in rows:
                tile,mask,info=mask_rgba(self.obj[k],s,rd,img)
                h=pixels(tile)
                if k in hist:assert h==hist[k]['CP'],k
                out[k]=[s.m_Name,key,h,sha(self.obj[k].get_raw_data())]
        return out

def initialize():
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip()==head
    e=read('reports/checkpoint018/evidence.json')['verified']
    hs=package(parent)
    assert hs==e['fullPackage'] and identity(hs)==e['identitySHA256']==cp and Path(e['package'])==parent
    inventory=read('reports/task078/inventory.json')
    assert inventory['characters']['S2:9040']['portrait']==[260,'S2:10724','S2:1562']
    assert inventory['npc']['R:19888']['standard']=='R:3124'
    cov=read('reports/task078/coverage.json')
    hist=cov['sprites'];pkg=Package(parent,hs)
    st,ownership=pkg.verify_mapping()
    source,raw,mesh=pkg.portrait()
    assert sha(raw)==cov['textures']['S2:400']['CP'][-1] and pixels(source)==hist['S2:1562']['CP']
    asm=read('reports/task078/assembly.json')['examples']['S2:9040']
    assert asm['sha256']==hashfile(asm['image'])
    protected={k for k,v in hist.items() if k!='S2:1562' and (v['name'].startswith('Alissa') or v['tags']==['portrait'] or
               any(t.startswith(('S2:9040/','S1:44022/','S1:44220/','S1:44224/','S1:44225/','S2:7526/')) for t in v['tags']))}
    protected.update(a[1] for a in asm['layers'])
    protected.update(e['coverage']['separateBald'])
    protected.update(['S2:1067','S2:1422','S2:1488','S2:1308','S2:1139','S2:2288','S2:1074','S2:2405'])
    assert {'S2:1173','R:3001','R:3124','S2:2405','S2:1074'}<=protected
    fp=pkg.fingerprints(protected,hist)
    print('Protected',len(fp),len(hist.keys()&protected),'mesh',mesh,flush=True)
    return hs,cov,pkg,st,ownership,source,raw,mesh,fp
if __name__=='__main__' and sys.argv[1:]==['--probe']:initialize()


def visible_difference(src,dst):
    # Delta under a common neutral background, with premultiplied coverage.
    assert pixels(src.getchannel('A'))==pixels(dst.getchannel('A'))
    delta=ImageChops.multiply(rgbmax(src,dst),src.getchannel('A'))
    hist=delta.histogram()
    count=sum(hist[1:])
    denom=max(1,nz(src.getchannel('A')))
    return dict(nonzero=count,above8=sum(hist[9:]),peak=delta.getextrema()[1],
                meanMaxChannel=round(sum(i*n for i,n in enumerate(hist))/denom,4))
def transition(im,small):
    # Compare the actual adjacent mip levels composited on dark/light backgrounds.
    errs=[]
    for shade in (22,225):
        views=[]
        for x in (im,small):
            bg=Image.new('RGB',x.size,(shade,)*3)
            bg.paste(x,mask=x.getchannel('A'));views.append(bg)
        v=rgbmax(views[0].resize(small.size,Image.Resampling.BOX),views[1])
        errs.append(round(sum(i*n for i,n in enumerate(v.histogram()))/(small.width*small.height),4))
    return errs
def edge_filter(im):
    # Four texel centres sampled half a texel off-grid. Compare ordinary RGBA sampling
    # with alpha-weighted colour interpolation, composited on the same neutral black.
    size=(im.width//2,im.height//2)
    rgb=im.convert('RGB').resize(size,Image.Resampling.BOX)
    a=im.getchannel('A').resize(size,Image.Resampling.BOX)
    straight=Image.new('RGB',size);straight.paste(rgb,mask=a)
    premul=Image.new('RGB',im.size);premul.paste(im,mask=im.getchannel('A'))
    edge=a.point(lambda v:255 if 0<v<255 else 0)
    diff=rgbmax(straight,premul.resize(size,Image.Resampling.BOX))
    hist=diff.histogram(mask=edge);count=sum(hist)
    return dict(samples=count,mean=round(sum(n*c for n,c in enumerate(hist))/max(1,count),4),
                peak=max((n for n,c in enumerate(hist) if c),default=0),above16=sum(hist[17:]))
def mips(before,after,original,goal,levels,baseOffset):
    # Compute the actual eligibility and error of each changed block, not the compressor's claims.
    tobottom=lambda im:im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    original,goal=tobottom(original),tobottom(goal)
    assert original.size==goal.size==(1024,1024) and original.mode==goal.mode=='RGBA'
    alpha=original.getchannel('A')
    assert pixels(alpha)==pixels(goal.getchannel('A'))
    changed=ImageChops.darker(rgbmax(original,goal),alpha).point(lambda x:255 if x else 0)
    assert changed.getbbox() and len(levels)==11
    active=changed;stats=[];touched={};off=0;prior=None
    contact=Image.new('RGB',(740,1020),(27,35,47))
    brush=ImageDraw.Draw(contact);font=ImageFont.load_default(size=16)
    brush.text((116,12),'CP018    /    dark + light',font=font);brush.text((450,12),'Task079    /    dark + light',font=font)
    for level,row in enumerate(levels):
        w=1024>>level
        size=max(4,w)**2
        assert (row['level'],row['width'],row['height'],row['offset'],row['size'])==(level,w,w,off+baseOffset,size)
        old,new=before[off:off+size],after[off:off+size]
        ims=[decode(data,w,w,12) for data in (old,new)]
        orig,trial=ims
        assert pixels(orig.getchannel('A'))==pixels(trial.getchannel('A'))
        permitted=row['blocks']
        assert permitted==sorted(set(permitted))
        if level<=6:
            if level:active=active.resize((w,w),Image.Resampling.BOX).point(lambda x:255 if x>0 else 0)
            combined=ImageChops.darker(active,orig.getchannel('A')).point(lambda x:255 if x else 0)
            assert pixels(combined)==row['maskSHA256']
            changed_pixels=combined.load()
            # Independently reconstruct the signed RGB shift from two downsampled logical frames.
            ss=original.resize((w,w),Image.Resampling.BOX).load()
            tt=goal.resize((w,w),Image.Resampling.BOX).load()
            src=orig.load();dst=trial.load()
            beforeSSE=afterSSE=0
        else:assert old==new and not permitted
        blocks=[];byteCount=0
        for n in range(0,size,16):
            if old[n:n+16]==new[n:n+16]:continue
            assert level<=6 and old[n:n+8]==new[n:n+8],(level,n)
            key=baseOffset+off+n
            blocks.append(key)
            ab=old[n+8:n+16];cd=new[n+8:n+16]
            touched[key]=(ab,cd)
            byteCount+=sum(a!=b for a,b in zip(ab,cd))
            yi,xi=divmod(n//16,w//4);aerr=berr=0;hit=False
            for y in range(4*yi,4*yi+4):
                for x in range(4*xi,4*xi+4):
                    r0=src[x,y];r1=dst[x,y];a=r0[3]
                    if not a:continue
                    hit|=bool(changed_pixels[x,y])
                    s0=ss[x,y];s1=tt[x,y]
                    for j in (0,1,2):
                        want=max(0,min(255,r0[j]+s1[j]-s0[j]))
                        aerr+=a*(want-r0[j])**2;berr+=a*(want-r1[j])**2
            assert hit and aerr>berr,(level,key,hit,aerr,berr)
            beforeSSE+=aerr;afterSSE+=berr
        assert blocks==permitted
        row0=dict(level=level,side=w,start=off+baseOffset,stop=off+baseOffset+size,changedBlocks=len(blocks),
                 changedBytes=byteCount,rgbaAlpha=pixels(orig.getchannel('A')),parent=sha(old),candidate=sha(new),
                 visibleDelta=visible_difference(orig,trial))
        if level<=6:
            assert (beforeSSE,afterSSE)==(row['priorWeightedSSE'],row['encodedWeightedSSE'])
            row0.update(weightedSSE=[beforeSSE,afterSSE],edgeFilter=[edge_filter(orig),edge_filter(trial)])
        if prior:row0.update(transitionParent=transition(prior[0],orig),transitionCandidate=transition(prior[1],trial))
        if level in (2,3,4,5):
            y=45+(level-2)*243
            brush.text((15,y+89),f'mip{level}',font=font);brush.text((15,y+115),f'{w}px',font=font)
            for j,im in enumerate(ims):
                tile=tobottom(im).crop(tuple(c>>level for c in (96,192,704,1024))).resize((152,208),Image.Resampling.BILINEAR)
                for back,col in enumerate(((45,55,69),(235,229,212))):
                    bg=Image.new('RGB',tile.size,col);bg.paste(tile,mask=tile.getchannel('A'))
                    contact.paste(bg,(77+j*333+back*157,y))
        stats.append(row0)
        off+=size;prior=ims
    assert off==len(before)==len(after) and touched
    return stats,touched,contact

def undo(st,old,cur,touched,hs,delta):
    # Do not mutate disk. Recover the recorded texture payload and hash its location in the file.
    z=zlib.decompressobj()
    plain=z.decompress(delta,20*len(touched)+1)
    assert z.eof and not z.unused_data and not z.unconsumed_tail and len(plain)==20*len(touched)
    redo=bytearray(cur)
    for rec,(offset,(a,b)) in zip(struct.iter_unpack('<I8s8s',plain),touched.items(),strict=True):
        assert rec==(offset,a,b)
        p=offset-st.offset+8
        assert redo[p:p+8]==b
        redo[p:p+8]=a
    assert redo==old
    recovery={}
    for n in names:
        h=hashlib.sha256();at=0
        with safe(candidate/n).open('rb') as cf,safe(parent/n).open('rb') as pf:
            while True:
                row=cf.read(4<<20);prior=pf.read(4<<20)
                if not row:
                    assert not prior
                    break
                assert len(row)==len(prior)
                # Replace only this chunk's intersection with S2:400, compare EVERYTHING else verbatim.
                if n==stream:
                    left=max(st.offset,at);right=min(st.offset+len(old),at+len(row))
                    if left<right:
                        assert row[left-at:right-at]==cur[left-st.offset:right-st.offset]
                        row=row[:left-at]+redo[left-st.offset:right-st.offset]+row[right-at:]
                assert row==prior,(n,at)
                h.update(row);at+=len(row)
        recovery[n]=h.hexdigest()
    assert recovery==hs and identity(recovery)==cp
    return dict(parentHashes=recovery,identity=cp,method='在内存中按逆记录回填 RGB 八字节，六件逐块与父包比对并重算各 SHA-256。磁盘未执行恢复。',bytes=len(delta),sha256=sha(delta))

def verify():
    hs,cov,pkg,st,ownership,source,raw,mesh,fp=initialize()
    pre,allow,build=[read(report/(n+'.json')) for n in ('preflight','allowlist','build')]
    assert build['parent']==allow['parent']==pre['parent']==cp and pre['files']==allow['files']==hs
    assert allow['stream']==stream and allow['targets']==['S2:9040','S2:10724','S2:1562','S2:400']
    assert allow['preflightSHA256']==hashfile(report/'preflight.json') and build['allowlistSHA256']==hashfile(report/'allowlist.json')
    assert allow['sourceSHA256']==pre['sourceSHA256']==hashfile(art/'source.png')
    assert allow['selectedSHA256']==build['selectedSHA256']==hashfile(art/'selected.png')
    assert allow['protectedObjects']==pre['protectedObjects'] and allow['chain']==pre['chain']
    assert pre['geometry']['maskSHA256']==mesh['maskBottomUp']
    for path,h in pre['inputs'].items():
        assert str(path).replace('\\','/').startswith('reports/') and hashfile(path)==h
    assert Path(build['candidate'])==candidate
    cs=package(candidate)
    assert build['files']==allow['expected']==cs and identity(cs)==build['identity']!=cp
    assert [k for k in names if cs[k]!=hs[k]]==[stream]
    assert all((candidate/n).stat().st_size==(parent/n).stat().st_size for n in names)
    assert len({(s.st_dev,s.st_ino) for folder in (parent,candidate) for n in names for s in [(folder/n).stat()]})==12
    current=Package(candidate,cs)
    st1,owner1=current.verify_mapping()
    assert owner1==ownership and st1.offset==st.offset and st1.size==st.size
    for k,h in allow['protectedObjects'].items():
        assert sha(current.obj[k].get_raw_data())==h==sha(pkg.obj[k].get_raw_data())
    after,new,mesh1=current.portrait()
    assert mesh==mesh1 and pixels(source)!=pixels(after) and after.size==source.size
    assert pixels(after.getchannel('A'))==pixels(source.getchannel('A'))
    assert pixels(source)==pixels(Image.open(safe(art/'source.png')))
    target=Image.open(safe(art/'selected.png'));target.load()
    levels,touched,contact=mips(raw,new,source,target,allow['levels'],st.offset)
    assert len(touched)==build['blocks']
    # A parent-level change in color outside a 4×4 approved block cannot survive this check.
    delta=safe(art/'undo.zlib').read_bytes()
    assert Path(build['delta'])==Path(allow['delta'])==art/'undo.zlib'
    assert sha(delta)==allow['deltaSHA256']==build['deltaSHA256'] and build['deltaBytes']==len(delta)
    recovery=undo(st,raw,new,touched,hs,delta)
    assert current.fingerprints(fp,cov['sprites'])==fp
    print('Scope, fingerprints, recovery passed',len(touched),flush=True)
    assert package(parent)==hs and package(candidate)==cs
    alpha=after.getchannel('A');lim=alpha.filter(ImageFilter.MinFilter(3))
    edge=ImageChops.subtract(alpha,lim).point(lambda n:255 if n else 0)
    edgeerr=ImageChops.multiply(rgbmax(target,after),alpha)
    hist=edgeerr.histogram(mask=edge)
    assert nz(edge)>0
    edgeSummary=dict(alphaSHA256=pixels(alpha),visible=nz(alpha),topDownBBox=after.getbbox(),
                     edgePixels=nz(edge),edgeErrorAbove16=sum(hist[17:]),edgeMeanMaxChannel=round(sum(i*n for i,n in enumerate(hist))/nz(edge),4))
    scales={}
    for side in (512,192,96,64,38):
        old,reloaded,goal=[im.resize((side,side),Image.Resampling.LANCZOS) for im in (source,after,target)]
        scales[side]=dict(visible=visible_difference(old,reloaded),compression=visible_difference(goal,reloaded))
    assert all(d['visible']['nonzero']>0 for d in scales.values())
    output=art/'review';safe(art,True)
    if not output.exists():output.mkdir()
    safe(output,True);safe(report,True)
    payloads={output/'reloaded.png':png(after),output/'mips.png':png(contact)}
    evidence=dict(status='OFFLINE_VERIFIED',human='HUMAN_ART_PENDING',runtime='RUNTIME_NOT_TESTED',head=head,parent=hs,parentIdentity=cp,
        files=cs,identity=identity(cs),changedFiles=[stream],independentRegularFiles=6,allSizesPreserved=True,bytesOutsideTarget='identical',
        sourceRechecked=True,inputs=inputs,selectedSHA256=build['selectedSHA256'],mesh=mesh,ownership=ownership,alpha=edgeSummary,scales=scales,
        changedBlocks=len(touched),changedBytes=sum(z['changedBytes'] for z in levels),levels=levels,
        ranges='allowlist.json levels[].blocks 的每一块均逐块核实，仅 [block+8,block+16) 可变。undo.zlib 含全部精确旧新值。所有变更均改善所选稿的投影加权误差，透明块和 BC3 alpha 保留。',
        meshParent=pixels(source),meshCandidate=pixels(after),compression=visible_difference(target,after),changedImage=visible_difference(source,after),
        protectedCount=len(fp),historicalMatches=len(fp.keys()&cov['sprites'].keys()),controls=fp,
        columns=['spriteName','texture','meshMip0RGBA','serializedSpriteSHA256'],recovery=recovery,
        limits=['P0/P1 按 CP018 整包字节保护与重点图回读，不重复全生产。','transition 为相邻 mip 实际图在深浅底上与 BOX 缩小参考的平均最大通道差。审图 mips.png 同一裁区放大，未模拟游戏实际选层和材质。','edgeFilter 按父包、候选顺序记录半像素 2×2 采样，在部分透明边上比较直通 RGB 与预乘插值在黑底的最大通道差，供查晕边。','网格遮罩按 Task078 计算。所有 mip alpha 字节、顶层透明边界、原有底部取景不变。画质和实际分支另行判断。'],
        outputs={str(k):sha(v) for k,v in payloads.items()})
    payloads[report/'verification.json']=json.dumps(evidence,indent=1,ensure_ascii=False,sort_keys=True).encode('utf8')
    for path,data in payloads.items():
        if path.exists():assert hashfile(path)==sha(data),path
    for path,data in payloads.items():emit(path,data)
    assert pixels(Image.open(output/'reloaded.png'))==pixels(after)
    print('OFFLINE_VERIFIED',identity(cs),evidence['changedBytes'],edgeSummary,scales[38])
if __name__=='__main__':
    assert sys.argv[1:] in ([],['--probe'])
    if not sys.argv[1:]:verify()

