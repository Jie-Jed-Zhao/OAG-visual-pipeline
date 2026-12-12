"""Review sheets from Task018 outputs; no game access or image regeneration."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'artifacts/task018'
REP=ROOT/'reports/task018'
parser=argparse.ArgumentParser();parser.add_argument('--run-name');args=parser.parse_args()
if args.run_name:
    assert args.run_name.isascii() and all(c.isalnum() or c in '-_' for c in args.run_name)
    OUT=OUT/'runs'/args.run_name;REP=REP/'runs'/args.run_name
assert not (OUT/'comparison.png').exists()
cs={c['pid']:c for c in json.loads((REP/'components.json').read_text('utf-8'))}
assembly=json.loads((REP/'assembly.json').read_text('utf-8'))
font=ImageFont.load_default(size=17);small=ImageFont.load_default(size=13)
def load(pid,variant):
    p=OUT/f'{pid}_{variant}.png'
    return Image.open(p if p.exists() else OUT/f'{pid}_original.png').convert('RGBA')
def tint(im,col):
    out=im.copy();out.putdata([(*(round(p[i]*col[i]/255) for i in range(3)),p[3]) for p in im.get_flattened_data()]);return out
def panel(im,size):
    out=Image.new('RGBA',size,(207,215,222,255));d=ImageDraw.Draw(out)
    for y in range(0,size[1],16):
        for x in range(0,size[0],16):
            if (x//16+y//16)%2:d.rectangle((x,y,x+15,y+15),fill=(235,240,244,255))
    crop=im.crop(im.getbbox());scale=min((size[0]-16)/crop.width,(size[1]-16)/crop.height)
    crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
    out.alpha_composite(crop,((size[0]-crop.width)//2,(size[1]-crop.height)//2));return out.convert('RGB')
layers=Image.new('RGB',(1400,680),(28,33,42));d=ImageDraw.Draw(layers)
d.text((15,10),'Hair_01 | original layers | neutral white | independent enlarged crops',font=font,fill='white')
for i,(pid,c) in enumerate(cs.items()):
    x=10+(i%5)*278;y=50+(i//5)*310
    layers.paste(panel(load(pid,'original'),(265,245)),(x,y))
    d.text((x,y+250),f'{pid} | {c["logical_size"][0]}x{c["logical_size"][1]}',font=font,fill='white')
    d.text((x,y+273),c['name'],font=small,fill='white')
layers.save(OUT/'layers.png')
transforms={v['data']['m_GameObject']['m_PathID']:v['data'] for v in assembly['prefab'] if v['type']=='Transform'}
renderers=sorted([v for v in assembly['prefab'] if v['type']=='SpriteRenderer'],key=lambda r:r['data']['m_SortingOrder'])
def composite(kind,variant,color):
    if kind in ('male','female'):
        pids=[2052,1308,1342] if kind=='male' else [1322,1488,1989]
        out=Image.new('RGBA',(1024,1024))
        for pid,col in zip(pids,[(185,130,105),color,(255,255,255)]):out.alpha_composite(tint(load(pid,variant),col))
        return out
    out=Image.new('RGBA',(240,240))
    for r in renderers:
        rd=r['data'];pid=rd['m_Sprite']['m_PathID'];c=cs[pid];tr=transforms[rd['m_GameObject']['m_PathID']]
        assert all(abs(tr['m_LocalScale'][k]-1)<1e-5 for k in 'xyz')
        assert abs(tr['m_LocalRotation']['w']-1)<1e-5
        w,h=c['logical_size'];ppu=c['ppu'];assert ppu==100
        # World x=0 is canvas x=120; world y=0 is canvas y=230.
        x=round(120+tr['m_LocalPosition']['x']*ppu-c['pivot'][0]*w)
        y=round(230-tr['m_LocalPosition']['y']*ppu-(1-c['pivot'][1])*h)
        col=color if r['path_id'] in assembly['HairMonoB']['hair_color_renderers'] else ((185,130,105) if r['path_id']==assembly['HairMonoB']['skin_shade'] else (255,255,255))
        out.alpha_composite(tint(load(pid,variant),col),(x,y))
    return out
sheet=Image.new('RGB',(1260,1510),(28,33,42));d=ImageDraw.Draw(sheet)
d.text((15,10),'Hair_01 | original / art input / BC3 reloaded | offline encoded-space tint approximation',font=font,fill='white')
d.text((15,34),'Hair-only layers: no head/body. Skin shade held fixed. Nearest-neighbor enlarged crops.',font=small,fill='white')
for row,(colorname,color,kind) in enumerate((cn,col,k) for cn,col in [('white',(255,255,255)),('brown',(156,106,65))] for k in ('male','female','battle')):
    for col,variant in enumerate(('original','input','reloaded')):
        im=composite(kind,variant,color);im.save(OUT/f'{kind}_{colorname}_{variant}_composite.png')
        x=10+col*416;y=65+row*239
        d.text((x,y),f'{kind} / {colorname} / {variant}',font=font,fill='white')
        sheet.paste(panel(im,(405,205)),(x,y+25))
sheet.save(OUT/'comparison.png')
mask_sheet=Image.new('RGB',(1260,390),(28,33,42));d=ImageDraw.Draw(mask_sheet)
d.text((15,10),'Editable RGB region | green overlay | alpha, edge blocks and other layers locked',font=font,fill='white')
for i,pid in enumerate((1308,1488,1098)):
    im=load(pid,'original');mask=Image.open(OUT/f'{pid}_editable.png');overlay=Image.new('RGBA',im.size,(0,255,70,0));overlay.putalpha(mask.point(lambda v:100 if v else 0));im=Image.alpha_composite(im,overlay)
    mask_sheet.paste(panel(im,(400,300)),(10+i*416,65));d.text((10+i*416,40),str(pid),font=font,fill='white')
mask_sheet.save(OUT/'editable-regions.png')
print('layers.png, comparison.png, editable-regions.png and 18 aligned composites created')
