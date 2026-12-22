"""Serialized transforms, no player, no animation sampling."""
import task043_base as a
def init(run):
 a.setup(run)
 globals().update({k:v for k,v in vars(a).items() if not k.startswith('_') and k!='init'})
 global roles,bow
 roles=read('artifacts/task035/roles.json')
 cb=src('035_base');exec(cb[cb.index('def ref('):cb.index("if __name__",cb.index('def ref('))],globals())
 b=o(role['weapon']).get_raw_data()
 assert struct.unpack_from('<iiqiq',b,448)==(2,0,1609,0,1542)
 bow={'R:2971':'S2:1609','R:2884':'S2:1542'}
 assert (role['Hair'],role['Face'],role['Beard'])==(ref('H',29),ref('F',2),ref('B',9))
 setcolors()
def setcolors():
 b=o('R:18774').get_raw_data()
 p=b.index(role['SkinColor'].encode());p=(p+len(role['SkinColor'])+3)//4*4
 colors.update(base=rgb(struct.unpack_from('<4f',b,p)),shade=rgb(struct.unpack_from('<4f',b,p+16)),hair=rgb(role['HairColor']),eye=rgb(role['EyeColor']))
def still(h=29,f=2,b=9,images=None):
 layers=parts('M',h,f,b);c=arch['M']
 return static(layers[:1]+[(c[2],'base'),(c[3],'shade'),(c[0],None)]+layers[2:],images)
def unit(pose='Idle',h=29,f=2,b=9,images=None):
 mount=world(tr(o(am['hair']).read()));assert mount==world(tr(o(am['face']).read()))
 state={'AttackAlt':'Attack','Casting1':'Chanting','Hostile_Casting':'Chanting'}.get(pose,pose)
 path='Archer_Armor_01_Male'+('' if pose=='Idle' else '_'+pose)
 items=[]
 for k,v in ab['renderers'].items():
  if '/Head_Template/' in ab['paths'][k] or ab['paths'][k].startswith('WholeBody/'+path+'/'):
   items.append((k,bow.get(v,v)))
 for t,i in [('H',h),('B',b),('F',f)]:
  if not i:continue
  tree=trees[rootid(t,i)]
  for k,v in tree['renderers'].items():
   if not v:continue
   if t=='F':
    trans=tr(o(k).read().m_GameObject.deref_parse_as_object())
    if trans.m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name!=state:continue
   items.append((k,v))
 items.sort(key=lambda item:o(item[0]).read().m_SortingOrder)
 panel=Image.new('RGBA',(720*S,600*S));log=[]
 for k,v in items:
  r=o(k).read();go=r.m_GameObject.deref_parse_as_object();x,y,z=projected(tr(go))
  if k.startswith('S2'):x,z=combine(mount,(x,z));y*=mount[0]
  color='base' if k in am['base'] else 'shade' if k in am['shade'] else roles.get(k)
  im,s,m=get(v)
  if images and v in images:im=images[v]
  verts=[complex(i,j) for i,j,_ in m.m_Vertices]
  if not verts:continue
  dst=skin(k,go,s,m) if k in ab['skinned'] else [screen(x*(-p.real if r.m_FlipX else p.real)+y*(-p.imag if r.m_FlipY else p.imag)+z) for p in verts]
  assert all(0<p.real<panel.width and 0<p.imag<panel.height for p in dst)
  raster(panel,tint(im,color),[uv(s,p) for p in verts],dst,[tri for group in m.get_triangles() for tri in group])
  log.append([k,v,r.m_SortingOrder,color])
 return panel,log
poses=['Idle','Attack','Hit','Casting1','Hostile_Casting','AttackAlt']
def preview(tag,images=None):
 sheet=Image.new('RGB',(1200,900),'#394562')
 sheet.paste(flat(still(images=images)).resize((600,600)),(0,0))
 logs={}
 for i,p in enumerate(poses):
  im,logs[p]=unit(p,images=images)
  t=flat(im.crop(im.getbbox()));t.thumbnail((294,294))
  sheet.paste(t,([(600,0),(900,0),(600,300),(900,300),(0,600),(300,600)])[i])
 sheet.save(out/(tag+'.png'))
 dump(out/(tag+'.json'),logs)
if __name__=='__main__':
 init('r1');use(cp);preview('test')
