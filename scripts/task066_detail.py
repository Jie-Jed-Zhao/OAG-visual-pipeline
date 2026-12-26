from task066_review import *
groups={'jaw':(['07B-01','07B-02','07B-04','07B-05','07B-13','07B-14','07B-15','09B-08'],(460,508,780,828)),
'temple':(['07M2-06','07M2-11','07M2-09','07M1-06','07F1-11','07F2-11','07F2-12','07F2-13'],(377,320,753,696)),
'profile':(['12-01','12-02','12-03','12-04','09C-04','09C-06','09C-10','09C-12'],(422,350,802,730))}
if __name__=='__main__':
 for tag,(codes,box1) in groups.items():
  w=box1[2]-box1[0];p=Image.new('RGB',((w+4)*4,(w+27)*2),'#152335');d=ImageDraw.Draw(p)
  for i,code in enumerate(codes):
   v=read(report/(code.split('-')[0]+'.json'))['cases'][int(code[-2:])-1]
   assert v['id']==code and digest(clean/v['full'])==v['sha256']
   x,y=i%4*(w+4),i//4*(w+27);tile=Image.open(clean/v['full']).crop(box1)
   d.text((x,y),code+'   '+label(v['parameters']),'white',ImageFont.load_default(size=17))
   p.paste(mint,(x,y+23,x+w,y+23+w));p.paste(tile,(x,y+23),alpha(tile))
  p.save(diag/(tag+'.png'))
 put(report/'detail.json',dict(identity=identity,source=groups,scale=1,background=mint,files=hashes([diag/(n+'.png') for n in groups])))
