from task070_audit import *
def holes(im):
 mask=alpha(im).crop((410,300,750,695)).point(lambda x:255 if x<128 else 0)
 ImageDraw.floodfill(mask,(0,0),0)
 return mask.histogram()[255]
if __name__=='__main__':
 verify(target,candidate);load6(pkg)
 controls=[(1,5),(2,5),(7,23),(14,18)]
 before={(i,h):portrait(i,h=h) for i,h in controls}
 prior={i:portrait(i) for i in (1,2)}
 load6(target)
 for k in normal+bald:assert fp70(k)==read(work/'audit.json')['fingerprints'][k]
 for (i,h),im in before.items():assert im.tobytes()==portrait(i,h=h).tobytes()
 box=(285,180,845,740);new={i:portrait(i) for i in range(1,15)}
 cells=[]
 for i in (1,2):
  for label,im in [('068 MH05 (UI 22 inferred)',before[i,5]),('068 Bald',prior[i]),('070 Bald',new[i])]:
   cells.append((f'MF{i:02}    '+label,im.crop(box)))
 panel(cells,360,360,3,review/'01.png','#566881')
 cells=[(f'MF{i:02}   {tag}   Bald',im.crop((406,364,754,712))) for i in (1,2) for tag,im in [('068',prior[i]),('070',new[i])]]
 panel(cells,446,446,2,review/'02.png','#39c997')
 panel([(f'070    MF{i:02}   MB00',im.crop((350,270,800,720))) for i,im in new.items()],250,250,5,review/'03.png','#516078')
 beards=[5,9,11,12,13,14]
 panel([(f'070   MF07   MB{b:02}',portrait(7,b,sk).crop((310,271,880,841))) for b in beards for sk in (0,1)],285,285,4,review/'04.png','#5b7382')
 panel([(f'070   MF{i:02}   {job}',portrait(i,0,sk,job=job)) for i,job in [(2,'Shield'),(12,'Archer')] for sk in (0,1)],430,430,2,review/'05.png','#48586c')
 panel([(f'{tag}  MF{i:02}   MH{h:02}',im.crop(box)) for i,h in controls[2:] for tag,im in [('068',before[i,h]),('070',portrait(i,h=h))]],340,340,2,review/'06.png','#516078')
 gaps={i:holes(im) for i,im in new.items()};print(gaps)
 put(reports/'review.json',dict(candidate=candidate,parent=F,normalUnchanged=controls,faces=list(new),beards=beards,headInteriorAlphaBelow128=gaps,files=hashes(list(review.glob('*.png')))))
 mark('review',[reports/'review.json',*review.glob('*.png')],'test.py')
