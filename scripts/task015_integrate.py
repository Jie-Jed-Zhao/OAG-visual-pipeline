"""Beard01 RGB-only BC3 stream patch on workspace copies; no game writes.
Uses Task014 geometry/masks. Marker PoC, not a general image encoder.
"""
import hashlib,json,math,os,shutil,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GAME=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
OUT=ROOT/'artifacts/task015'; REP=ROOT/'reports/task015'
assert not OUT.exists() and not REP.exists(), 'Refuse existing output'
def audit(event,args):
    if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(GAME.parent).lower()+os.sep):
            if p.parent!=GAME or p.name not in ('sharedassets2.assets','sharedassets2.assets.resS','resources.assets'):raise PermissionError(str(p))
            if args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):raise PermissionError('Game write prohibited')
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy,texture2ddecoder
from PIL import Image,ImageDraw,ImageFont
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(name,value): (REP/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def protected():
    files=[ROOT/'AGENTS.md']
    for folder in ('reports','artifacts','scripts','docs'):
        files.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and 'task015' not in str(p.relative_to(ROOT)))
    return {str(p.relative_to(ROOT)):digest(p) for p in files}
history=protected()
v=json.loads((ROOT/'reports/task014/validation.json').read_text(encoding='utf-8'))
raw=(GAME/'sharedassets2.assets').read_bytes();assert sha(raw)==v['source_assets_sha256']
a=UnityPy.load(raw).file
t=a.objects[101].read();assert t.m_TextureFormat==12 and t.m_MipCount==11
stream=t.m_StreamData;assert (stream.offset,stream.size,stream.path)==(v['stream']['offset'],v['stream']['size'],v['stream']['path'])
source=GAME/stream.path;source_hash=digest(source)
with source.open('rb') as f:f.seek(stream.offset);original=f.read(stream.size)
assert sha(original)==v['stream']['range_sha256']
W,H=t.m_Width,t.m_Height
def decode(data):return Image.frombytes('RGBA',(W,H),texture2ddecoder.decode_bc3(data,W,H),'raw','BGRA')
atlas_before=decode(original);pix=atlas_before.load()
targets={};component_points={}
for rec in v['components']:
    label=rec['component'];mask=Image.open(ROOT/f'artifacts/task014/{label}_mesh_mask.png')
    base=Image.open(ROOT/f'artifacts/task014/{label}_original.png').convert('RGBA')
    assert sha(mask.tobytes())==rec['mesh_mask_sha256']
    assert digest(ROOT/f'artifacts/task014/{label}_original.png')==v['outputs'][f'{label}_original.png']
    dx,dy=rec['atlas_translation_bottom_left'];w,h=base.size
    marker=0xf81f if label=='portrait' else 0x07ff # exact RGB565 magenta/cyan
    points=set()
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x,y)) and base.getpixel((x,y))[3]>=64:
                p=(x+dx,h-1-y+dy);assert pix[p]==base.getpixel((x,y))
                assert p not in targets;targets[p]=marker;points.add(p)
    component_points[label]=points
blocks={}
for x,y in targets:blocks.setdefault((x//4,y//4),[]).append((x,y))
patched=bytearray(original);patches=[];skipped=[];marked=set()
for (bx,by),points in sorted(blocks.items()):
    # Preserve every other decoded RGB exactly. Restrict to uniformly black source blocks.
    cells=[(bx*4+i%4,by*4+i//4) for i in range(16)]
    if any(pix[p][:3]!=(0,0,0) for p in cells):
        skipped.append([bx,by]);continue
    colors={targets[p] for p in points};assert len(colors)==1
    color=colors.pop();bits=sum((0 if p in targets else 1)<<(2*i) for i,p in enumerate(cells))
    offset=((by*(W//4)+bx)*16)+8
    old=original[offset:offset+8];new=struct.pack('<HHI',color,0,bits)
    patched[offset:offset+8]=new
    patches.append({'offset':stream.offset+offset,'old_hex':old.hex(),'new_hex':new.hex(),'block_xy':[bx,by]})
    marked.update(points)
assert all(len(points & marked)>0 for points in component_points.values())
# All BC3 alpha endpoints/selectors, and mip 1..10, remain byte-for-byte unchanged.
base_bytes=((W+3)//4)*((H+3)//4)*16
assert patched[base_bytes:]==original[base_bytes:]
assert all(patched[i:i+8]==original[i:i+8] for i in range(0,base_bytes,16))
atlas_after=decode(bytes(patched));changes=set()
for y in range(H):
    for x in range(W):
        old=pix[x,y];new=atlas_after.getpixel((x,y));assert old[3]==new[3]
        if old!=new:
            assert (x,y) in marked
            expected=(255,0,255) if targets[x,y]==0xf81f else (0,255,255)
            assert new[:3]==expected;changes.add((x,y))
assert changes==marked
atlas=a.objects[7012].read();non_target=[]
for ptr in atlas.m_PackedSprites:
    assert ptr.m_FileID==0
    s=ptr.deref_parse_as_object();rd=next(val for key,val in atlas.m_RenderDataMap if key==s.m_RenderDataKey)
    if ptr.m_PathID in (1422,1067):continue
    r=rd.textureRect
    # Conservative 2-texel guard around every other sprite, including filtering border.
    touched=[p for p in changes if math.floor(r.x)-2<=p[0]<math.ceil(r.x+r.width)+2 and math.floor(r.y)-2<=p[1]<math.ceil(r.y+r.height)+2]
    assert not touched
    non_target.append({'sprite':ptr.m_PathID,'name':s.m_Name,'changed_pixels_in_rect_plus_2':0})
overlaps=[]
for o in a.objects.values():
    if o.type.name=='Texture2D':
        td=o.read();st=td.m_StreamData
        if st and st.path==stream.path and max(st.offset,stream.offset)<min(st.offset+st.size,stream.offset+stream.size):overlaps.append(o.path_id)
assert overlaps==[101]

OUT.mkdir(parents=True);REP.mkdir(parents=True);package=OUT/'package';package.mkdir()
(package/'sharedassets2.assets').write_bytes(raw)
shutil.copyfile(source,package/stream.path)
with (package/stream.path).open('r+b') as f:
    for patch in patches:
        f.seek(patch['offset']);assert f.read(8).hex()==patch['old_hex']
        f.seek(patch['offset']);f.write(bytes.fromhex(patch['new_hex']))
patched_hash=digest(package/stream.path)
# Validate the entire stream, not only the texture range; no unnoticed changes elsewhere.
allowed={p['offset']+i for p in patches for i in range(8)};byte_changes=0
with source.open('rb') as f,(package/stream.path).open('rb') as g:
    pos=0
    while True:
        b=f.read(1024*1024);c=g.read(1024*1024);assert len(b)==len(c)
        if not b:break
        if b!=c:
            for i,(x,y) in enumerate(zip(b,c)):
                if x!=y:assert pos+i in allowed;byte_changes+=1
        pos+=len(b)
assert digest(package/'sharedassets2.assets')==sha(raw)
# Fresh on-disk parse, normal UnityPy external-stream resolution and Pillow BCN decoding.
fresh=UnityPy.load(str(package/'sharedassets2.assets'));fa=fresh.file
image=fa.objects[101].read().image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
assert image.tobytes()==atlas_after.tobytes()
assert len(fa.objects)==len(a.objects)
assert all(a.objects[pid].get_raw_data()==fa.objects[pid].get_raw_data() for pid in a.objects)

# Materials: preserve direct evidence, do not infer the custom shader's pixel formula.
rraw=(GAME/'resources.assets').read_bytes();r=UnityPy.load(rraw).file
mat=r.objects[134].parse_as_dict();shader=r.objects[1185].parse_as_dict()
types=json.loads((ROOT/'reports/task013/metadata-expanded/types.json').read_text(encoding='utf-8-sig'))
il=[{'type':t['name'],**m} for t in types for m in t['methods'] if (t['name']=='BeardMonoB' and m['name']=='ChangeHairColor') or (t['name']=='PortraitUI' and m['name'] in ('setCharacter','changeHair'))]
save('material-evidence.json',{'resources_sha256':sha(rraw),'renderer':a.objects[5851].parse_as_dict(),'material_R134':mat,
    'shader_R1185':{'name':shader['m_ParsedForm'].get('m_Name'),'properties':shader['m_ParsedForm']['m_PropInfo'],
    'platforms':shader['platforms'],'subshader_count':len(shader['m_ParsedForm']['m_SubShaders'])},
    'retained_task013_IL':il,'scope':'Serialized material and relevant existing IL only. No claim of shader formula equivalence or runtime material instance.'})

font=ImageFont.load_default(size=18);small=ImageFont.load_default(size=14)
sheet=Image.new('RGB',(1120,620),(27,32,40));d=ImageDraw.Draw(sheet)
d.text((18,15),'Beard01 | reloaded workspace copy | mip 0 | neutral white tint',font=font,fill='white')
counts={}
for row,rec in enumerate(v['components']):
    name=rec['component'];original_im=Image.open(ROOT/f'artifacts/task014/{name}_original.png').convert('RGBA')
    result=original_im.copy();rp=result.load();dx,dy=rec['atlas_translation_bottom_left'];w,h=result.size
    mask=Image.open(ROOT/f'artifacts/task014/{name}_mesh_mask.png')
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x,y)):rp[x,y]=image.getpixel((x+dx,h-1-y+dy))
    assert result.getchannel('A').tobytes()==original_im.getchannel('A').tobytes()
    result.save(OUT/f'{name}_marker_reloaded.png')
    bbox=original_im.getbbox();counts[name]=len(component_points[name] & marked)
    for col,im in enumerate((original_im,result)):
        x0=18+col*550;y0=60+row*275
        d.text((x0,y0),f'{name} | {"original" if col==0 else "reloaded RGB marker"}',font=font,fill='white')
        panel=Image.new('RGBA',(530,215),(225,228,231,255));pd=ImageDraw.Draw(panel)
        for yy in range(0,215,16):
            for xx in range(0,530,16):
                if (xx//16+yy//16)%2:pd.rectangle((xx,yy,xx+15,yy+15),fill=(247,248,249,255))
        crop=im.crop(bbox);scale=min(510/crop.width,195/crop.height);crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
        panel.alpha_composite(crop,((530-crop.width)//2,(215-crop.height)//2));sheet.paste(panel.convert('RGB'),(x0,y0+30))
sheet.save(OUT/'reloaded-comparison.png')
assert digest(source)==source_hash and sha((GAME/'sharedassets2.assets').read_bytes())==sha(raw)
assert protected()==history
save('patch.json',{'file':stream.path,'original_sha256':source_hash,'patched_sha256':patched_hash,'file_size':source.stat().st_size,
    'assets_sha256':sha(raw),'patches':patches,'scope':'mip0 BC3 RGB only; mip1..10 unchanged'})
save('validation.json',{'assets_sha256':sha(raw),'source_stream_sha256':source_hash,'patched_stream_sha256':patched_hash,
    'stream_offset':stream.offset,'stream_size':stream.size,'stream_size_unchanged':True,'mip_count':t.m_MipCount,
    'patched_blocks':len(patches),'actual_changed_bytes':byte_changes,'skipped_nonblack_blocks':skipped,'component_changed_pixels':counts,
    'all_atlas_alpha_identical':True,'non_target_atlas_pixels_identical':True,'non_target_sprites_checked':non_target,
    'mip1_to_10_identical':True,'all_bc3_alpha_bytes_identical':True,'overlapping_Texture2D_objects':overlaps,
    'fresh_file_parse_objects':len(fa.objects),'all_serialized_object_bytes_identical':True,
    'fresh_stream_resolution_and_independent_decoder_match':True,'full_stream_diff_confined_to_recorded_rgb_bytes':True,
    'source_files_unchanged':True,'historical_files_unchanged':len(history),'script_sha256':digest(Path(__file__)),
    'limitations':['mip0 marker only; minified views may show original color','custom shader and actual runtime material not emulated','no game launch or installation file write']})
print(json.dumps({'patched_blocks':len(patches),'changed_bytes':byte_changes,'marked_pixels':counts,'non_targets':len(non_target),'objects':len(fa.objects)}))
