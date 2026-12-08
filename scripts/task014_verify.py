"""Read-only independent BC3 decode and delivered-image checks."""
import hashlib,json
from pathlib import Path
from PIL import Image
import texture2ddecoder
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'reports/task014'; A=ROOT/'artifacts/task014'
out=P/'independent-validation.json'
assert not out.exists()
v=json.loads((P/'validation.json').read_text(encoding='utf-8'))
source=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\sharedassets2.assets.resS')
with source.open('rb') as f:
    f.seek(v['stream']['offset']);b=f.read(v['stream']['size'])
assert hashlib.sha256(b).hexdigest()==v['stream']['range_sha256']
# Independent installed decoder; main pipeline used Pillow's BCN codec via UnityPy.
atlas=Image.frombytes('RGBA',(512,1024),texture2ddecoder.decode_bc3(b,512,1024),'raw','BGRA')
results=[]
for rec in v['components']:
    name=rec['component'];original=Image.open(A/f'{name}_original.png').convert('RGBA')
    modified=Image.open(A/f'{name}_modified.png').convert('RGBA');mask=Image.open(A/f'{name}_mesh_mask.png')
    w,h=original.size;dx,dy=rec['atlas_translation_bottom_left']
    maximum=0;different=0;covered=0
    for y in range(h):
        for x in range(w):
            p=original.getpixel((x,y))
            if mask.getpixel((x,y)):
                q=atlas.getpixel((x+dx,h-1-y+dy));delta=max(abs(a-b) for a,b in zip(p,q));maximum=max(maximum,delta);different+=p!=q;covered+=1
            else:assert p==(0,0,0,0)
    assert maximum<=1,maximum
    assert original.size==modified.size
    assert original.getchannel('A').tobytes()==modified.getchannel('A').tobytes()
    changed=sum(p!=q for p,q in zip(original.get_flattened_data(),modified.get_flattened_data()))
    assert changed==rec['changed_pixels']
    for p,q in zip(original.get_flattened_data(),modified.get_flattened_data()):
        if p[3]<64:assert p==q
    for cname,color in v['colors']:
        for variant,base in [('original',original),('modified',modified)]:
            preview=Image.open(A/f'{name}_{cname.lower().replace(" ","_")}_{variant}.png').convert('RGBA')
            assert preview.getchannel('A').tobytes()==base.getchannel('A').tobytes()
            assert all(q==(*(round(p[i]*color[i]/255) for i in range(3)),p[3]) for p,q in zip(base.get_flattened_data(),preview.get_flattened_data()))
    results.append({'component':name,'covered_pixels':covered,'independent_decoder_differing_pixels':different,'maximum_rgba_delta':maximum,'changed_pixels':changed,'alpha_and_fringe_preserved':True,'both_tint_previews_verified':True})
assert all(hashlib.sha256((A/name).read_bytes()).hexdigest()==digest for name,digest in v['outputs'].items())
out.write_text(json.dumps({'checks':results,'output_hashes_match':True,'decoder':'texture2ddecoder.decode_bc3 vs Pillow BCN via UnityPy; <=1 rounding tolerance'},indent=2),encoding='utf-8')
print(json.dumps(results))
