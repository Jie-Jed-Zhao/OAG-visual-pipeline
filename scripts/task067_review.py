from task067_audit import *
from task067_screen import panel
def measurements(im,n):
 a=alpha(im);d={}
 for label,bb in [('ear',(425,450,510,625)),('temple',(680,420,746,520))]:
  binary=a.crop(bb).point(lambda v:255 if v<128 else 0)
  closed=[]
  while binary.getbbox():
   y=binary.getbbox()[1];x=next(i for i in range(binary.width) if binary.getpixel((i,y)))
   ImageDraw.floodfill(binary,(x,y),128)
   region=binary.point(lambda v:255 if v==128 else 0);r=region.getbbox()
   if r[0] and r[1] and r[2]<binary.width and r[3]<binary.height:
    closed.append([region.histogram()[255],[u+bb[j%2] for j,u in enumerate(r)]])
   binary.paste(0,mask=region)
  d[label]=closed
 for label,roi in [('upper',(449,484,466,496)),('rear',(475,575,498,594)),('far',(689,430,729,486))]:
  d[label]=sum(a.crop(roi).histogram()[:128])
 if n in ('MH14','MH38','MH05','FH05'):
  gaps=[]
  for y in range(430,485):
   row=[a.getpixel((x,y))>=128 for x in range(680,750)]
   if False in row and True in row[row.index(False):]:gaps.append(y)
  d['farSeparated']=gaps
 if n in ('FH06','MH06'):
  v=read('reports/task066/ear.json')['cases']['07'+n[0]+'1-06']['regions']
  d['insideOldBox']=sum(a.crop(next(x['box'] for x in v if x['closed'])).histogram()[:128])
 return d
def run():
 verify(target,candidate)
 data={};poses={};images={}
 for tag,p in [('065',pkg),('067',target)]:
  load6(p);data[tag]={}
  for n in names+['MH02','FH36','FH01','MH07','MH24','MH18']:
   im=pic67(n);data[tag][n]=measurements(im,n)
   images[tag,n]=im.crop((280,180,840,740))
   if tag=='067' and n in names:
    poses[n]=pic67(n,'N',0,'Archer' if n[0]=='M' else 'Mage',f=7 if n[0]=='M' else 1).crop((170,100,1070,1000))
  print(tag,[(k,sum(z[0] for z in d['ear']),len(d.get('farSeparated',[]))) for k,d in data[tag].items()],flush=True)
 for n in ['MH02','FH36','FH01','MH07','MH24','MH18']:
  assert images['065',n].tobytes()==images['067',n].tobytes()
 def pair(nlist,box=None):
  return [(n+'   /   '+tag,images[tag,n].crop(box) if box else images[tag,n]) for n in nlist for tag in ('065','067')]
 panel(pair(names+['MH02']),320,320,4,review/'01.png','#50617a')
 panel(pair(['MH01','MH05','MH06','MH08','MH14','FH05','FH06','FH07'],(104,228,290,414)),296,296,4,review/'02.png')
 cells=pair(['MH14','MH38','MH05','FH05'],(312,175,496,359))+pair(['FH06','FH07'],(85,274,309,498))
 panel(cells,312,312,4,review/'03.png')
 panel(pair(['MH01','MH02']),472,472,2,review/'04.png','#52647b')
 panel([(n+'   067   /   '+('Archer' if n[0]=='M' else 'Mage'),poses[n]) for n in names],360,360,3,review/'05.png','#52647b')
 panel([(n+'   /   067',images['067',n]) for n in ['MH02','FH36','FH01','MH07','MH24','MH18']],350,350,3,review/'06.png')
 put(logdir/'review.json',dict(parent=F,candidate=candidate,measurements=data,files=hashes(list(review.glob('*.png')))))
 mark('comparisons',[logdir/'review.json',*review.glob('*.png')],'test.py','pending regression and final check')
if __name__=='__main__':run()
