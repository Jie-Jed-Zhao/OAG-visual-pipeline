"""Pair by native order with the changed arm separated. Exact indices in report."""
import task044_base as a
if __name__=='__main__':
 a.start()
 from task044_base import *
 surv=read(out/'survey.json');p=surv['poses']
 left=[v for u,v,*_ in p['Idle'] if u not in mgr['weapons']]
 right=[v for u,v,*_ in p['Casting1'] if u not in mgr['weapons']]
 assert len(left)==len(right)==25
 print(list(zip(left,right)))
 report=[]
 for x,y in zip(left[:20],right[:20]):
  im=get(x)[0];t=get(y)[0]
  row=dict(pair=[x,y],sizes=[im.size,t.size],tint=x in protected)
  if im.size==t.size:
   row['mae']=round(sum(ImageStat.Stat(ImageChops.difference(im.convert('RGBa'),t.convert('RGBa'))).mean)/4,3)
   row['iou']=round(sum(ImageChops.darker(alpha(im),alpha(t)).tobytes())/sum(ImageChops.lighter(alpha(im),alpha(t)).tobytes()),4)
  report.append(row)
 print([(row['pair'],row.get('mae'),row.get('iou')) for row in report])
 dump(out/'pairs.json',dict(first20=report,idleTail=left[20:],castingTail=right[20:]))
