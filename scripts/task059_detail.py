from task059_review import *
cl={s['identity']['path_id']:s['class_name'] for s in read('reports/task006/d8db201baf524edc8fec83ed2f5c16cd/monoscripts.json')}
def extra():
 data=read(rep/'consumers.json');hits=data['alignedCandidates'];rows0={}
 for k,items in hits.items():
  for x,t,p in items:
   if t!='MonoBehaviour' or data['expected'].get(k)==x or p==0:continue
   ob=o(x);c=cl.get(ob.parse_monobehaviour_head().m_Script.m_PathID)
   if c in ('Hair','HairDatabase'):continue
   rows0.setdefault(k,{})[x]=[c,ob.peek_name(),p]
 print(rows0)
 bind(rep/'indirect.json',dict(candidate=F,parent=P,extraAligned=rows0))
if __name__=='__main__':
 cells=[];stats={}
 for folder,label in [(parent/'package','058 r3'),(dest,'059')]:
  init(folder)
  if label=='058 r3':extra()
  for n,x,y in [('FH41',315,270),('MH46',340,283),('MH37',345,294)]:
   im=portrait(n,(67,58,80)).crop((x,y,x+320,y+320))
   cells.append((n+'    '+label,im))
   stats.setdefault(n,[]).append(hashlib.sha256(bytes(int(r>210 and g>160 and b<230 and r>b+22 and a0>240) for r,g,b,a0 in im.get_flattened_data())).hexdigest())
 plate('09','侧面分缝  /  深色放大','上排为 058 r3，下排为 059     ·     留意左侧发束间的肤色',cells,3,420,420)
 print(stats)

