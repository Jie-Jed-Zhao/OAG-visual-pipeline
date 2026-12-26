from task067_base import *
def panel(cells,w,h,cols,path,bg='#26df9d'):
 im=Image.new('RGB',((w+4)*cols,(h+24)*math.ceil(len(cells)/cols)),'#152234');d=ImageDraw.Draw(im)
 for j,(label,tile) in enumerate(cells):
  x=j%cols*(w+4);y=j//cols*(h+24)
  d.text((x+4,y),label,'white',ImageFont.truetype('msyh.ttc',15))
  t=Image.new('RGB',tile.size,bg);t.paste(tile,mask=alpha(tile))
  im.paste(t.resize((w,h),Image.Resampling.LANCZOS),(x,y+22))
 im.save(path)
if __name__=='__main__':
 work=study;logdir=reports
 manifest=read('reports/task066/review-manifest.json');assert manifest['identity']==identity
 cases={next(k for k in v['slots'] if k[1]=='H'):v for c,v in manifest['cases'].items() if c.startswith(('07M','07F'))}
 assert len(cases)==56
 imgs={}
 for n,v in cases.items():
  assert digest(clean/v['full'])==v['sha256']
  imgs[n]=Image.open(clean/v['full']).crop((300,185,820,705))
 panel([(n,imgs[n].crop((96,194,450,436))) for n in cases],177,121,8,work/'screen.png')
 for j in range(3):panel([(n,imgs[n]) for n in names[j*3:j*3+3]],520,520,3,work/f's{j}.png')
 load6(pkg);geo0={}
 for n in names:
  k=keys(n)['F'];g=geo(k);geo0[n]=g
  print(n,keys(n),g['size'],g['texture'],rect0(g),g['bbox'],[v for v in inventory if k in keys(v).values()])
  assert pic67(n).crop((300,185,820,705)).tobytes()==imgs[n].tobytes()
 put(logdir/'screen.json',dict(parent=F,inputs={n:v['id'] for n,v in cases.items()},targets=geo0))
 mark('56 screened; nine inputs match',[logdir/'screen.json',*work.glob('s*.png')],'art.py')
