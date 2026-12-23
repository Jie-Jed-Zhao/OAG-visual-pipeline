from task047_render import *
assert shifts
cells=[];links={};base={}
for stage,p in [('CP014',cp),('047',pkg)]:
 switch(p);cached.cache_clear()
 for j,c in enumerate([('Rogue',5,1,0),('Shield',23,7,4),('Archer',5,4,3),('Shield',7,9,9)]):
  style(j);im=still(*c);q,log=unit(*c,'Idle')
  if p==cp:base[j]=(im,q);links[j]=log
  else:
   assert links[j]==log and diff(q,base[j][1])
   assert bool(diff(im,base[j][0]))==(j!=0)
   orig=colors['hair'];colors['hair']=(23,203,123,255)
   assert diff(unit(*c,'Idle')[0],q)
   colors['hair']=orig
   assert not diff(unit(*c,'Idle')[0],q)
  cells.append((stage+' '+label(c),im.crop((316,224,816,724))))
  cells.append(('Idle',q.crop(q.getbbox())))
  textures.clear()
s=src('039_base');exec(s[s.index('def sheet'):s.index("if __name__",s.index('def sheet'))])
sheet('mixed','Offline   /   CP014 then 047    /   fallback H05 and prior beards',4,cells,272,272)
dump(out/'mixed.json',dict(candidate=D,links=links,image=digest(out/'mixed.png')))
