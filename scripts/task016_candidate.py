"""Workspace-only diagnostic: retain Task015 mip0; add guarded mip1/2 markers.
No atlas repacking, alpha changes or install operations. Refuses existing outputs.
"""
import hashlib,json,math,os,shutil,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REP=ROOT/'reports/task016';OUT=ROOT/'artifacts/task016'
assert not OUT.exists()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(n,d):(REP/n).write_text(json.dumps(d,indent=2),encoding='utf-8')
import texture2ddecoder
from PIL import Image,ImageDraw,ImageFont
v=read(REP/'mip-analysis.json');eligible=read(REP/'eligible-texels.json');spec15=read(ROOT/'reports/task015/patch.json')
src=ROOT/'artifacts/task015/package/sharedassets2.assets.resS'
assert digest(src)==spec15['patched_sha256']
stream=read(ROOT/'reports/task014/validation.json')['stream'];base=stream['offset']
with src.open('rb') as f:f.seek(base);payload=f.read(stream['size'])
new=bytearray(payload);patches=list(spec15['patches']);checks=[];renders=[]
for level in (1,2):
    m=v['mips'][level];w,h=m['width'],m['height'];off=m['offset'];size=m['length'];raw=payload[off:off+size]
    assert hashlib.sha256(raw).hexdigest()==m['sha256']
    def decode(b):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(b,w,h),'raw','BGRA')
    before=decode(raw);targets={}
    for pid,color in [(1422,0xf81f),(1067,0x07ff)]:
        for xy in eligible[f'{level}:{pid}']:
            p=tuple(xy);assert p not in targets;targets[p]=color
            # Recheck sampling guards independently of the analysis output.
            for r in v['atlas_rects']:
                if r['sprite']==pid:continue
                x,y,rw,rh=r['rect'];factor=2**level
                assert not (math.floor(x/factor)-2<=p[0]<math.ceil((x+rw)/factor)+2 and math.floor(y/factor)-2<=p[1]<math.ceil((y+rh)/factor)+2)
    blocks={(x//4,y//4) for x,y in targets};buf=bytearray(raw)
    for bx,by in sorted(blocks):
        cells=[(bx*4+i%4,by*4+i//4) for i in range(16)]
        assert all(before.getpixel(p)[:3]==(0,0,0) for p in cells)
        colors={targets[p] for p in cells if p in targets};assert len(colors)==1
        bits=sum((0 if p in targets else 1)<<(2*i) for i,p in enumerate(cells))
        at=(by*((w+3)//4)+bx)*16+8;encoded=struct.pack('<HHI',colors.pop(),0,bits)
        buf[at:at+8]=encoded;patches.append({'offset':base+off+at,'old_hex':raw[at:at+8].hex(),'new_hex':encoded.hex(),'mip':level})
    after=decode(bytes(buf));assert after.getchannel('A').tobytes()==before.getchannel('A').tobytes()
    changed=set()
    for y in range(h):
        for x in range(w):
            if before.getpixel((x,y))!=after.getpixel((x,y)):
                assert (x,y) in targets;changed.add((x,y))
    assert changed==set(targets)
    assert all(buf[i:i+8]==raw[i:i+8] for i in range(0,len(raw),16))
    # Independent decoder checks every pixel in the modified mip.
    independent=Image.frombytes('RGBA',(w,h),bytes(buf),'bcn',3)
    assert independent.tobytes()==after.tobytes()
    new[off:off+size]=buf
    checks.append({'mip':level,'patched_blocks':len(blocks),'changed_pixels':len(changed),'alpha_bytes_and_pixels_equal':True,
                   'non_target_pixels_equal':True,'all_other_sprite_rectangles_plus_two_texel_guard':True,'independent_decoder_match':True})
    for pid in (1422,1067):
        r=next(r['rect'] for r in v['atlas_rects'] if r['sprite']==pid);f=2**level
        box=(math.floor(r[0]/f),math.floor(r[1]/f),math.ceil((r[0]+r[2])/f),math.ceil((r[1]+r[3])/f))
        renders.append((level,pid,before.crop(box).transpose(Image.Transpose.FLIP_TOP_BOTTOM),after.crop(box).transpose(Image.Transpose.FLIP_TOP_BOTTOM)))
OUT.mkdir(parents=True);package=OUT/'package';package.mkdir();dest=package/src.name
shutil.copyfile(src,dest)
shutil.copyfile(ROOT/'artifacts/task015/package/sharedassets2.assets',package/'sharedassets2.assets')
with dest.open('r+b') as f:
    for p in patches[len(spec15['patches']):]:f.seek(p['offset']);assert f.read(8).hex()==p['old_hex'];f.seek(p['offset']);f.write(bytes.fromhex(p['new_hex']))
candidate_hash=digest(dest)
# Full-file streamed rollback hash, simultaneously verifying differences vs Task015.
reverse=hashlib.sha256();pos=0;byte_changes=0
with dest.open('rb') as f,src.open('rb') as g:
    while True:
        b=f.read(1024*1024);old=g.read(1024*1024);assert len(b)==len(old)
        if not b:break
        restored=bytearray(b);expected=bytearray(old)
        for p in patches:
            at=p['offset']
            if pos<=at<pos+len(b):
                assert at+8<=pos+len(b)
                assert b[at-pos:at-pos+8].hex()==p['new_hex']
                restored[at-pos:at-pos+8]=bytes.fromhex(p['old_hex'])
                if p.get('mip') in (1,2):expected[at-pos:at-pos+8]=bytes.fromhex(p['new_hex'])
        assert b==expected;byte_changes+=sum(x!=y for x,y in zip(b,old)) if b!=old else 0
        reverse.update(restored);pos+=len(b)
assert reverse.hexdigest()==spec15['original_sha256']
assert digest(src)==spec15['patched_sha256']
import UnityPy
env=UnityPy.load(str(package/'sharedassets2.assets'));tex=env.file.objects[101].read();reloaded=tex.get_image_data()
assert reloaded==bytes(new)
for m in v['mips']:
    off=m['offset'];length=m['length']
    if m['level'] not in (1,2):assert reloaded[off:off+length]==payload[off:off+length]
spec={**spec15,'patched_sha256':candidate_hash,'patches':patches,'scope':'Task015 mip0 unchanged; Task016 guarded mip1 and mip2; mip3..10 original'}
save('patch.json',spec)
save('candidate-validation.json',{'per_mip':checks,'added_changed_bytes_vs_task015':byte_changes,'candidate_sha256':candidate_hash,
    'all_changes_confined_to_recorded_rgb_bytes':True,'reverse_full_file_sha256':reverse.hexdigest(),'source_task015_unchanged':True,
    'fresh_asset_stream_read_exact':True,'unmodified_mips_0_and_3_to_10_match_task015':True,'assets_sha256':digest(package/'sharedassets2.assets'),
    'serialized_sampling_assumptions':v['texture_settings'],'caveat':'No proof against unknown runtime shader UV/sampler overrides; alpha/geometry/metadata unchanged'})
sheet=Image.new('RGB',(1120,900),(28,33,40));d=ImageDraw.Draw(sheet);font=ImageFont.load_default(size=17)
d.text((18,12),'Task016 | mip1/2 decoded previews | neutral tint | native mip crops enlarged',font=font,fill='white')
for row,(level,pid,before,after) in enumerate(renders):
    for col,im in enumerate((before,after)):
        label='portrait' if pid==1422 else 'battle';x0=18+col*550;y0=50+row*210
        d.text((x0,y0),f'{label} mip{level} | {"original" if not col else "candidate"} | {im.width}x{im.height}',font=font,fill='white')
        panel=Image.new('RGBA',(530,170),(230,233,235,255));pd=ImageDraw.Draw(panel)
        for yy in range(0,170,12):
            for xx in range(0,530,12):
                if (xx//12+yy//12)%2:pd.rectangle((xx,yy,xx+11,yy+11),fill=(250,250,250,255))
        scale=min(510/im.width,150/im.height);im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.NEAREST)
        panel.alpha_composite(im,((530-im.width)//2,(170-im.height)//2));sheet.paste(panel.convert('RGB'),(x0,y0+25))
sheet.save(OUT/'mip-comparison.png')
print(json.dumps({'candidate_sha256':candidate_hash,'checks':checks,'extra_bytes':byte_changes}))
