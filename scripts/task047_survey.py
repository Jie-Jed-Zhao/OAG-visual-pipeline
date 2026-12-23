from task047_base import *
switch(cp);palette()
for t,n in [('F',14),('H',47),('B',14)]:
 for i in range(1,n+1):
  row=rows[ref(t,i)]
  print(t,i,row.get('gender'),*[len(list(filter(None,row[g]))) for g in 'MF'],row['roots'])
for t,nums in [('F',[4,7,9,11]),('H',[2,7,21,34]),('B',[5,6,7,8])]:
 for i in nums:
  trr=trees[rootid(t,i)]
  print(t,i,[(v,o(u).read().m_SortingOrder,o(u).read().m_GameObject.deref_parse_as_object().m_Name.split('/')[-2:]) for u,v in trr['renderers'].items()][:6])
  if i==4:
   for k in ids('M',t,i):
    if k:print(k,get(k)[0].size,records[k])
for g in 'MF':
 cells=[(t,i) for t,ns in [('F',[1,2,4,7,9,11,12,13,14]),('H',[2,5,7,9,21,31,34,35,44]),('B',[5,6,7,8,10,11,12,13,14] if g=='M' else [])] for i in ns if any(ids(g,t,i))]
 sheet=Image.new('RGB',(6*212,((len(cells)+5)//6)*212),'#334155')
 from functools import lru_cache
 @lru_cache(28)
 def tile(k,c):return tint(get(k)[0],c).resize((1300,1300)).crop((306,194,854,742))
 for j,(t,i) in enumerate(cells):
  a=Image.new('RGBA',(548,548))
  for k,c in parts(g,i if t=='H' else (23 if g=='M' else 3),i if t=='F' else 1,i if t=='B' else 0):
   if k:a.alpha_composite(tile(k,c))
  a=a.resize((212,212));x=j%6*212;y=j//6*212
  sheet.paste(a,(x,y),a);ImageDraw.Draw(sheet).text((x,y),t+str(i),'yellow',ImageFont.load_default(size=17))
  if len(textures)>6:textures.clear()
 sheet.save(out/(g+'.png'))

