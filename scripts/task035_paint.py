from task035_fast import *
import task035_art as art
import task030_paint as paint
def save(k,im):
 assert im.getbbox(),k
 im.save(out/('paint-'+idfile(k)))
def produce():
 protected=set()
 for t,i in [('F',1),('F',6),('H',23),('H',3),('B',1)]:
  protected.update(trees[rootid(t,i)]['renderers'].values())
 roles={};painted=set()
 for tag,i,ks in entries():
  g,t=tag
  if t=='F':
   for k,tile in zip(ks,art.face(g,i)):
    if k:save(k,tile)
  elif t=='H':
   for j,k in enumerate(ks):
    if not k:continue
    im=get(k)[0].copy()
    if j in (0,2):im.putalpha(alpha(im).point(lambda x:round(x*(.36 if j==2 else .5))))
    else:im=art.hair(im,g+str(i),j>2)
    if j==2:
     coverage=alpha(get(ks[1])[0])
     if ks[-1]:
      dx,dy=shifts.get(k,(0,0))
      coverage=ImageChops.lighter(coverage,ImageChops.offset(alpha(get(ks[-1])[0]),-dx,-dy))
     im.putalpha(ImageChops.multiply(alpha(im),coverage))
    save(k,im)
  else:save(ks[0],art.hair(get(ks[0])[0],'B'+str(i)))
  for rk,k in trees[rootid(t,i)]['renderers'].items():
   if not k:continue
   z=o(rk).read().m_SortingOrder;im=get(k)[0]
   color=None
   if t=='H':
    if z in [110,100]:color='shade'
    elif z in [131,120,0] or k=='S2:2335':color='hair'
    elif k=='S2:1144':color=None
   elif t=='B':color='hair'
   elif k in ['S2:2364','S2:968','S2:2409','S2:2412','S2:1001','S2:2502','S2:2328'] or k in ['S2:2478','S2:1105','S2:2322','S2:2518','S2:1051','S2:1129','S2:2431','S2:2482','S2:2367']:color='eye'
   roles[rk]=color
   if k in protected or k in painted:continue
   if color=='hair':
    tile=paint.hairpaint(im)
   elif t=='F' and color=='eye':tile=paint.face(im,'2364')
   else:continue
   save(k,tile);painted.add(k)
 (out/'roles.json').write_text(json.dumps(roles,indent=2))
 (out/'dynamic.json').write_text(json.dumps(sorted(painted)))
 print('dynamic',len(painted))
if __name__=='__main__':
 use(cp)
 if '--view' not in sys.argv:produce()
 palette()
 original=layer
 @lru_cache(None)
 def look(k):
  path=out/('paint-'+idfile(k))
  if not path.exists():return original(k)
  tile=Image.open(path)
  if k in shifts:tile=ImageChops.offset(tile,*shifts[k])
  return tile if tile.width==1300 else tile.resize((1300,1300),Image.Resampling.LANCZOS)
 import task035_fast
 task035_fast.layer=look
 proofsheet('draft')
