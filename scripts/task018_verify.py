"""Independent output/codec/interface checks; existing project dependencies only."""
import argparse,hashlib,importlib.util,json,struct
from pathlib import Path
from PIL import Image
import texture2ddecoder,UnityPy
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'artifacts/task018';REP=ROOT/'reports/task018'
parser=argparse.ArgumentParser();parser.add_argument('--run-name');args=parser.parse_args()
if args.run_name:
    assert args.run_name.isascii() and all(c.isalnum() or c in '-_' for c in args.run_name)
    OUT=OUT/'runs'/args.run_name;REP=REP/'runs'/args.run_name
assert not (REP/'interface-validation.json').exists()
spec=importlib.util.spec_from_file_location('interface',ROOT/'scripts/task018_art_interface.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
tests=OUT/'interface-tests';tests.mkdir(exist_ok=True)
rejects=[]
for pid in (1308,1488,1098):
    base=OUT/f'{pid}_original.png';mask=OUT/f'{pid}_editable.png';art=OUT/f'{pid}_input.png'
    api.load_art(base,mask,art)
    im=Image.open(art);bad=im.copy();p=bad.getpixel((0,0));bad.putpixel((0,0),p[:3]+((p[3]+1)%256,));bad.save(tests/f'{pid}_bad_alpha.png')
    for name,b in [('alpha',bad),('size',im.crop((0,0,im.width-1,im.height)))]:
        path=tests/f'{pid}_bad_{name}.png';b.save(path)
        try:api.load_art(base,mask,path)
        except ValueError:rejects.append([pid,name])
        else:raise AssertionError(name)
    bad=im.copy();m=Image.open(mask)
    pt=next((x,y) for y in range(im.height) for x in range(im.width) if m.getpixel((x,y))==0)
    p=bad.getpixel(pt);bad.putpixel(pt,((p[0]+1)%256,)+p[1:]);path=tests/f'{pid}_bad_outside.png';bad.save(path)
    try:api.load_art(base,mask,path)
    except ValueError:rejects.append([pid,'outside'])
    else:raise AssertionError('outside')
# Real multi-channel codec test; grayscale alone cannot detect RGB/BGR swaps.
color=Image.new('RGBA',(4,4));palette=[(224,72,40),(48,168,208),(165,104,96),(107,136,152)]
color.putdata([palette[i%4]+(255,) for i in range(16)])
old=bytes([255,0])+bytes(6)+bytes(8)
raw_encoded=api.etcpak.compress_bc3(color.tobytes(),4,4)
raw_decoded=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(raw_encoded,4,4),'raw','BGRA')
stress_errors=[abs(p[i]-q[i]) for p,q in zip(color.get_flattened_data(),raw_decoded.get_flattened_data()) for i in range(3)]
fitted=api.encode_rgb_block(old,color)
fitted_image=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(fitted,4,4),'raw','BGRA')
fit_errors=[abs(p[i]-q[i]) for p,q in zip(color.get_flattened_data(),fitted_image.get_flattened_data()) for i in range(3)]
assert max(fit_errors)<=12
impossible=Image.new('RGBA',(4,4));impossible.putdata([[(255,0,0,255),(0,255,0,255),(0,0,255,255),(255,255,255,255)][i%4] for i in range(16)])
try:api.encode_rgb_block(old,impossible)
except ValueError:incompatible_rejected=True
else:raise AssertionError('Non-collinear block must fail quality gate')
color.resize((128,128),Image.Resampling.NEAREST).save(tests/'stress_input.png')
raw_decoded.resize((128,128),Image.Resampling.NEAREST).save(tests/'stress_decoded.png')
fitted_image.resize((128,128),Image.Resampling.NEAREST).save(tests/'stress_fitted.png')
color=Image.new('RGBA',(4,4));color.putdata([(220-i*4,140-i*3,65-i*2,255) for i in range(16)])
encoded=api.encode_rgb_block(old,color)
decoded=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(encoded,4,4),'raw','BGRA')
assert encoded[:8]==old[:8]
errors=[abs(p[i]-q[i]) for p,q in zip(color.get_flattened_data(),decoded.get_flattened_data()) for i in range(3)]
assert max(errors)<=32,(max(errors),list(decoded.get_flattened_data()))
color.resize((128,128),Image.Resampling.NEAREST).save(tests/'color_input.png')
decoded.resize((128,128),Image.Resampling.NEAREST).save(tests/'color_decoded.png')
assets=UnityPy.load(str(OUT/'package/sharedassets2.assets')).file
guards=json.loads((REP/'non-target-sprites.json').read_text('utf-8'))
checks=[]
for tid in (126,50):
    t=assets.objects[tid].read();st=t.m_StreamData
    with (OUT/'package'/st.path).open('rb') as f:f.seek(st.offset);candidate=f.read(st.size)
    with (OUT/'rollback'/st.path).open('rb') as f:f.seek(st.offset);original=f.read(st.size)
    off=0
    for mip in range(t.m_MipCount):
        w,h=max(1,t.m_Width>>mip),max(1,t.m_Height>>mip);n=((w+3)//4)*((h+3)//4)*16
        b=candidate[off:off+n];o=original[off:off+n]
        independent=Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(b,w,h),'raw','BGRA')
        pillow=Image.frombytes('RGBA',(w,h),b,'bcn',3)
        assert pillow.tobytes()==independent.tobytes()
        old=Image.frombytes('RGBA',(w,h),o,'bcn',3)
        assert old.getchannel('A').tobytes()==pillow.getchannel('A').tobytes()
        for i in range(0,n,16):assert o[i:i+8]==b[i:i+8]
        if mip>=3:assert b==o
        # Independently compare conservative non-target texture rectangles at each edited mip.
        import math
        for g in guards[str(tid)]:
            x,y,rw,rh=g['rect'];s=1<<mip
            box=(max(0,math.floor(x/s)-2),max(0,math.floor(y/s)-2),min(w,math.ceil((x+rw)/s)+2),min(h,math.ceil((y+rh)/s)+2))
            assert old.crop(box).tobytes()==pillow.crop(box).tobytes()
        checks.append(dict(texture=tid,mip=mip,decoders_match=True,alpha_bytes_identical=True,non_target_rectangles_identical=True))
        off+=n
    assert off==st.size
result=dict(status='PASS',accepted_inputs=3,rejected_invalid_inputs=rejects,non_gray_codec=dict(max_rgb_error=max(errors),mean_rgb_error=sum(errors)/len(errors),alpha_bytes_identical=True),saturated_stress=dict(etcpak_max_rgb_error=max(stress_errors),etcpak_mean_rgb_error=sum(stress_errors)/len(stress_errors),fallback_max_error=max(fit_errors),fallback_mean_error=sum(fit_errors)/len(fit_errors)),non_collinear_block_rejected=incompatible_rejected,all_mip_checks=checks)
(REP/'interface-validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(dict(status='PASS',rejected=len(rejects),color_max_error=max(errors),mips=len(checks))))
