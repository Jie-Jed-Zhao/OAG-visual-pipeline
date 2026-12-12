"""Hair_01 bounded offline extraction and BC3 RGB replacement. No game writes.
Run with project Python -I -B. Existing outputs are never overwritten.
"""
import argparse, hashlib, importlib.util, json, math, os, shutil, struct, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GAME=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
OUT=ROOT/'artifacts/task018'; REP=ROOT/'reports/task018'
parser=argparse.ArgumentParser()
parser.add_argument('--art-dir',type=Path,help='Workspace directory containing 1308_input.png, 1488_input.png, 1098_input.png')
parser.add_argument('--run-name',help='New subdirectory under task018/runs; required with art-dir')
args=parser.parse_args()
if args.art_dir:
    args.art_dir=args.art_dir.resolve();assert args.art_dir.is_relative_to(ROOT.resolve())
    assert args.run_name and args.run_name.isascii() and all(c.isalnum() or c in '-_' for c in args.run_name)
    OUT=OUT/'runs'/args.run_name;REP=REP/'runs'/args.run_name
else:assert not args.run_name
spec=importlib.util.spec_from_file_location('art_interface',ROOT/'scripts/task018_art_interface.py')
art_api=importlib.util.module_from_spec(spec);spec.loader.exec_module(art_api)
def audit(event,args):
    if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(GAME.parent).lower()+os.sep):
            if p.parent!=GAME or p.name not in ('sharedassets2.assets','sharedassets2.assets.resS'):raise PermissionError(str(p))
            if args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):raise PermissionError('Game write')
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy, texture2ddecoder, etcpak
from UnityPy.helpers.MeshHelper import MeshHandler
from PIL import Image, ImageDraw, ImageFont, ImageChops
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def decode(b,w,h):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(bytes(b),w,h),'raw','BGRA')
def history():
    return {str(p.relative_to(ROOT)):digest(p) for folder in ('scripts','reports','docs') for p in (ROOT/folder).rglob('*') if p.is_file() and 'task018' not in str(p.relative_to(ROOT))}
assert not OUT.exists() and not REP.exists(),'Refuse output overwrite'
prior=history(); governance=digest(ROOT/'AGENTS.md')
raw=(GAME/'sharedassets2.assets').read_bytes()
assert sha(raw)=='9e41da63b17a6536a1e7f8e1c3a74fff37efd0bd6554aae586fde7604405a285'
source=GAME/'sharedassets2.assets.resS'; original_hash=digest(source)
assert original_hash=='a8ea7ec8feb9f6817ee977d7208079ed2e48a72795d901054a0753b9b4edc862'
assert shutil.disk_usage(ROOT).free > 2*source.stat().st_size+200_000_000
a=UnityPy.load(raw).file
OUT.mkdir(parents=True); REP.mkdir(parents=True)
instances=json.loads((ROOT/'reports/task013/containers/instances.json').read_text('utf-8'))
hair=next(v for v in instances if v['file']=='sharedassets2.assets' and v['path_id']==7487)
assert hair['fields']['HairPrefab']=={'file_id':0,'path_id':3559}
hierarchy=[]; renderers=[]; monos=[]
def visit(pid):
    o=a.objects[pid]
    if o.type.name=='MonoBehaviour':
        monos.append(pid); return
    d=o.parse_as_dict();hierarchy.append(dict(path_id=pid,type=o.type.name,data=d))
    if o.type.name=='GameObject':
        for c in d['m_Component']:visit(c['component']['m_PathID'])
    if o.type.name=='Transform':
        for c in d['m_Children']:visit(a.objects[c['m_PathID']].read().m_GameObject.m_PathID)
    if o.type.name=='SpriteRenderer':renderers.append(dict(path_id=pid,**d))
visit(3559)
assert monos==[11185]
# Known HairMonoB schema from retained Task013 fields; consume the entire payload.
mb=a.objects[11185].get_raw_data(); pos=32
n=struct.unpack_from('<i',mb,pos)[0];pos+=4
color_renderers=[]
for i in range(n):
    fid,pid=struct.unpack_from('<iq',mb,pos);pos+=12;assert fid==0;color_renderers.append(pid)
skin=[]
for i in range(2):
    fid,pid=struct.unpack_from('<iq',mb,pos);pos+=12;assert fid==0;skin.append(pid)
assert pos==len(mb)
mapping=dict(hair=hair,prefab=hierarchy,HairMonoB=dict(path_id=11185,hair_color_renderers=color_renderers,skin_shade=skin[0],skin_base=skin[1],consumed_bytes=pos))
save(REP/'assembly.json',mapping)
portrait_ids=[2052,1308,1342,1322,1488,1989]
ids=portrait_ids+[r['m_Sprite']['m_PathID'] for r in renderers]
assert len(set(ids))==len(ids)
textures={};components={}
def rd_for(s):
    return next(v for k,v in s.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap if k==s.m_RenderDataKey) if s.m_SpriteAtlas else s.m_RD
def texture(tid):
    if tid not in textures:
        t=a.objects[tid].read();st=t.m_StreamData
        assert t.m_TextureFormat==12 and st.path==source.name
        with source.open('rb') as f:f.seek(st.offset);data=f.read(st.size)
        assert len(data)==st.size
        im=decode(data,t.m_Width,t.m_Height)
        textures[tid]=dict(obj=t,data=data,original=im,desired=im.copy(),mask=Image.new('L',im.size),owners={})
    return textures[tid]
for pid in ids:
    o=a.objects[pid];s=o.read();rd=rd_for(s)
    assert rd.texture.m_FileID==0 and not rd.alphaTexture
    tid=rd.texture.m_PathID;tx=texture(tid)
    mesh=MeshHandler(s.m_RD,o.version);mesh.process()
    w,h=round(s.m_Rect.width),round(s.m_Rect.height);ppu=s.m_PixelsToUnits
    verts=[(x*ppu+s.m_Pivot.x*w,y*ppu+s.m_Pivot.y*h) for x,y,z in mesh.m_Vertices]
    tris=[t for group in mesh.get_triangles() for t in group]
    assert (rd.settingsRaw>>2)&15==0 and rd.uvTransform.x==ppu and rd.uvTransform.z==ppu
    dx=rd.uvTransform.y-s.m_Pivot.x*w;dy=rd.uvTransform.w-s.m_Pivot.y*h
    assert abs(dx-round(dx))<1e-4 and abs(dy-round(dy))<1e-4
    dx,dy=round(dx),round(dy)
    assert abs(rd.textureRect.x-rd.textureRectOffset.x-dx)<1e-3
    assert abs(rd.textureRect.y-rd.textureRectOffset.y-dy)<1e-3
    mask=Image.new('L',(w,h));mp=mask.load()
    for ia,ib,ic in tris:
        A,B,C=[verts[i] for i in (ia,ib,ic)]
        den=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(den)<1e-10:continue
        for y in range(max(0,math.floor(min(A[1],B[1],C[1]))),min(h,math.ceil(max(A[1],B[1],C[1])))):
            for x in range(max(0,math.floor(min(A[0],B[0],C[0]))),min(w,math.ceil(max(A[0],B[0],C[0])))):
                px,py=x+.5,y+.5
                u=((B[1]-C[1])*(px-C[0])+(C[0]-B[0])*(py-C[1]))/den
                v=((C[1]-A[1])*(px-C[0])+(A[0]-C[0])*(py-C[1]))/den
                if min(u,v,1-u-v)>=-1e-7:mp[x,y]=255
    im=Image.new('RGBA',(w,h))
    for y in range(h):
        for x in range(w):
            if mp[x,y]: im.putpixel((x,y),tx['original'].getpixel((x+dx,y+dy)))
    im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM); mask=mask.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im.save(OUT/f'{pid}_original.png'); mask.save(OUT/f'{pid}_mesh.png')
    components[pid]=dict(pid=pid,name=s.m_Name,texture=tid,logical_size=[w,h],pivot=[s.m_Pivot.x,s.m_Pivot.y],ppu=ppu,translation=[dx,dy],vertices=verts,triangles=tris,image=im,mask=mask)
# Only recolorable base layers. Shadow, glow and fixed-detail layers are non-targets.
battle_target=[r['m_Sprite']['m_PathID'] for r in renderers if r['path_id'] in color_renderers]
targets=[1308,1488]+battle_target
assert battle_target==[1098],battle_target
# Resolve every Sprite in this assets file, including unpacked battle sprites.
guards={tid:[] for tid in textures}
for o in a.objects.values():
    if o.type.name!='Sprite':continue
    s=o.read();rd=rd_for(s)
    if rd.texture.m_FileID==0 and rd.texture.m_PathID in textures and o.path_id not in targets:
        r=rd.textureRect;guards[rd.texture.m_PathID].append(dict(pid=o.path_id,name=s.m_Name,rect=[r.x,r.y,r.width,r.height]))
for pid in targets:
    c=components[pid];im=c['image'];w,h=im.size;dx,dy=c['translation'];tx=textures[c['texture']]
    bbox=im.getbbox();points=set()
    for y in range(h):
        for x in range(w):
            rgba=im.getpixel((x,y))
            if rgba[3]<128 or not c['mask'].getpixel((x,y)):continue
            ax,ay=x+dx,h-1-y+dy
            if any(math.floor(g['rect'][0])-2<=ax<math.ceil(g['rect'][0]+g['rect'][2])+2 and math.floor(g['rect'][1])-2<=ay<math.ceil(g['rect'][1]+g['rect'][3])+2 for g in guards[c['texture']]):continue
            points.add((ax,ay))
    # Editable PNG interface is deliberately restricted to complete interior BC3 blocks.
    blocks={(x//4,y//4) for x,y in points};safe=set()
    for bx,by in blocks:
        cells={(bx*4+i%4,by*4+i//4) for i in range(16)}
        if cells<=points:safe.update(cells)
    editable=Image.new('L',im.size);modified=im.copy()
    for ax,ay in safe:
        x,y=ax-dx,h-1-(ay-dy);old=im.getpixel((x,y))
        nx=(x-bbox[0])/max(1,bbox[2]-bbox[0]);ny=(y-bbox[1])/max(1,bbox[3]-bbox[1])
        # Modest neutral strand shading: retains native hair tint compatibility.
        factor=.78+.14*math.cos((nx-.5)*math.pi)+.06*math.sin(nx*36+ny*5)
        new=tuple(max(0,min(255,round(v*factor))) for v in old[:3])+old[3:]
        modified.putpixel((x,y),new);editable.putpixel((x,y),255)
        tx['desired'].putpixel((ax,ay),new);tx['mask'].putpixel((ax,ay),255)
        assert (ax,ay) not in tx['owners'];tx['owners'][ax,ay]=pid
    assert safe
    editable.save(OUT/f'{pid}_editable.png');modified.save(OUT/f'{pid}_input.png')
    # Reopen the supplied-art interface and fail closed on alpha or outside-mask edits.
    if args.art_dir:
        loaded=art_api.load_art(OUT/f'{pid}_original.png',OUT/f'{pid}_editable.png',args.art_dir/f'{pid}_input.png')
        loaded.save(OUT/f'{pid}_input.png')
    else:loaded=art_api.load_art(OUT/f'{pid}_original.png',OUT/f'{pid}_editable.png',OUT/f'{pid}_input.png')
    assert loaded.size==im.size and loaded.getchannel('A').tobytes()==im.getchannel('A').tobytes()
    assert all(p==q or m for p,q,m in zip(im.get_flattened_data(),loaded.get_flattened_data(),editable.get_flattened_data()))
    for ax,ay in safe:tx['desired'].putpixel((ax,ay),loaded.getpixel((ax-dx,h-1-(ay-dy))))
    c['input']=loaded;c['editable']=editable;c['editable_pixels']=len(safe)
save(REP/'components.json',[{k:v for k,v in c.items() if k not in ('image','mask','input','editable')} for c in components.values()])
save(REP/'non-target-sprites.json',guards)
patches=[];metrics=[]
for tid,tx in textures.items():
    t=tx['obj'];data=tx['data'];patched=bytearray(data);W,H=tx['original'].size;offset=0
    for mip in range(t.m_MipCount):
        w,h=max(1,W>>mip),max(1,H>>mip);size=((w+3)//4)*((h+3)//4)*16
        if mip>2:offset+=size;continue
        base=decode(data[offset:offset+size],w,h);desired=base.copy();scale=1<<mip
        before_small=tx['original'].resize((w,h),Image.Resampling.BOX)
        after_small=tx['desired'].resize((w,h),Image.Resampling.BOX)
        allowed=set();blocks=[]
        for by in range(h//4):
            for bx in range(w//4):
                cells=[(bx*4+i%4,by*4+i//4) for i in range(16)]
                owners={tx['owners'].get((x*scale+xx,y*scale+yy)) for x,y in cells for yy in range(scale) for xx in range(scale)}
                if None in owners or len(owners)!=1:continue
                # Per-mip guard includes two texels at the actual sampled level.
                if any(not (bx*4+4<=math.floor(g['rect'][0]/scale)-2 or bx*4>=math.ceil((g['rect'][0]+g['rect'][2])/scale)+2 or by*4+4<=math.floor(g['rect'][1]/scale)-2 or by*4>=math.ceil((g['rect'][1]+g['rect'][3])/scale)+2) for g in guards[tid]):continue
                tile=Image.new('RGBA',(4,4))
                for i,p in enumerate(cells):
                    old=base.getpixel(p);bs=before_small.getpixel(p);ds=after_small.getpixel(p)
                    rgb=tuple(max(0,min(255,old[j]+ds[j]-bs[j])) for j in range(3))
                    desired.putpixel(p,rgb+old[3:]);tile.putpixel((i%4,i//4),rgb+old[3:])
                off=offset+(by*((w+3)//4)+bx)*16+8
                enc=art_api.encode_rgb_block(data[off-8:off+8],tile);assert len(enc)==16
                old=data[off:off+8];new=enc[8:]
                if old!=new:
                    patched[off:off+8]=new
                    patches.append(dict(texture=tid,mip=mip,offset=t.m_StreamData.offset+off,old_hex=old.hex(),new_hex=new.hex()))
                blocks.append((bx,by));allowed.update(cells)
        result=decode(patched[offset:offset+size],w,h)
        assert result.getchannel('A').tobytes()==base.getchannel('A').tobytes()
        changed=0;errors=[];nonblack=0
        for y in range(h):
            for x in range(w):
                p=(x,y);old=base.getpixel(p);new=result.getpixel(p)
                if old!=new:assert p in allowed;changed+=1;nonblack+=old[:3]!=(0,0,0)
                if p in allowed:errors.extend(abs(new[j]-desired.getpixel(p)[j]) for j in range(3))
        assert blocks and changed and nonblack
        assert sum(errors)/len(errors)<=8,'Aggregate RGB mean error exceeds 8 per texture/mip'
        metrics.append(dict(texture=tid,mip=mip,encoded_blocks=len(blocks),changed_pixels=changed,nonblack_source_changed_pixels=nonblack,mean_absolute_rgb_error=sum(errors)/len(errors),max_rgb_error=max(errors),alpha_identical=True,outside_allowed_blocks_identical=True,non_target_guard_texels=2))
        if mip==0:tx['reloaded']=result
        for i in range(0,size,16):assert patched[offset+i:offset+i+8]==data[offset+i:offset+i+8]
        offset+=size
    assert offset==len(data)
    tail=sum(((max(1,W>>m)+3)//4)*((max(1,H>>m)+3)//4)*16 for m in range(3))
    assert patched[tail:]==data[tail:];tx['patched']=bytes(patched)
    # Stream aliases: prove no second Texture2D overlaps the edited payload.
    aliases=[]
    for o in a.objects.values():
        if o.type.name=='Texture2D':
            st=o.read().m_StreamData
            if st and st.path==source.name and max(st.offset,t.m_StreamData.offset)<min(st.offset+st.size,t.m_StreamData.offset+t.m_StreamData.size):aliases.append(o.path_id)
    assert aliases==[tid]
package=OUT/'package';package.mkdir();(package/'sharedassets2.assets').write_bytes(raw)
shutil.copyfile(source,package/source.name)
with (package/source.name).open('r+b') as f:
    for p in patches:
        f.seek(p['offset']);assert f.read(8).hex()==p['old_hex'];f.seek(p['offset']);f.write(bytes.fromhex(p['new_hex']))
candidate_hash=digest(package/source.name)
allowed_bytes={p['offset']+i for p in patches for i in range(8)};byte_changes=0
with source.open('rb') as f,(package/source.name).open('rb') as g:
    position=0
    while True:
        b=f.read(1024*1024);c=g.read(1024*1024);assert len(b)==len(c)
        if not b:break
        if b!=c:
            for i,(u,v) in enumerate(zip(b,c)):
                if u!=v:assert position+i in allowed_bytes;byte_changes+=1
        position+=len(b)
fresh=UnityPy.load(str(package/'sharedassets2.assets')).file
assert set(a.objects)==set(fresh.objects)
assert all(a.objects[p].get_raw_data()==fresh.objects[p].get_raw_data() for p in a.objects)
for tid,tx in textures.items():
    reloaded=fresh.objects[tid].read().image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    assert reloaded.tobytes()==tx['reloaded'].tobytes()
for pid,c in components.items():
    im=c['image'].copy();dx,dy=c['translation'];w,h=im.size
    for y in range(h):
        for x in range(w):
            if c['mask'].getpixel((x,y)):im.putpixel((x,y),textures[c['texture']]['reloaded'].getpixel((x+dx,h-1-y+dy)))
    assert im.getchannel('A').tobytes()==c['image'].getchannel('A').tobytes()
    if pid not in targets:assert im.tobytes()==c['image'].tobytes()
    c['result']=im;im.save(OUT/f'{pid}_reloaded.png')
# Verified rollback on a second workspace copy, retaining candidate for review.
rollback=OUT/'rollback';rollback.mkdir();shutil.copyfile(package/source.name,rollback/source.name)
with (rollback/source.name).open('r+b') as f:
    for p in reversed(patches):
        f.seek(p['offset']);assert f.read(8).hex()==p['new_hex'];f.seek(p['offset']);f.write(bytes.fromhex(p['old_hex']))
assert digest(rollback/source.name)==original_hash
assert digest(source)==original_hash and digest(GAME/'sharedassets2.assets')==sha(raw)
assert history()==prior and digest(ROOT/'AGENTS.md')==governance
save(REP/'patch.json',dict(original_sha256=original_hash,candidate_sha256=candidate_hash,file=source.name,patches=patches))
save(REP/'validation.json',dict(status='PASS - offline only',source_assets_sha256=sha(raw),source_stream_sha256=original_hash,candidate_stream_sha256=candidate_hash,targets=targets,metrics=metrics,changed_bytes=byte_changes,patch_count=len(patches),all_objects_identical=len(a.objects),all_alpha_bytes_identical=True,mip3_and_smaller_identical=True,non_target_sprites_checked=sum(map(len,guards.values())),full_stream_diff_confined=True,independent_decoder_matches=True,rollback_full_hash_matches=True,source_files_unchanged=True,history_files_unchanged=len(prior),encoder='existing etcpak '+etcpak.__version__,script_sha256=digest(Path(__file__))))
print(json.dumps(dict(targets=targets,metrics=metrics,changed_bytes=byte_changes,rollback=True)))
