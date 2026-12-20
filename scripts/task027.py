"""Task027 offline only. Use the retained CP009 inputs. No live save access."""
from pathlib import Path
import sys,collections,zlib,etcpak
from PIL import ImageOps,ImageFilter,ImageStat
here=Path(__file__).resolve().parent
src=here/'task024_assemble.py'
code=src.read_text('utf-8-sig').split('results={};panels={}')[0]
code=code.replace("out=root/'artifacts/task024'","out=root/'artifacts/task027'")
code=code.replace("save=folder/'111.save';before=digest(save)","")
code=code.replace("d=dict(roster(files))[636]", "d=read('artifacts/task024/evidence.json')['appearance']")
assert '111.save' not in code and __debug__
exec(compile(code,str(src),'exec'))
orig=streams.copy();prior=root/'artifacts/task026'
expected=read('artifacts/task026/verification.json')
for a in ('R','S2'):
 streams[a]=prior/'package'/orig[a].name
 assert digest(streams[a])==expected['streams'][a]['candidate']
hair=d['Hair'];rgba='RGBA'
def flat(im):
 bg=Image.new('RGB',im.size,'#32425c');bg.paste(im,mask=im.getchannel('A'));return bg
def alpha(im):return im.getchannel('A')
def mask(k):
 im,s,m=get(k);pts=[uv(s,complex(x,y)) for x,y,z in m.m_Vertices]
 dst=Image.new('L',im.size)
 for group in m.get_triangles():
  for tri in group:ImageDraw.Draw(dst).polygon([(pts[i].real,pts[i].imag) for i in tri],255)
 return dst
raster0=raster
captured=[]
def capture(panel,im,src,dst,triangles):
 layer=Image.new('RGBA',panel.size)
 raster0(layer,im,src,dst,triangles)
 captured.append((src,dst,triangles,alpha(layer)))
 panel.alpha_composite(layer)
P,pl=portrait(hair);raster=capture;B,bl=battle(hair);raster=raster0
for mode,im in zip(['portrait','battle'],[P,B]):
 assert not diff(im,Image.open(prior/(mode+'-rgba.png')))
def swap(face='S2:7468',hairid='S2:7509',beard=True):
 layers=list(pl)
 layers[0]=(rows[hairid]['M'][-1],'hair')
 layers[4]=(rows[hairid]['M'][0],'shade')
 layers[-2:]=[(rows[hairid]['M'][1],'hair'),(rows[hairid]['M'][2],None)]
 layers[6:10]=list(zip(rows[face]['M'][1:],[None,'eye',None,None]))
 im=Image.new('RGBA',P.size)
 for key,c in layers:
  if key and (beard or key!='S2:1422'):im.alpha_composite(tint(get(key)[0],c).resize(im.size,Image.Resampling.LANCZOS))
 return im
if '--probe' in sys.argv:
 for k,c in pl:
  im,s,m=get(k);mm=mask(k)
  print(k,im.getbbox(),mm.getbbox(),records[k]['translation'])
  if k!='R:3709':
   Image.merge('RGB',(alpha(im),mm,alpha(im))).crop(mm.getbbox()).save(out/(k.split(':')[1]+'-mask.png'))
 sys.exit()


def pic(n):return Image.open(out/(n+'.png')).convert('RGB')
def pasteart(im,size,xy):
 a=Image.new('RGB',size);a.paste(im,xy);return a
def smooth(m,r=1):return m.filter(ImageFilter.GaussianBlur(r))
def region(size,pts,r=0):
 im=Image.new('L',size)
 for p in pts:ImageDraw.Draw(im).polygon(p,255)
 return smooth(im,r) if r else im
def recolor(im,rgb):
 z=rgb.convert('RGB');z.putalpha(alpha(im));return z
def mix(im,rgb,m):return recolor(im,Image.composite(rgb.convert('RGB'),im.convert('RGB'),m))
def value(im):return im.convert('L')
def source(k):return get(k)[0]
def strength(im,lo=18,factor=6,high=235):
 return value(im).point(lambda x:max(0,min(high,(x-lo)*factor)))
def target(k,paint,m):targets[k]=mix(source(k),paint,m)
def withalpha(k,im):
 q=im.copy();q.putalpha(ImageChops.multiply(alpha(q),mask(k)));targets[k]=q
targets={}
res=Image.Resampling.LANCZOS
h=pic('head1').resize((490,490),res)
head=pasteart(h,P.size,(345,211))
coat=pasteart(pic('portrait1').resize((1100,1100),res),P.size,(102,200))
# Keep the closed collar, no dip of skin baked into class armor.
plate=source('R:3709')
collar=region(P.size,[[(378,586),(730,556),(755,757),(647,824),(550,769),(410,680)]],9)
target('R:3709',coat,ImageChops.multiply(strength(plate),ImageOps.invert(collar)))
# Prevent background and face colors bleeding into hair.
def hairpaint(k,paint,visible):
 im=source(k)
 cool=Image.blend(paint.convert('RGB'),value(paint).convert('RGB'),.42)
 neutral=ImageOps.colorize(value(im),'#140e24','#fffaf5','#777895')
 lum=strength(im,22,5,215)
 suitable=ImageChops.subtract(paint.getchannel(0),paint.getchannel(2)).point(lambda x:255 if x<23 else 0)
 weight=ImageChops.multiply(ImageChops.multiply(visible,suitable),lum)
 targets[k]=recolor(im,Image.composite(cool,neutral,weight))
hairpaint('S2:2184',head,Image.new('L',P.size,255))
hairpaint('S2:1929',head,region(P.size,[[(352,325),(446,380),(435,496),(449,588),(347,600)],[(727,417),(758,428),(758,593),(727,581)]]))
# Separate illumination from swappable features. Ear and nose belong to the common male template.
def cleanbase(img,mask0):
 z=img.copy();z.putalpha(ImageOps.invert(mask0))
 for r in [1,2,4,8,12,22,40]:
  sm=z.convert('RGBa').filter(ImageFilter.BoxBlur(r)).convert('RGBA')
  sm.putalpha(alpha(sm).point(lambda v:min(255,4*v)))
  z=Image.alpha_composite(sm,z)
 return z.convert('RGB')
exclude=region(h.size,[
 [(164,272),(206,242),(289,258),(312,294),(279,296),(229,275)],
 [(328,290),(341,267),(369,260),(371,279),(332,298)],
 [(174,305),(227,284),(277,294),(286,332),(264,347),(209,341)],
 [(326,321),(345,291),(372,293),(360,345),(333,340)],
 [(137,304),(164,328),(243,377),(326,382),(349,380),(346,429),(284,474),(207,435),(153,401)],
 [(215,377),(322,386),(335,428),(234,433)]])
clean=cleanbase(h,exclude.filter(ImageFilter.MaxFilter(5)))
# Suppress the crop's own hairline and outer edge.
faceregion=region(h.size,[[(100,281),(113,258),(139,276),(147,302),(142,342),(137,365),(120,363)],
 [(157,263),(177,244),(220,220),(267,234),(313,253),(355,240),(358,306),(350,371),(334,409),(288,462),(233,434),(164,383),(151,330)]],4)
faceregion=ImageChops.multiply(faceregion,ImageOps.invert(region(h.size,[[(140,316),(186,384),(297,461),(311,450),(351,382),(360,425),(313,488),(150,475)]],6)))
# Fill the jaw independently so no traces of the mouth, beard or collar remain.
lower=Image.new('RGB',h.size)
for y in range(490):
 for x in range(490):
  v=max(0,min(1,(x-170)/180))
  t=max(0,min(1,(y-385)/90))
  shadow=max(0,min(1,(x-319)/18))*.17
  lower.putpixel((x,y),tuple(int(max(0,c*(1-shadow))) for c in (249-13*v-15*t,209-16*v-22*t,183-11*v-22*t)))
jaw=region(h.size,[[(123,310),(192,354),(265,353),(287,390),(338,390),(361,357),(361,470),(149,481)]],7)
clean=Image.composite(lower,clean,jaw)
faceregion=ImageChops.lighter(faceregion,region(h.size,[[(157,319),(230,366),(331,397),(346,382),(320,478),(158,460)]],5))
# The jaw retains a native shade boundary. Keep eye sockets generic.
clean=Image.blend(Image.new('RGB',h.size,(253,224,208)),clean,.85)
skinRGB=Image.merge('RGB',tuple(ch.point(lambda v:min(255,v*255/c)) for ch,c in zip(clean.split(),colors['base'])))
target('S1:1796',pasteart(skinRGB,P.size,(345,211)),pasteart(faceregion,P.size,(345,211)).convert('L'))
# Route A preserves all alpha, including the narrow eyebrow line.
for k in ('S2:2197','S1:2423'):
 im=source(k);targets[k]=recolor(im,ImageOps.colorize(value(im),'#231722','#ffe6cc'))
def render_targets():
 global get
 old=get
 def modified(k):
  im,s,m=old(k);return targets.get(k,im),s,m
 get=modified
 try:return render(hair)
 finally:get=old
def export(tag,pair):
 for (im,_),mode,box in zip(pair,['portrait','battle'],[(102,200,1202,1300),(596,159,1520,1391)]):
  flat(im.crop(box)).save(out/(tag+'-'+mode+'.png'))
 flat(pair[0][0].crop((345,211,835,701))).save(out/(tag+'-face.png'))
def extend():
 # Remove old nose ink only in the common template, leave outer rim unchanged.
 for idx in ('S1:2423','S1:1862'):
  z=targets.get(idx,source(idx)).copy()
  z.paste((0,0,0,0),(632,503,682,601))
  withalpha(idx,z)
 # Add volume inside ear and at temple without attaching any hair or beard to the head.
 z=targets['S1:1796']
 ears=region(h.size,[[(106,278),(115,270),(125,277),(134,303),(139,340),(131,359),(123,355),(108,324)]],2)
 inner=Image.merge('RGB',tuple(ch.point(lambda v:min(255,v*255/c)) for ch,c in zip(h.split(),colors['base'])))
 targets['S1:1796']=mix(z,pasteart(inner,P.size,(345,211)),pasteart(ears,P.size,(345,211)).convert('L'))

 # Route B modifies opacity strictly inside the existing Face01 line sprite mesh.
 k='S2:2197';base=targets[k].copy()
 for box in [(496,470,635,500),(678,470,719,500),(613,598,712,636)]:base.paste((0,0,0,0),box)
 browpoly=[[(176,273),(200,257),(220,252),(248,256),(282,265),(296,276),(302,290),(269,281),(238,273),(212,268),(193,269)],
 [(332,289),(340,274),(354,267),(366,265),(371,276),(353,279)]]
 for j,poly in enumerate(browpoly):
  layer=h.copy();layer.putalpha(region(h.size,[poly],.6))
  box=[(173,249,305,292),(329,260,373,295)][j]
  part=layer.crop(box).resize([(132,30),(39,26)][j],res)
  shadeBrow=ImageOps.colorize(value(part),'#241a25','#a7a1ab','#5b5063',midpoint=155)
  part=recolor(part,shadeBrow)
  base.alpha_composite(part,[(500,471),(678,472)][j])
 lip=h.crop((245,393,334,432)).resize((55,25),res)
 lip.putalpha(region(lip.size,[[(0,5),(10,2),(25,7),(52,1),(54,9),(44,19),(28,23),(13,14)]],1.4))
 # Keep only translucent lip shadow and small glints; avoid a fixed PALE patch.
 shadeLip=value(lip).point(lambda x:min(255,max(0,(205-x)*2.3)))
 shine=value(lip).point(lambda x:min(84,max(0,(x-215)*3)))
 pigment=ImageOps.colorize(value(lip),'#291926','#fff6db','#89514a',midpoint=155)
 lip=recolor(lip,pigment)
 lip.putalpha(ImageChops.multiply(alpha(lip),ImageChops.lighter(shadeLip,shine)))
 base.alpha_composite(lip,(616,609))
 # soften the iris with a translucent reflected-light band, retain the independent eye tint
 iris=source('S2:1896')
 reflected=Image.new('RGBA',base.size,(125,149,156,0))
 reflected.putalpha(alpha(iris).point(lambda v:round(.34*v)))
 base=Image.alpha_composite(reflected,base)
 # Dark lash accents emphasize the outer third without altering tinted eye sockets.
 lash=Image.new('RGBA',base.size)
 for pts in [[(529,515),(561,507),(586,508),(606,517),(618,531),(604,522),(582,517),(559,517),(540,523)],[(678,532),(688,515),(708,508),(704,516),(689,521)]]:
  ImageDraw.Draw(lash).polygon(pts,(35,23,34,210))
 base=Image.alpha_composite(base,lash.filter(ImageFilter.GaussianBlur(.5)))
 withalpha(k,base)
 # Close the original nose knockout in the fill, not the eye or lip sprite.
 k='S1:1796'
 q=targets[k];al=alpha(q)
 al.paste(255,(637,502,681,599))
 q.putalpha(al)
 withalpha(k,q)
 # Darken and articulate the lips from within the existing face slot.



# Reuse skinned projections, avoiding reprojection of sword or shield onto cloth.
channel=alpha
cp26=(here/'task026.py').read_text('utf-8-sig')
exec(cp26[cp26.index('def parts(which)'):cp26.index("if '--parts'")])
allbody=body['parts']['body']
extra=[k for k in allbody if k not in pixels]
for k in extra:get(k)
baseline=pixels.copy()
def armor(im):
 # One cool palette for every action; keep the gold bevels and deep navy intact.
 rgb=im.convert('RGB');lum=value(im)
 metal=ImageOps.colorize(lum,'#211e38','#fffafa','#8082a3',midpoint=130)
 gold=ImageChops.subtract(rgb.getchannel(0),rgb.getchannel(2)).point(lambda x:max(0,255-12*x))
 wt=ImageChops.multiply(gold,strength(im,39,3,170))
 return mix(im,metal,wt)
for key in allbody:targets[key]=armor(source(key))
guide=pasteart(pic('battle1').resize((924,1232),res),B.size,(596,159))
above=Image.new('L',B.size)
for (kid,v,*_), (srcs,ds,tris,oc) in reversed(list(zip(bl,captured,strict=True))):
 im=source(v)
 if v in ('S2:2469','S2:1077','S2:1390','S2:1484','S2:1774') or v in allbody:
  m=Image.new('RGBA',im.size)
  tmp=guide.copy();tmp.putalpha(ImageChops.subtract(oc,above))
  raster0(m,tmp,ds,srcs,tris)
  if v in ('S2:2469','S2:1077'):hairpaint(v,m,alpha(m))
  else:
   strength0=ImageChops.multiply(alpha(m),strength(im,25,4,120))
   targets[v]=armor(mix(im,m,strength0))
 if v!='S2:2334':above=ImageChops.lighter(above,oc)
# Broad facial planes in the dynamic shared template, independent of hairstyle and expression.
for k in ('R:1730','S2:1041','S2:1042','S2:2364','S2:1043','S2:968'):
 im=source(k)
 flat(im).resize((im.width*5,im.height*5)).save(out/(k.split(':')[1]+'-layer.png'))

base=source('R:1730')
shade=Image.new('RGB',base.size,'#fff9f4')
for xy,col,rad in [
 ([(2,25),(23,21),(30,34),(19,46),(24,55),(49,72),(21,69),(0,46)],'#e7c8ba',2),
 ([(12,38),(19,42),(28,57),(15,48)],'#c39990',1),
 ([(62,27),(71,28),(68,61),(50,71),(64,57)],'#e9c3b7',1),
 ([(50,53),(61,48),(59,54)],'#d8afa8',.7)]:
 shade=Image.composite(Image.new('RGB',base.size,col),shade,region(base.size,[xy],rad))
targets['R:1730']=recolor(base,shade)
for k in ('S2:2364','S2:968','S2:1896'):
 im=source(k);targets[k]=recolor(im,ImageOps.colorize(value(im),'#0b090d','#dbd6d4','#686b6f'))
for k in ('S2:1041','S2:1050'):
 im=source(k);targets[k]=recolor(im,ImageOps.colorize(value(im),'#221927','#fcf8fb'))

routeA=render_targets();export('A',routeA)
extend()
for g in ['S2:2249','S2:2334']:
 glow=source(g);glow.putalpha(alpha(glow).point(lambda x:round(x*.34)))
 withalpha(g,glow)
# Expand each expression separately above the lid. Restrict changes to the original mesh.
for k,path in {
 'S2:1041':[(0,0),(50,0),(50,5),(37,8),(26,10),(15,7),(0,12)],
 'S2:1050':[(0,0),(51,0),(51,6),(44,7),(36,16),(29,17),(20,11),(0,10)],
 'S2:2517':[(0,0),(57,0),(57,4),(43,12),(31,12),(16,7),(0,6)],
 'S2:1138':[(0,0),(51,0),(51,9),(0,12)]}.items():
 brow=targets.get(k,source(k)).copy()
 clip=region(brow.size,[path])
 wide=alpha(brow).filter(ImageFilter.MaxFilter(3))
 extraBrow=Image.new('RGBA',brow.size,'#625466')
 extraBrow.putalpha(ImageChops.multiply(wide.point(lambda t:round(t*.82)),clip))
 withalpha(k,Image.alpha_composite(extraBrow,brow))

draft=render_targets();export('draft',draft)
originalGet=get
def mock(k):
 im,s,m=originalGet(k);return targets.get(k,im),s,m
get=mock
flat(swap('S2:7469','S2:7487',False).crop((345,211,835,701))).save(out/'alt.png')
oldcol=colors.copy();colors.update(hair=(42,31,54,255),eye=(85,150,237,255),base=(158,106,77,255),shade=(117,70,47,255))
flat(swap().crop((345,211,835,701))).save(out/'dark-draft.png')
colors.update(oldcol)
get=originalGet
if '--draft' in sys.argv:sys.exit()


# Reuse CP009 BC3 encoder. Deltas bind to CP009 R/S2 and original S1.
def safe(im):return alpha(im).point(lambda v:255 if v>=128 else 0)
for k,im in targets.items():
 source(k)
 im.save(out/(k.replace(':','_')+'.png'))
baseline=pixels.copy()
enc=cp26[cp26.index('groups=collections.defaultdict(list)'):cp26.index("for a in ('R','S2'):\n blob=")]
enc=enc.replace("for a in ('R','S2'):","for a in ('R','S1','S2'):").replace("  if a=='S2':","  if k in expanded:")
enc=enc.replace("offset=8 if a=='R' else 0","offset=0 if any(k in expanded for k in ks) else 8")
enc=enc.replace("if a=='R':assert not diff","if not any(k in expanded for k in ks):assert not diff")
expanded={'S2:2517','S2:1138','S2:1050','S2:2249','S2:2334','S1:1796','S1:1862','S1:2423','S2:2197','S2:1041'}
assert 'def encode(' in enc and 'k in expanded' in enc
exec(enc)
for a in ('R','S1','S2'):
 blob=bytearray(streams[a].read_bytes());startHash=sha(blob);patches=[]
 for (idx,tid),ks in groups.items():
  if idx==a:encode(a,tid,ks,blob,patches)
 import textwrap
 exec(textwrap.dedent(cp26[cp26.index(' patches.sort()'):cp26.index('textures.clear();pixels.clear()')]).replace('startHash==digest(orig[a])','startHash'))
textures.clear();pixels.clear()
final=render(hair);export('final',final)
for k in baseline:get(k)
changed=sorted(k for k in baseline if baseline[k]!=pixels[k])
print('targets',len(targets),'unchanged',set(targets)-set(changed),'unexpected',set(changed)-set(targets))
assert set(changed)<=set(targets)
for m,(im,ls),log in zip(['portrait','battle'],final,[pl,bl]):
 assert ls==log
 im.save(out/(m+'-rgba.png'))


record=dict(hashes=hashes,stats=stats,changed=changed,unchangedTargets=sorted(set(targets)-set(changed)),expanded=sorted(expanded),art={n:digest(out/(n+'.png')) for n in ['A2','head1','battle1','portrait1']})
record['probes']={}
saved=colors.copy()
for key in saved:
 colors[key]=(65,51,87,255)
 record['probes'][key]=[diff(a[0],b[0]) for a,b in zip(final,render(hair))]
 assert all(record['probes'][key])
 colors.update(saved)
assert not diff(final[0][0],swap())
for tag,face,fh,beard in [('other','S2:7469','S2:7487',False),('shaved','S2:7468',hair,False),('dark','S2:7468',hair,True),('green','S2:7468',hair,True)]:
 if tag=='dark':colors.update(hair=(42,31,54,255),eye=(85,150,237,255),base=(158,106,77,255),shade=(117,70,47,255))
 if tag=='green':colors.update(hair=(0,255,0,255),eye=(255,0,0,255))
 test=swap(face,fh,beard)
 flat(test.crop((345,211,835,701))).save(out/(tag+'.png'))
 if tag in ['dark','green']:flat(battle(hair)[0].crop((811,159,1281,629))).save(out/(tag+'-idle.png'))
 colors.update(saved)
assert all(digest(prior/'package'/orig[k].name)==expected['streams'][k]['candidate'] for k in ('R','S2'))
(out/'verification.json').write_text(json.dumps(record,indent=2))

# Show face states on an identical head mount. Bodies displayed separately.
pose=code[code.index('def battle('):code.index('# Verify the hair')]
pose=pose.replace("assert state=='Idle'","assert state in ('Idle','Attack','Hit','Chanting')").replace('def battle(','def face_pose(')
exec(pose)
for state in ('Idle','Attack','Hit','Chanting'):
 a,log=face_pose(hair,state)
 flat(a.crop((811,159,1281,629))).save(out/('state-'+state+'.png'))
 colors['eye']=(12,34,248,255)
 assert bool(diff(a,face_pose(hair,state)[0]))==(state in ('Idle','Attack'))
 colors.update(saved)
for name in ('Hit','Attack','Hostile_Casting','Casting1'):
 ks=[v for k,v in body['renderers'].items() if v in allbody and ('Armor_05_'+name+'/') in body['paths'][k]]
 assert len(ks)==(16 if name=='Casting1' else 1)
 fit(parts(ks)[0]).save(out/('body-'+name+'.png'))
record['faceStatesChecked']=['Idle','Attack','Hit','Chanting']
record['extraBodies']=len(extra)
record['baseline']={'R':'Task026','S1':'original','S2':'Task026'}
record['mae']={}
for mode,(a,_),(b,_) in zip(['portrait','battle'],draft,final):
 record['mae'][mode]=ImageStat.Stat(ImageChops.difference(flat(a),flat(b)),alpha(b)).mean
(out/'verification.json').write_text(json.dumps(record,indent=2))
