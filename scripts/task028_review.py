"""Offline review. Layout proxy is an inverse mesh for visual isolation only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path('artifacts/task028')
def pic(name):return Image.open(p/(name+'.png')).convert('RGB')
def remap(name):
 im=pic(name)
 # new positions sampled at approximated CP009 feature landmarks in the same viewport
 rows=[
 (0,0,[0,140,230,290,338,370,490]),
 (200,190,[0,160,253,311,357,394,490]),
 (274,242,[0,160,263,322,362,398,490]),
 (301,263,[0,160,263,322,362,398,490]),
 (337,292,[0,160,263,322,362,398,490]),
 (379,359,[0,153,257,315,365,390,490]),
 (409,393,[0,142,239,287,348,387,490]),
 (451,451,[0,140,221,269,353,375,490]),
 (474,483,[0,140,216,270,360,382,490]),
 (515,515,[0,140,230,290,338,370,490])]
 xs=[0,140,230,290,338,370,490];mesh=[]
 for (y,v,a),(yy,vv,b) in zip(rows,rows[1:]):
  for i in range(len(xs)-1):
   mesh.append(((xs[i],y,xs[i+1],yy),(a[i],v,b[i],vv,b[i+1],vv,a[i+1],v)))
 im.transform(im.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC).save(p/(name+'-proxy.png'))
for tag in ('draft','sculpt'):remap(tag)
def label(im,x,y,s,size=22,c='#e5effc'):
 ImageDraw.Draw(im).text((x,y),s,fill=c,font=ImageFont.load_default(size=size))
def board(name,title,desc,cells,cols,sz=490):
 h=round(sz*515/490);w=sz+20
 sheet=Image.new('RGB',(w*cols+20,102+((len(cells)+cols-1)//cols)*(h+62)),'#101b2c')
 label(sheet,20,12,title,30);label(sheet,20,55,desc,18,'#b3c8dc')
 for i,(key,txt) in enumerate(cells):
  x=20+i%cols*w;y=94+i//cols*(h+62)
  label(sheet,x,y,txt,20,'#ffd69d')
  src=pic(key);src.thumbnail((sz,h),Image.Resampling.LANCZOS)
  sheet.paste(src,(x+(sz-src.width)//2,y+36+(h-src.height)//2))
 sheet.save(p/(name+'.png'))
board('review','028    /    Branock     +     portrait study','Top: baseline, style reference, chosen concept.     Bottom: native mask test, separated artwork, offline binary reload.',[
 ('baseline','CP009   /   baseline'),('../task027/A2','A2   /   reference'),('bright','02   /   Gemini concept'),
 ('clipped','Old mesh   /   clipping simulation'),('draft','New geometry   /   pre-BC3'),('reloaded','12 sprites   /   disk reload')],3)
board('compare','Shape    +    shade','Left: approximate CP009 landmark spacing (warp only).   Right: new design.   Compare vertically for shadow intensity.',[
 ('draft-proxy','01   /   Old spacing proxy, light'),('draft','02   /   New spacing, light'),
 ('sculpt-proxy','03   /   Old spacing proxy, deep'),('sculpt','04   /   New spacing, deep')],2)
board('checks','Swaps    /    disk reload','Same body and settings except the indicated changes.   Hair01 and Face02 are unadapted.   No live game rendering.',[
 ('reloaded','01   /   Hair23, Face01, Beard01'),('shaved','02   /   Beard off'),('bald','03   /   Hair and beard off'),
 ('otherhair','04   /   Hair01'),('otherface','05   /   Face02'),('tint','06   /   Skin, hair and eyes')],3)
board('fixes','Failure cases    /    before and after','Top: stale atlas edges.   Bottom: nose ink moved from Face01 to the common outline.',[
 ('edge-failure','01   /   First reload'),('reloaded','02   /   Clean margins'),('missing-nose','03   /   Face02, missing nose'),('otherface','04   /   Shared nose')],2)
board('concepts','Two input directions    /    raw Gemini','Same A2 input.  The second design was selected for component reconstruction.  These are not in-game renders.',[('calm','01   /   Calm'),('bright','02   /   Alert')],2,580)
sheet=Image.new('RGB',(1040,511),'#101b2c')
label(sheet,26,20,'Portrait scale     /     offline estimates',30)
label(sheet,26,65,'Left pair 204 x 310.   Right pair 136 x 207.   View at 100%.',19)
for n,source in enumerate(['../task026/portrait-rgba','portrait']):
 im=Image.open(p/(source+'.png')).convert('RGBA').crop((174,166,959,1359))
 bg=Image.new('RGB',im.size,'#36465e');bg.paste(im,mask=im.getchannel('A'))
 for x,y,size in [(28+247*n,140,(204,310)),(601+198*n,243,(136,207))]:
  label(sheet,x,y-34,['CP009','028 reload'][n],19,'#ffd69d')
  sheet.paste(bg.resize(size,Image.Resampling.LANCZOS),(x,y))
sheet.save(p/'scale.png')
board('ab','Static portrait    /    matched crop','Identical save snapshot and armor.  Compare the eyes, cheek, chin and the swept hair silhouette.',[('baseline','CP009'),('reloaded','028   /   disk reload')],2)
sheet=Image.new('RGB',(1220,1020),'#101b2c')
label(sheet,20,16,'Twelve native layers    /    BC3 reload',30)
for i,n in enumerate(['Hair back','Skin base','Skin shade','Hair shadow','Outline + nose','Eye white','Iris tint','Brows + mouth','Eye glint','Short beard','Hair front','Hair sheen']):
 x=20+i%3*400;y=74+i//3*236
 tile=Image.open(p/f'layer{i}.png').convert('RGBA');tile.thumbnail((380,184))
 label(sheet,x,y,n,19,'#ffd69d')
 ImageDraw.Draw(sheet).rectangle((x,y+30,x+380,y+216),'#65748c')
 sheet.paste(tile,(x+(380-tile.width)//2,y+30+(186-tile.height)//2),tile)
sheet.save(p/'layers.png')
# Additional isolation: exact same clean layers, moving only the two brow/eye groups.
from PIL import ImageChops
def layout(dx,dy,fx,fy):
 layer=lambda i:Image.open(p/f'clean{i}.png').convert('RGBA')

 # Keep the same draft outside a local eye patch.
 img=pic('draft').convert('RGBA')
 blank=Image.new('RGBA',(1300,1300))
 for i,color in enumerate(['#ffffff','#fde4dd','#f1b29e','#f1b29e','#ffffff','#ffffff','#12b900','#ffffff','#ffffff']):
  tile=layer(i)
  if i>=5:
   for bb,x,y in [((545,421,679,555),dx,dy),((679,421,772,555),fx,fy)]:
    patch=tile.crop(bb)
    tile.paste((0,0,0,0),bb)
    tile.alpha_composite(patch,(bb[0]+x,bb[1]+y))
  blank.alpha_composite(ImageChops.multiply(tile,Image.new('RGBA',tile.size,color)))
 for i in (10,11):blank.alpha_composite(layer(i))
 patch=blank.crop((520,420,754,563));img.paste('#32425c',(175,209,409,352));img.alpha_composite(patch,(175,209))
 return img.convert('RGB')
layout(-26,28,1,10).save(p/'lower.png')
layout(-13,14,0,5).save(p/'mid.png')
assert not ImageChops.difference(layout(0,0,0,0),pic('draft')).getbbox()
board('eyes','Eye placement    /    isolated test','Same head, expression, nose, mouth and lighting.   Only eye and brow positions vary.   Offline layers before BC3.',[
 ('lower','A   /   Lower, wider spacing'),('mid','B   /   Half shift'),('draft','C   /   Selected placement')],3)
