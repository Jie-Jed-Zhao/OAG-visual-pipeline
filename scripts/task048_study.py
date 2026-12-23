from task048_base import *
def grid(cells,w,h,cols,path):
 sheet=Image.new('RGB',((w+6)*cols,((len(cells)+cols-1)//cols)*(h+30)),'#152238')
 for j,(title,a,bg) in enumerate(cells):
  x=j%cols*(w+6);y=j//cols*(h+30)
  ImageDraw.Draw(sheet).text((x+3,y+2),title,'#ffda94',ImageFont.load_default(size=16))
  canvas=Image.new('RGB',(w,h),bg)
  a=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS)
  canvas.paste(a,((w-a.width)//2,(h-a.height)//2),a if a.mode=='RGBA' else None)
  sheet.paste(canvas,(x,y+25))
 sheet.save(path)
if __name__=='__main__':
 grid([(p.name,Image.open(p),'#152238') for p in sorted((v/'review').glob('*.png'))],445,365,3,out/'prior.png')
 cells=[];info={}
 for label,path in [('A',game),('CP',cp),('047',parent)]:
  load(path);style(-1)
  for i in [7,8]:
   k=ids('M','B',i)[0]
   im=still('Shield',23,1,i)
   cells.append((label+str(i),im.crop((431,470,758,751)),'#00ff70'))
   info[label+str(i)]=[hashlib.sha256(alpha(get(k)[0]).tobytes()).hexdigest(),records[k]]
  if label=='047':
   for i in (7,8):
    a=cached(ids('M','B',i)[0]);base=cached('S1:1796')
    m=Image.new('RGBA',a.size,'#00ff70');m.paste('#df9680',(0,0,*a.size),alpha(base));m.alpha_composite(a)
    cells.append(('mask '+str(i),m.crop((431,470,758,751)),'black'))
 grid(cells,385,332,2,out/'seam.png');dump(out/'seam.json',info)
 print([x[0][:10] for x in info.values()])
 for n in names[:5]:
  print(n,[(k,read(v/'build.json')['slots'][k]['slot']) for k in mapping[n]])
