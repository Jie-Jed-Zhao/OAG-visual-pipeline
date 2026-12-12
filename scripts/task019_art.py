"""Task019 local reference preparation and deterministic RGB adaptation only."""
import argparse,json,importlib.util
from pathlib import Path
from PIL import Image,ImageFilter,ImageChops,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'artifacts/task019';OLD=ROOT/'artifacts/task018'
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['references','process','preview']);ap.add_argument('--pid',type=int);args=ap.parse_args()
mapping=json.loads((OUT/'reference-map.json').read_text())
def source(pid):return Image.open(OLD/f'{pid}_original.png').convert('RGBA')
if args.action=='references':
    for pid in (1488,1098):
        assert str(pid) not in mapping
        im=source(pid);b=im.getbbox();side=max(b[2]-b[0],b[3]-b[1])+ (64 if pid==1488 else 20)
        cx=(b[0]+b[2])//2;cy=(b[1]+b[3])//2;box=(cx-side//2,cy-side//2,cx-side//2+side,cy-side//2+side)
        ref=Image.new('RGBA',(side,side),(64,64,64,255));ref.alpha_composite(im.crop(box));ref=ref.convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS)
        ref.save(OUT/f'{pid}_reference.png')
        sheet=Image.new('RGB',(2048,1024));sheet.paste(ref,(0,0));sheet.paste(Image.open(OUT/'1308_gemini.png'),(1024,0));sheet.save(OUT/f'{pid}_brief.png')
        mapping[str(pid)]={'crop':box,'reference_size':[1024,1024],'original_size':im.size}
    (OUT/'reference-map.json').write_text(json.dumps(mapping,indent=2))
elif args.action=='process':
    pid=args.pid;dest=OUT/'inputs';dest.mkdir(exist_ok=True);assert not (dest/f'{pid}_input.png').exists()
    original=source(pid);mask=Image.open(OLD/f'{pid}_editable.png').convert('L');box=mapping[str(pid)]['crop'];side=box[2]-box[0]
    gen=Image.open(OUT/f'{pid}_gemini.png').convert('RGB');assert gen.size==(1024,1024)
    # Known inverse reference transform, not guessed deformable alignment.
    gen=gen.resize((side,side),Image.Resampling.LANCZOS).convert('L').convert('RGB')
    canvas=original.convert('RGB');canvas.paste(gen,box[:2])
    # Fade only inside the editable region to avoid hard block-edge seams.
    inner=mask.filter(ImageFilter.MinFilter(5));weight=ImageChops.multiply(inner.filter(ImageFilter.GaussianBlur(1)),mask)
    result=Image.composite(canvas,original.convert('RGB'),weight).convert('RGBA');result.putalpha(original.getchannel('A'))
    result.save(dest/f'{pid}_input.png')
    spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/task018_art_interface.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
    api.load_art(OLD/f'{pid}_original.png',OLD/f'{pid}_editable.png',dest/f'{pid}_input.png')
    detail=result.crop(original.getbbox());scale=min(800/detail.width,620/detail.height)
    detail.resize((round(detail.width*scale),round(detail.height*scale)),Image.Resampling.NEAREST).save(OUT/f'{pid}_processed-detail.png')
    print(pid,'alpha/size/outside mask PASS')
else:
    assembly=json.loads((ROOT/'reports/task018/assembly.json').read_text());cs={c['pid']:c for c in json.loads((ROOT/'reports/task018/components.json').read_text())}
    trs={v['data']['m_GameObject']['m_PathID']:v['data'] for v in assembly['prefab'] if v['type']=='Transform'}
    rs=sorted([v for v in assembly['prefab'] if v['type']=='SpriteRenderer'],key=lambda v:v['data']['m_SortingOrder'])
    def image(pid,mod):
        p=OUT/'inputs'/f'{pid}_input.png';return Image.open(p).convert('RGBA') if mod and p.exists() else source(pid)
    def tint(im,col):
        r,g,b,a=im.split();return Image.merge('RGBA',(r.point(lambda v:round(v*col[0]/255)),g.point(lambda v:round(v*col[1]/255)),b.point(lambda v:round(v*col[2]/255)),a))
    sheet=Image.new('RGB',(1000,1450),(35,39,46));d=ImageDraw.Draw(sheet);font=ImageFont.load_default(size=17)
    for row,(kind,color) in enumerate((k,c) for c in [(255,255,255),(156,106,65)] for k in ['male','female','battle']):
        for col,mod in enumerate([False,True]):
            out=Image.new('RGBA',(1024,1024) if kind!='battle' else (240,240))
            if kind!='battle':
                ids=[2052,1308,1342] if kind=='male' else [1322,1488,1989]
                for pid,c in zip(ids,[(185,130,105),color,(255,255,255)]):out.alpha_composite(tint(image(pid,mod),c))
            else:
                for r in rs:
                    rd=r['data'];pid=rd['m_Sprite']['m_PathID'];c=cs[pid];tr=trs[rd['m_GameObject']['m_PathID']];w,h=c['logical_size']
                    xy=(round(120+tr['m_LocalPosition']['x']*100-c['pivot'][0]*w),round(230-tr['m_LocalPosition']['y']*100-(1-c['pivot'][1])*h))
                    color2=color if pid==1098 else ((185,130,105) if pid==2505 else (255,255,255));out.alpha_composite(tint(image(pid,mod),color2),xy)
            out.save(OUT/f'{kind}_{color[0]}_{"art" if mod else "original"}_composite.png')
            crop=out.crop(out.getbbox());scale=min(470/crop.width,200/crop.height);crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
            panel=Image.new('RGBA',(480,205),(210,217,225,255));panel.alpha_composite(crop,((480-crop.width)//2,(205-crop.height)//2));x=10+col*495;y=10+row*240
            d.text((x,y),f'{kind} | {color} | {"ART" if mod else "ORIGINAL"}',font=font,fill='white');sheet.paste(panel.convert('RGB'),(x,y+25))
    sheet.save(OUT/'comparison.png')
