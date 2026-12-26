from task070_base import *
def consumers():
 hits=collections.defaultdict(list);expected=normal+bald
 q=src('059_consumers')
 exec(q[q.index('for index,f'):q.index('extra=')].replace('k in keys','k in expected').replace('S2','S1').replace('sharedassets2','sharedassets1'),dict(globals(),hits=hits,expected=expected))
 return hits
def fp70(k):
 im=get(k)[0];return [pixels[k],sha66(alpha(im).tobytes())]
def head(ls):
 im=Image.new('RGBA',(1300,1300));layers(case('M',23,1))
 for k,t in zip([ls[1],ls[2],ls[0]],['base','shade',None]):im.alpha_composite(tint(cached(k),t))
 return im
if __name__=='__main__':
 data={};cells=[]
 for tag,path in [('A',game),('068',pkg)]:
  load6(path);data[tag]={k:fp70(k) for k in normal+bald}
  for name,ls in [('normal',normal),('bald',bald)]:
   cells.append((tag+' '+name,head(ls).crop((320,210,820,710))))
 panel(cells,380,380,2,work/'heads.png','#558088')
 hits=consumers()
 for k in normal+bald:
  g=geo(k);print(k,o(k).read().m_Name,g['size'],g['texture'],g['atlas'],rect0(g),g['bbox'],len(g['vertices']),data['A'][k]==data['068'][k],len(hits[k]),hits[k][:2])
 print(layers(case('M',23,1))['layers']);print(rows['S2:7526'])
 print([k for k in bald if k in read(old/'audit.json')['fingerprints']])
 put(reports/'probe.json',dict(fingerprints=data,consumers=hits,geo={k:geo(k) for k in bald+normal}))
 mark('inspected',[reports/'probe.json',work/'heads.png'],'plan.py')
