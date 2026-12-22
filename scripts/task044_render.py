import task044_base as a
def init():
 a.start()
 globals().update({k:v for k,v in vars(a).items() if not k.startswith('_')})
 global cases
 cases=samples+sorted([v for _,v in roster(files,'111') if v['recruited'] and v['CharacterClass']=='S1:44428'],key=lambda v:v['Hair'],reverse=True)
 for h in [34,32,4,15,26]:
  for u,v in trees[rootid('H',h)]['renderers'].items():
   z=o(u).read().m_SortingOrder
   if u not in roles:roles[u]='hair' if z in (0,120,131) else 'shade' if z in (100,110) else None
 q=src('043_render');exec(q[q.index(' items.sort'):q.index(' return panel,log')].replace(' items.sort','def draw(items,mount,am,ab,images):\n items.sort')+' return panel,log\n',globals())
def style(s):
 b=o('R:18774').get_raw_data();key=s['SkinColor'].encode()
 p=b.index(struct.pack('<i',len(key))+key)+4
 p=(p+len(key)+3)//4*4
 colors.update(base=rgb(struct.unpack_from('<4f',b,p)),shade=rgb(struct.unpack_from('<4f',b,p+16)),hair=rgb(s['HairColor']),eye=rgb(s['EyeColor']))
 return int(s['Hair'][3:])-7486,int(s['Face'][3:])-7467
def still(s,images=None):
 h,f=style(s);layers=parts('F',h,f);c=mage['F']
 return static(layers[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+layers[4:],images)
def unit(s,p,images=None,staff=True):
 h,f=style(s);mount=world(tr(o(mgr['hair']).read()));assert mount==world(tr(o(mgr['face']).read()))
 items=[(u,v) for u,v in tree['renderers'].items() if v and ('/Head_Template/' in tree['paths'][u] or '/Armor_03_'+p+'/' in tree['paths'][u]) and (staff or u not in mgr['weapons'])]
 items.extend((u,v) for u,v in trees[rootid('H',h)]['renderers'].items() if v)
 for u,v in trees[rootid('F',f)]['renderers'].items():
  t=tr(o(u).read().m_GameObject.deref_parse_as_object())
  if t.m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name==poses[p]:items.append((u,v))
 return draw(items,mount,mgr,tree,images)
def preview(label,images=None):
 im=Image.new('RGB',(1560,1100),'#36475b');logs={}
 for j,s in enumerate(samples):
  im.paste(flat(still(s,images)).resize((550,550)),(0,550*j))
  for i,p in enumerate(poses):
   u,l=unit(s,p,images);logs[str(j)+p]=l
   v=flat(u.crop(u.getbbox()));v.thumbnail((327,270));im.paste(v,(552+i%3*334,j*550+i//3*274))
 im.save(out/(label+'.png'));dump(out/(label+'.json'),logs)
if __name__=='__main__':
 init();switch(cp)
 print([(style(s),colors.copy()) for s in cases])
 preview('before')
 im=Image.new('RGB',(1200,660),'#38485f')
 for k,x,y in [(2074,0,0),(2350,365,0),(4590,760,0),(4569,0,346),(1606,125,346),(2323,241,346),(2149,377,346),(1795,492,346),(4383,568,346),(2279,666,346),(2426,769,346),(4746,860,346),(4685,950,346),(1707,1050,346)]:
  v=get('R:'+str(k))[0];im.paste(v,(x,y),v);d=ImageDraw.Draw(im)
  for w in range(0,v.width,25):d.text((x+w,y),str(w))
  for w in range(25,v.height,25):d.text((x,y+w),str(w))
  d.text((x,y+v.height+5),str(k))
 im.save(out/'coords.png')
