from pathlib import Path
import sys,hashlib,json
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'artifacts/task027'
out.mkdir(exist_ok=True)
(out/'.gitignore').write_text('*\n')
if sys.argv[1]=='prepare':
 Image.open(sys.argv[2]).convert('RGB').save(out/'A2.png')
 for mode,box in [('portrait',(102,200,1202,1300)),('battle',(596,159,1520,1391)),('head',(345,211,835,701))]:
  im=Image.open(root/'artifacts/task026'/(('portrait' if mode=='head' else mode)+'-rgba.png')).crop(box)
  bg=Image.new('RGB',im.size,'#394863');bg.paste(im,mask=im.getchannel('A'));bg.save(out/(mode+'-layout.png'))
 sys.exit()
style='Image one (A2) is the sole art direction. Mature handsome adult male knight, swept windswept silver white hair with broad ivory locks and violet shadow planes, expressive sage green eyes and substantial shaped eyebrows, short silver stubble, confident subtle half smile. Premium Japanese RPG illustration. Match the precise tapered ink, warm sculptural face planes, hard-edged but luminous cel shadows and restrained silver-lavender armor with midnight collar, gold shield edge and compass star. Plain flat slate blue background, no frame, no lettering, no label.'
free=style+' Paint a fresh square bust portrait looking three quarters to the right, head fully visible and both shoulders in frame.'
shape=style+' Image two is a geometry template ONLY. Replace its flat simplified drawing entirely with the detailed brushwork and anatomy of image one. Fit precisely over the second image: preserve exact framing, placement of face, eyes, hairline, chin, silhouette, armor and shield edges. No changes to pose or zoom.'
jobs={'test1':(free,None),'test2':(free,None),'test3':(free+' Change only the gaze to look slightly to the left.',None),'portrait1':(shape,'portrait'),'portrait2':(shape,'portrait'),'head1':(shape+' Keep head and hair exactly within image two. Focus all detail on the natural face, ear, brow, smile and white hair.','head'),'battle1':(shape+' Full body from head to feet exactly as in image two. Preserve compact tactical sprite proportions, sword and shield pose, use bold shadow shapes readable at small size.','battle')}
jobs['head2']=jobs['head1']
jobs['combat']=(shape+' This is a closeup of a chibi combat unit. Keep exact proportions from the second input, especially the eyes. Paint the face with strong brows, faceted nose, crisp cheek shadows and individual broad locks of white hair.', 'combat')
job=sys.argv[1];prompt,layout=jobs[job]
assert len(list(out.glob('*.json')))<9 and __debug__
src=root/'scripts/gemini_image.py'
code=src.read_text('utf8')
if layout:
 marker='            image_config = types.ImageConfig(aspect_ratio=args.aspect_ratio, image_size=args.image_size)'
 assert code.count(marker)==1
 code=code.replace(marker,"""            guide=Path('artifacts/task027/"""+layout+"""-layout.png')
            parts.append(types.Part.from_bytes(data=guide.read_bytes(),mime_type='image/png'))
            reference['layout']={'name':guide.name,'sha256':hashlib.sha256(guide.read_bytes()).hexdigest()}
"""+marker)
sys.argv=[str(src),'--prompt',prompt,'--reference','artifacts/task027/A2.png','--aspect-ratio','3:4' if layout=='battle' else '1:1','--output',f'artifacts/task027/{job}.png']
exec(compile(code,str(src),'exec'),{'__name__':'__main__','__file__':str(src)})
