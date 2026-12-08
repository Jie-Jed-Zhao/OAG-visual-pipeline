"""Offline Beard01 PoC. Existing UnityPy/Pillow only; never writes game files.
Run: .venv/Scripts/python.exe -I -B scripts/task014_beard_poc.py
Outputs refuse overwrite. No atlas writeback, game execution or network.
"""
import hashlib, json, math, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GAME=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
OUT=ROOT/'artifacts/task014'; REPORT=ROOT/'reports/task014'
assert not OUT.exists() and not REPORT.exists(), 'Refuse existing outputs'
opened=set()
def audit(event,args):
    if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(GAME.parent).lower()+os.sep):
            assert p.parent==GAME and p.name in ('sharedassets2.assets','sharedassets2.assets.resS')
            assert not args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC)
            opened.add(str(p))
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
from UnityPy.export.Texture2DConverter import get_image_from_texture2d
from PIL import Image, ImageDraw, ImageFont

def sha(b):return hashlib.sha256(b).hexdigest()
def protected():
    paths=[ROOT/'AGENTS.md']
    for base in ('reports','artifacts','scripts','docs'):
        paths.extend(p for p in (ROOT/base).rglob('*') if p.is_file() and 'task014' not in str(p.relative_to(ROOT)))
    return {str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths}
before=protected()
raw=(GAME/'sharedassets2.assets').read_bytes()
prior=json.loads((ROOT/'reports/task013/sample.json').read_text(encoding='utf-8'))
assert sha(raw)==prior['sha256']
a=UnityPy.load(raw).file
tex=a.objects[101].read();stream=tex.m_StreamData
assert stream.path=='sharedassets2.assets.resS'
with (GAME/stream.path).open('rb') as f:
    f.seek(stream.offset);payload=f.read(stream.size)
assert len(payload)==stream.size
tex.image_data=payload # In-memory only; bypass filesystem dereference. No save().
atlas_img=get_image_from_texture2d(tex,False).convert('RGBA')
OUT.mkdir(parents=True);REPORT.mkdir(parents=True)
records=[]; pairs=[]
for label,pid in [('portrait',1422),('battle',1067)]:
    o=a.objects[pid];s=o.read();mesh=MeshHandler(s.m_RD,o.version);mesh.process()
    atlas=s.m_SpriteAtlas.deref_parse_as_object()
    rd=next(v for k,v in atlas.m_RenderDataMap if k==s.m_RenderDataKey)
    assert rd.texture.m_FileID==0 and rd.texture.m_PathID==101 and not rd.alphaTexture
    assert (rd.settingsRaw>>2)&15==0 and rd.downscaleMultiplier==1
    assert not any(u or v for u,v in mesh.m_UV0)
    w,h=round(s.m_Rect.width),round(s.m_Rect.height);ppu=s.m_PixelsToUnits
    verts=[(x*ppu+s.m_Pivot.x*w,y*ppu+s.m_Pivot.y*h) for x,y,z in mesh.m_Vertices]
    tris=[t for group in mesh.get_triangles() for t in group]
    uv=rd.uvTransform
    assert uv.x==ppu and uv.z==ppu
    dx=uv.y-s.m_Pivot.x*w;dy=uv.w-s.m_Pivot.y*h
    assert abs(dx-round(dx))<1e-5 and abs(dy-round(dy))<1e-5
    dx,dy=round(dx),round(dy)
    # Independent metadata relationship: packed origin minus trimmed logical origin.
    assert abs(rd.textureRect.x-rd.textureRectOffset.x-dx)<1e-4
    assert abs(rd.textureRect.y-rd.textureRectOffset.y-dy)<1e-4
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
    baseline=Image.new('RGBA',(w,h));bp=baseline.load();tp=atlas_img.load()
    for y in range(h):
        for x in range(w):
            if mp[x,y]:
                assert 0<=x+dx<atlas_img.width and 0<=y+dy<atlas_img.height
                bp[x,y]=tp[x+dx,y+dy]
    # Unity bottom-left coordinates -> PNG top-left exactly once.
    baseline=baseline.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    mask=mask.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    bbox=baseline.getchannel('A').getbbox();assert bbox
    baseline.save(OUT/f'{label}_original.png');mask.save(OUT/f'{label}_mesh_mask.png')
    modified=baseline.copy();pixels=modified.load();src=baseline.load()
    changed=0;outside=0;maxdelta=0
    for y in range(h):
        for x in range(w):
            r,g,b,alpha=src[x,y]
            if alpha<64:continue # preserve the faint fringe as well as all alpha
            nx=(x-bbox[0])/max(1,bbox[2]-bbox[0]-1);ny=(y-bbox[1])/max(1,bbox[3]-bbox[1]-1)
            # Same mild strand/shading recipe in component-relative coordinates.
            factor=1.04+.13*math.cos((nx-.5)*math.pi)-.16*ny+.07*math.sin(nx*math.pi*18+ny*2)
            rgb=tuple(max(0,min(255,round(c*factor+54+30*math.cos((nx-.5)*math.pi)-28*ny+12*math.sin(nx*math.pi*18+ny*2)))) for c in (r,g,b))
            pixels[x,y]=(*rgb,alpha)
    assert baseline.getchannel('A').tobytes()==modified.getchannel('A').tobytes()
    for old,new in zip(baseline.get_flattened_data(),modified.get_flattened_data()):
        if old!=new:
            changed+=1;assert old[3]>=64
            maxdelta=max(maxdelta,max(abs(old[i]-new[i]) for i in range(3)))
        if old[3]==0:assert old==new
    assert changed>0
    modified.save(OUT/f'{label}_modified.png')
    # Reopen exports, ensuring invariants hold in delivered files, not only memory.
    reloaded=Image.open(OUT/f'{label}_modified.png').convert('RGBA')
    assert reloaded.tobytes()==modified.tobytes()
    records.append({'component':label,'sprite':pid,'logical_size':[w,h],'pivot':[s.m_Pivot.x,s.m_Pivot.y],
        'pixels_per_unit':ppu,'vertices':verts,'triangles':tris,'atlas_translation_bottom_left':[dx,dy],
        'bbox_png':bbox,'changed_pixels':changed,'max_rgb_delta':maxdelta,'alpha_identical':True,
        'transparent_rgb_identical':True,'fringe_alpha_below_64_unchanged':True,
        'alpha_sha256':sha(baseline.getchannel('A').tobytes()),'mesh_mask_sha256':sha(mask.tobytes())})
    pairs.append((label,baseline,modified,bbox))

font=ImageFont.load_default(size=18);small=ImageFont.load_default(size=14)
def checker(size):
    im=Image.new('RGBA',size,(218,221,224,255));d=ImageDraw.Draw(im)
    for y in range(0,size[1],16):
        for x in range(0,size[0],16):
            if (x//16+y//16)%2:d.rectangle((x,y,x+15,y+15),fill=(242,243,244,255))
    return im
colors=[('Warm brown',(156,106,65)),('Silver',(210,220,233))]
sheet=Image.new('RGB',(1280,650),(30,35,43));d=ImageDraw.Draw(sheet)
d.text((22,15),'Beard01 | offline RGB tint | original / modified | enlarged crops',font=font,fill='white')
for row,(name,color) in enumerate(colors):
    top=65+row*290;d.text((20,top),f'{name}  RGB {color}',font=font,fill='white')
    for ci,(label,original,modified,bbox) in enumerate(pairs):
        for vi,im in enumerate((original,modified)):
            col=ci*2+vi;x=20+col*315
            tint=im.copy();tint.putdata([(*(round(p[i]*color[i]/255) for i in range(3)),p[3]) for p in im.get_flattened_data()])
            tint.save(OUT/f'{label}_{name.lower().replace(" ","_")}_{"modified" if vi else "original"}.png')
            crop=tint.crop(bbox);scale=min(290/crop.width,190/crop.height)
            zoom=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
            panel=checker((295,200));panel.alpha_composite(zoom,((295-zoom.width)//2,(200-zoom.height)//2))
            sheet.paste(panel.convert('RGB'),(x,top+55))
            d.text((x,top+30),f'{label} | {"MODIFIED" if vi else "ORIGINAL"}',font=small,fill='white')
            d.text((x,top+260),f'crop {crop.width}x{crop.height}; zoom {scale:.2f}x',font=small,fill='white')
sheet.save(OUT/'comparison.png')
layout=Image.new('RGB',(1100,620),(30,35,43));ld=ImageDraw.Draw(layout)
ld.text((20,15),'Native logical canvases | neutral white tint | top-left PNG coordinates',font=font,fill='white')
for i,(label,orig,mod,bbox) in enumerate(pairs):
    panel=checker((512,512))
    if i==0:preview=orig.resize((512,512),Image.Resampling.NEAREST);pos=(0,0)
    else:preview=orig.resize((370,250),Image.Resampling.NEAREST);pos=(71,131)
    panel.alpha_composite(preview,pos);layout.paste(panel.convert('RGB'),(20+i*550,65))
    ld.text((20+i*550,585),f'{label}: {orig.width}x{orig.height}; display {"0.5x" if i==0 else "10x"}',font=small,fill='white')
layout.save(OUT/'logical_canvases.png')
assert protected()==before,'Historical evidence changed'
manifest={'source_assets_sha256':sha(raw),'matches_task013':True,'stream':{'path':stream.path,'offset':stream.offset,'size':stream.size,'range_sha256':sha(payload)},
    'components':records,'colors':colors,'opened_game_files':sorted(opened),'protected_files_count':len(before),'protected_files_unchanged':True,
    'script_sha256':sha(Path(__file__).read_bytes()),'outputs':{p.name:sha(p.read_bytes()) for p in OUT.glob('*.png')},
    'rendering':'base mip decoded BC3, pixel-center triangle coverage, uvTransform integer translation, no MSAA; RGB tint in encoded space; not Unity renderer'}
(REPORT/'validation.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps([{k:r[k] for k in ('component','logical_size','bbox_png','changed_pixels','max_rgb_delta')} for r in records]))
