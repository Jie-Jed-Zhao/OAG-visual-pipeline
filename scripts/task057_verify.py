from task057_base import *
def area(im):return round(ImageStat.Stat(im).sum[0]/255)
def binary(im):return im.point(lambda x:255 if x>=128 else 0)
def visible(n,a):
 rear=alpha(a[3]);front=alpha(a[1])
 for k,z in seq(n)[1:-2]:
  if k:rear=ImageChops.multiply(rear,ImageOps.invert(alpha(a[0] if k==spec(n)[0][0] else cached(k))))
 rear=ImageChops.multiply(rear,ImageOps.invert(front))
 return ImageChops.add(rear,front),front,rear
def inspect_shape(im):
 from PIL import ImageDraw
 tmp=binary(im).crop(im.getbbox())
 tmp=ImageOps.expand(tmp,3)
 ImageDraw.floodfill(tmp,(0,0),128)
 holes=tmp.histogram()[0]
 box=tmp.point(lambda v:255 if v==255 else 0).getbbox()
 y=box[1];x=next(x for x in range(box[0],box[2]) if tmp.getpixel((x,y))==255)
 ImageDraw.floodfill(tmp,(x,y),128)
 return dict(孔像素=holes,首块之外=tmp.histogram()[255])
def fit(k,im):
 original,s,m=get(k)
 vs=[(x*s.m_PixelsToUnits+original.width*s.m_Pivot.x,y*s.m_PixelsToUnits+original.height*s.m_Pivot.y) for x,y,z in m.m_Vertices]
 mesh=Image.new('L',original.size)
 for group in m.get_triangles():
  for tri in group:ImageDraw.Draw(mesh).polygon([vs[i] for i in tri],255)
 mesh=ImageOps.flip(mesh)
 t=alpha(im).resize(mesh.size,Image.Resampling.LANCZOS)
 atlas=s.m_SpriteAtlas.deref_parse_as_object()
 r=dict(atlas.m_RenderDataMap)[s.m_RenderDataKey].textureRect
 x,y=records[k]['translation']
 rect=Image.new('L',mesh.size)
 rect.paste(255,tuple(round(v) for v in (r.x-x,r.y-y,r.x+r.width-x,r.y+r.height-y)))
 return dict(id=k,atlas=records[k]['atlas'],bbox=t.getbbox(),outsideMesh=area(ImageChops.subtract(binary(t),mesh)),outsideRect=area(ImageChops.subtract(binary(t),ImageOps.flip(rect))))
if __name__=='__main__':
 init();result={}
 for n in ns:
  for c in 'ABCDE':
   key=n+'-'+c
   manifest=read(out/(key+'.json'))
   for path,h in manifest['files'].items():
    p=out/path;assert digest(p)==h
    with Image.open(p) as im:im.load();assert im.size==(1300,1300)
   a=[Image.open(out/'layers'/f'{key}-{i}.png') for i in range(4)]
   if c=='A':control=a
   if c=='B':assert all(alpha(l).tobytes()==alpha(r).tobytes() for l,r in zip(control,a))
   v,f,r=visible(n,a)
   scalp=alpha(cached('S1:1796'))
   # strip across center of upper scalp
   exposed=area(ImageChops.subtract(scalp,f).crop((523,353,621,392)))
   fit0=[fit(k,t) for k,t in zip(filter(None,spec(n)[0]),a)]
   tests=[inspect_shape(x) for x in [f,alpha(a[3])]]
   gl=area(ImageChops.subtract(alpha(a[2]),ImageChops.lighter(f,alpha(a[3]))))
   iris={i:area(ImageChops.multiply(f,alpha(cached(ids('M','F',i)[2])))) for i in [1,7,13,14]}
   storepng(out/'masks'/(key+'.png'),v)
   result[key]=dict(总面积=area(v),前发=area(f),可见后发=area(r),顶部=binary(v).getbbox()[1],横截发量={y:area(v.crop((0,y,1300,y+1))) for y in (450,550,650)},头顶露肤=exposed,游离反光=gl,拓扑=tests,虹膜重叠=iris,适配=fit0,**manifest)
   print(key,area(v),area(r),exposed,gl,[list(x.values()) for x in tests],iris,[(q['outsideMesh'],q['outsideRect']) for q in fit0],flush=True)
   textures.clear()
 bind(rep/'experiment.json',dict(对照=D,材质='056 C',色值=tints,数据=result))
 log('文件、头皮、反光、拓扑与网格已测，详见 experiment.json。下一步目检。')
