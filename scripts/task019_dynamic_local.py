"""Bounded dynamic-only stage comparison; no API, encoder or historical writes."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'artifacts/task018';TASK=ROOT/'artifacts/task019'
OUT=TASK/'dynamic-local-v1';OUT.mkdir(exist_ok=False)
protected=[TASK/'inputs'/f'{pid}_input.png' for pid in (1308,1488,1098)]
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
original=Image.open(BASE/'1098_original.png').convert('RGBA');mask=Image.open(BASE/'1098_editable.png').convert('L')
box=json.loads((TASK/'reference-map.json').read_text())['1098']['crop'];side=box[2]-box[0]
raw=Image.open(TASK/'1098_gemini.png').convert('RGB')
small=raw.resize((side,side),Image.Resampling.LANCZOS).convert('L').convert('RGB')
incoming=original.convert('RGB');incoming.paste(small,box[:2])
oldweight=ImageChops.multiply(mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)),mask)
newweight=ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(.5)),mask)
def blend(weight):
    im=Image.composite(incoming,original.convert('RGB'),weight).convert('RGBA');im.putalpha(original.getchannel('A'));return im
ungated=incoming.convert('RGBA');ungated.putalpha(original.getchannel('A'))
stages={'original':original,'downsample_only':ungated,'mask_only':blend(mask),'previous':blend(oldweight),'light_feather':blend(newweight)}
assert stages['previous'].tobytes()==Image.open(TASK/'inputs/1098_input.png').convert('RGBA').tobytes()
for name,im in stages.items():
    im.save(OUT/f'{name}.png')
    if name in ('mask_only','previous','light_feather'):
        assert im.getchannel('A').tobytes()==original.getchannel('A').tobytes()
        assert all(a==b or m for a,b,m in zip(original.get_flattened_data(),im.get_flattened_data(),mask.get_flattened_data()))
stages['light_feather'].save(OUT/'1098_input.png')
oldweight.save(OUT/'previous_weight.png');newweight.save(OUT/'light_weight.png')
assembly=json.loads((ROOT/'reports/task018/assembly.json').read_text())
components={c['pid']:c for c in json.loads((ROOT/'reports/task018/components.json').read_text())}
trs={v['data']['m_GameObject']['m_PathID']:v['data'] for v in assembly['prefab'] if v['type']=='Transform'}
rs=sorted([v for v in assembly['prefab'] if v['type']=='SpriteRenderer'],key=lambda v:v['data']['m_SortingOrder'])
def tint(im,col):
    r,g,b,a=im.split();return Image.merge('RGBA',(r.point(lambda v:round(v*col[0]/255)),g.point(lambda v:round(v*col[1]/255)),b.point(lambda v:round(v*col[2]/255)),a))
def compose(im,color):
    out=Image.new('RGBA',(240,240))
    for r in rs:
        rd=r['data'];pid=rd['m_Sprite']['m_PathID'];c=components[pid];tr=trs[rd['m_GameObject']['m_PathID']];w,h=c['logical_size']
        xy=(round(120+tr['m_LocalPosition']['x']*100-c['pivot'][0]*w),round(230-tr['m_LocalPosition']['y']*100-(1-c['pivot'][1])*h))
        layer=im if pid==1098 else Image.open(BASE/f'{pid}_original.png').convert('RGBA')
        col=color if pid==1098 else ((185,130,105) if pid==2505 else (255,255,255))
        out.alpha_composite(tint(layer,col),xy)
    return out
def panel(im,size,bbox=None):
    out=Image.new('RGBA',size,(210,217,225,255));crop=im.crop(bbox or im.getbbox());s=min((size[0]-10)/crop.width,(size[1]-10)/crop.height)
    crop=crop.resize((round(crop.width*s),round(crop.height*s)),Image.Resampling.NEAREST)
    out.alpha_composite(crop,((size[0]-crop.width)//2,(size[1]-crop.height)//2));return out.convert('RGB')
font=ImageFont.load_default(size=17);smallfont=ImageFont.load_default(size=13)
sheet=Image.new('RGB',(1500,890),(32,36,43));d=ImageDraw.Draw(sheet)
d.text((12,10),'1098 stage isolation | downsample-only column is diagnostic, NOT permitted input',font=font,fill='white')
composites={}
for i,(name,im) in enumerate(stages.items()):
    x=10+i*298;d.text((x,45),name,font=font,fill='white')
    sheet.paste(panel(im,(286,225),original.getbbox()),(x,70))
    for row,color in enumerate([(255,255,255),(156,106,65)]):
        comp=compose(im,color);composites[name,color[0]]=comp;comp.save(OUT/f'{name}_{color[0]}_composite.png')
        sheet.paste(panel(comp,(286,225)),(x,335+row*270))
        d.text((x,312+row*270),'layers + '+('white tint' if row==0 else 'brown tint'),font=smallfont,fill='white')
sheet.save(OUT/'stages.png')
highbox=(-box[0]*1024/side,-box[1]*1024/side,(original.width-box[0])*1024/side,(original.height-box[1])*1024/side)
sampling=Image.new('RGB',(1000,420),(64,64,64));sd=ImageDraw.Draw(sampling)
sd.text((15,10),'Gemini native-resolution crop',font=font,fill='white');sd.text((515,10),'Downsample to 121x86, enlarged',font=font,fill='white')
hi=raw.crop(tuple(round(x) for x in highbox));hi.thumbnail((480,370));sampling.paste(hi,(10,40))
lo=incoming.resize((484,344),Image.Resampling.NEAREST);sampling.paste(lo,(510,40));sampling.save(OUT/'sampling.png')
def delta(a,b,allowed=None):
    return sum(sum(abs(p[i]-q[i]) for i in range(3)) for p,q,m in zip(a.get_flattened_data(),b.get_flattened_data(),allowed.get_flattened_data() if allowed else [255]*(a.width*a.height)) if m)
valid=sum(bool(m) for m in mask.get_flattened_data());full=delta(original,stages['mask_only'],mask)
metrics={}
for name in ('mask_only','previous','light_feather'):
    im=stages[name];metrics[name]={'rgb_absolute_change_inside_mask':delta(original,im,mask),'fraction_of_unblended_mask_change':delta(original,im,mask)/full,'composited_white_rgb_absolute_change':delta(composites['original',255],composites[name,255])}
result={'mask_pixels':valid,'original_size':original.size,'old_mean_weight_inside_mask':sum(oldweight.get_flattened_data())/(255*valid),'new_mean_weight_inside_mask':sum(newweight.get_flattened_data())/(255*valid),'metrics':metrics,'interpretation':'Change magnitude/weight retention, NOT perceptual quality or causal attribution percentages','invariants':'original alpha, size and outside-mask pixels identical for masked variants','static_and_previous_inputs_unchanged':all(hashlib.sha256(p.read_bytes()).hexdigest()==before[str(p)] for p in protected),'paid_calls':0,'encoding':False}
assert result['static_and_previous_inputs_unchanged']
(OUT/'observations.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
