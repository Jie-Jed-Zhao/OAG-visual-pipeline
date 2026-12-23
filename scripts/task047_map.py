from task047_base import *
switch(cp)
for t,ns in [('F',[4,9,11]),('H',[2,5,7,21,34,35,44]),('B',[7,8])]:
 for i in ns:
  a=trees[rootid(t,i)]
  print(t,i,ids('M',t,i),ids('F',t,i),a.keys() if i==4 else '',[(k,o(u).read().m_SortingOrder,get(k)[0].size) for u,k in a['renderers'].items() if k])
  for g in 'MF':
   for k in ids(g,t,i):
    if not k:continue
    im=get(k)[0];r=records[k];tex=o(k[:3]+str(r['texture'])).read()
    print(k,r['atlas'],r['texture'],tex.m_Width,tex.m_Height,im.width,r['name']) if t=='F' or i==44 else None
  textures.clear()
print(rows['S2:11439'])
