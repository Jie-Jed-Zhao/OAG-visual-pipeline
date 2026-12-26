from task070_probe import *
def curve(a,b,c,d):
 result=[]
 for i in range(101):
  t=i/100;s=1-t
  result.append(tuple(s**3*x+3*s*s*t*y+3*s*t*t*z+t**3*w for x,y,z,w in zip(a,b,c,d)))
 return result
def design(k):
 j=bald.index(k);im=get(normal[j])[0].copy()
 # New dome at the original bald height. Join the accepted temples at y=480.
 left=curve((464.5,481),(454,388),(492,326),(581,326))
 right=curve((581,326),(663,326),(705,379),(704,481))
 inner=curve((704,481),(684,395),(690,377),(612,329))
 ss=5
 tile=Image.new('RGBA',(300*ss,170*ss))
 d=ImageDraw.Draw(tile)
 def pts(line):return [(round((x-430)*ss),round((y-320)*ss)) for x,y in line]
 if j==0:d.line(pts(left+right),(49,32,41,255),width=9,joint='curve')
 if j==1:d.polygon(pts(left+right),(255,243,222,255))
 if j==2:d.polygon(pts(right[13:]+inner),(255,241,224,204))
 im.paste((0,0,0,0),(0,0,1300,480))
 im.paste(tile.resize((300,170),Image.Resampling.LANCZOS).crop((0,0,300,160)),(430,320))
 # Ease the outer ear inward by three portrait pixels for native slot padding.
 im.paste(im.crop((436,480,484,615)).resize((45,135),Image.Resampling.LANCZOS),(439,480))
 im=im.resize((1024,1024),Image.Resampling.LANCZOS)
 im.putalpha(alpha(im).point(lambda x:0 if x<9 else x))
 box=rect0(geo(k));mask=alpha(im);mask.paste(0,box)
 print(k,box,im.getbbox(),mask.getbbox(),mask.getextrema())
 assert mask.getextrema()[1]<30
 out=Image.new('RGBA',im.size);out.paste(im.crop(box),box[:2]);return out
def portrait(f,b=0,sk=0,h=None,tiles={},job='Shield'):
 n=h or 5;info=layers(case('M',n,f,b,'N',sk,job));seq=info['layers']
 if not h:
  remove=set(keys(f'MH{n:02d}').values())
  seq=[(dict(zip(normal,bald)).get(k,k),t) for k,t in seq if k not in remove]
  assert not any(k in normal or k in remove for k,t in seq) and all((k,t) in seq for k,t in zip(bald,[None,'base','shade']))
 im=Image.new('RGBA',(1300,1300))
 for k,t in seq:
  tile=tiles[k].resize(im.size,Image.Resampling.LANCZOS) if k in tiles else cached(k)
  im.alpha_composite(tint(tile,t))
 return im
if __name__=='__main__':
 load6(pkg);tiles={k:design(k) for k in bald}
 cells=[(f'face {i} '+label,portrait(i,sk=sk,h=h,tiles=t).crop((300,210,830,740))) for i,sk in [(1,0),(2,1)] for label,h,t in [('MH05',5,{}),('068',None,{}),('070',None,tiles)]]
 panel(cells,340,340,3,work/'preview.png')
 if 'save' in sys.argv:
  (work/'native').mkdir()
  for k,im in tiles.items():im.save(work/'native'/idfile(k))
  mark('native artwork ready',list((work/'native').glob('*.png')),'plan.py')
