from task039_study import *
log=read(out/'review.json')
cells=[];points={}
for name,folder in [('036',parentpkg),('039',package)]:
 switch(folder)
 for g,i in faceset:
  key=g+str(i);m=log[name]['faces'][key]
  a=view(g,i,box=(445,410,730,690))
  d=ImageDraw.Draw(a)
  def center(rect):return ((rect[0]+rect[2])/2-445,(rect[1]+rect[3])/2-410)
  u,v=[center(r) for r in m['iris']]
  lip=center(m['lipInk']);nose=center(log[name]['anchors'][g]['nose'][0]);chin=center(log[name]['anchors'][g]['chin'])
  d.line((u,v),'#176b80',1)
  d.line((nose,lip,chin),'#b72752',1)
  for x,y in (u,v,lip,nose,chin):d.ellipse((x-2,y-2,x+2,y+2),fill='white',outline='#491c48')
  cells.append((name+' '+key+'   dy '+str(m['dy']),a))
  points[name+key]=dict(irisCenters=m['iris'],cornerProxies=[],browLid=m['browLidInk'])
  for x,y,r,b in m['opening']:
   crop=binary(layer(faceids(g,i)[1])).crop((x,y,r,b))
   for c in (0,r-x-1):
    rect=crop.crop((c,0,c+1,b-y)).getbbox()
    points[name+key]['cornerProxies'].append([x+c,y+(rect[1]+rect[3])/2])
  points[name+key]['irisCenters']=[[x+445,y+410] for x,y in (u,v)]
sheet('guide','Bounding-box centers   /   iris   +   nose shadow, lip ink, chin strip   /   diagnostic proxies only',5,cells,311,306)
(out/'points.json').write_text(json.dumps(points,indent=2))
