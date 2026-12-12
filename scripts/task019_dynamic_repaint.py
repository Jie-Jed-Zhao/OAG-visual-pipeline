"""Adapt the single authorized second dynamic generation; no API or writeback."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'artifacts/task018';TASK=ROOT/'artifacts/task019';OUT=TASK/'dynamic-repaint-v2'
assert not (OUT/'1098_input.png').exists()
protected=[TASK/'inputs'/f'{pid}_input.png' for pid in (1308,1488,1098)]
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
orig=Image.open(BASE/'1098_original.png').convert('RGBA');mask=Image.open(BASE/'1098_editable.png').convert('L')
box=json.loads((TASK/'reference-map.json').read_text())['1098']['crop'];side=box[2]-box[0]
raw=Image.open(OUT/'1098_gemini.png').convert('RGB');assert raw.size==(1024,1024)
small=raw.resize((side,side),Image.Resampling.LANCZOS).convert('L').convert('RGB')
incoming=orig.convert('RGB');incoming.paste(small,box[:2])
weight=ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(.5)),mask)
result=Image.composite(incoming,orig.convert('RGB'),weight).convert('RGBA');result.putalpha(orig.getchannel('A'))
assert result.size==(121,86) and result.getchannel('A').tobytes()==orig.getchannel('A').tobytes()
changed=0
for a,b,m in zip(orig.get_flattened_data(),result.get_flattened_data(),mask.get_flattened_data()):
    if a!=b:assert m;changed+=1
result.save(OUT/'1098_input.png');orig.save(OUT/'1098_original.png')
incoming=incoming.convert('RGBA');incoming.putalpha(orig.getchannel('A'));incoming.save(OUT/'downsample_diagnostic.png')
previous=Image.open(TASK/'dynamic-local-v1/1098_input.png').convert('RGBA')
stages={'original':orig,'previous_light':previous,'new_downsample':incoming,'new_processed':result}
assembly=json.loads((ROOT/'reports/task018/assembly.json').read_text());cs={c['pid']:c for c in json.loads((ROOT/'reports/task018/components.json').read_text())}
trs={v['data']['m_GameObject']['m_PathID']:v['data'] for v in assembly['prefab'] if v['type']=='Transform'}
rs=sorted([v for v in assembly['prefab'] if v['type']=='SpriteRenderer'],key=lambda r:r['data']['m_SortingOrder'])
def tint(im,c):
    r,g,b,a=im.split();return Image.merge('RGBA',(r.point(lambda v:round(v*c[0]/255)),g.point(lambda v:round(v*c[1]/255)),b.point(lambda v:round(v*c[2]/255)),a))
def compose(im,color):
    out=Image.new('RGBA',(240,240))
    for r in rs:
        rd=r['data'];pid=rd['m_Sprite']['m_PathID'];c=cs[pid];tr=trs[rd['m_GameObject']['m_PathID']];w,h=c['logical_size']
        xy=(round(120+tr['m_LocalPosition']['x']*100-c['pivot'][0]*w),round(230-tr['m_LocalPosition']['y']*100-(1-c['pivot'][1])*h))
        layer=im if pid==1098 else Image.open(BASE/f'{pid}_original.png').convert('RGBA')
        out.alpha_composite(tint(layer,color if pid==1098 else ((185,130,105) if pid==2505 else (255,255,255))),xy)
    return out
def panel(im):
    out=Image.new('RGBA',(350,240),(210,217,225,255));crop=im.crop(im.getbbox());scale=min(330/crop.width,220/crop.height)
    crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
    out.alpha_composite(crop,((350-crop.width)//2,(240-crop.height)//2));return out.convert('RGB')
font=ImageFont.load_default(size=17);sheet=Image.new('RGB',(1460,870),(32,36,43));d=ImageDraw.Draw(sheet)
d.text((12,10),'1098 | original / previous / new downsample diagnostic / new processed',font=font,fill='white')
for i,(name,im) in enumerate(stages.items()):
    x=10+i*364;d.text((x,45),name,font=font,fill='white');sheet.paste(panel(im),(x,70))
    for row,color in enumerate([(255,255,255),(156,106,65)]):
        comp=compose(im,color);comp.save(OUT/f'{name}_{color[0]}_composite.png');sheet.paste(panel(comp),(x,350+row*270))
        d.text((x,325+row*270),'white layers' if row==0 else 'brown layers',font=font,fill='white')
sheet.save(OUT/'comparison.png')
# Native-size views beside enlarged previews, avoiding an enlarged-only verdict.
native=Image.new('RGBA',(600,280),(210,217,225,255));nd=ImageDraw.Draw(native)
for i,(name,im) in enumerate([('original',orig),('new',result)]):
    nd.text((15+i*300,12),name,font=font,fill='black');native.alpha_composite(compose(im,(255,255,255)),(20+i*300,30))
native.convert('RGB').save(OUT/'native-scale.png')
record=json.loads((OUT/'1098_gemini.json').read_text('utf-8'));usage=record['usage'];missing=max(0,usage.get('candidates_token_count',0)-sum(i.get('token_count',0) for i in usage.get('candidates_tokens_details',[])))
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==hashes[str(p)] for p in protected)
evidence=dict(paid_calls_this_round=1,paid_calls_task019_total=4,automatic_retries=0,estimated_usd_partial=record['estimated_cost_usd'],unclassified_output_tokens=missing,conditional_usd_if_unclassified_text=record['estimated_cost_usd']['amount']+missing*1.5/1e6,billing_nzd_and_month_total='not available from tool; no billing changes',original_alpha_identical=True,outside_mask_identical=True,logical_size=[121,86],changed_pixels=changed,feather='GaussianBlur(0.5) multiplied by editable mask, no erosion',previous_inputs_unchanged=hashes,resource_encoding=False,geometry='known inverse crop only; internal lock correspondence requires visual review',files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
(OUT/'validation.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps({k:evidence[k] for k in ['paid_calls_this_round','estimated_usd_partial','conditional_usd_if_unclassified_text','changed_pixels','original_alpha_identical','outside_mask_identical']}))
