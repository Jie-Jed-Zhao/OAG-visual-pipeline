from task065_base import *
import re, math
q=src('061_review');P=work
exec(q[q.index('def page('):q.index('def binary(')].replace('061    /','065    /').replace('#485e78','#24d49d'))
def scene(i,f=7,h=23,c=(234,240,255),tiles={},job='Shield'):
 palette();colors['hair']=tuple(c)+(255,)
 seq=parts('M',h,f,i)
 if job=='Archer':
  z=rows['S1:44426']['M'];seq=seq[:1]+[(z[2],'base'),(z[3],'shade'),(z[0],None)]+seq[2:]
 im=Image.new('RGBA',(1300,1300))
 for k,t in seq:
  if k:im.alpha_composite(tint(tiles[k].resize(im.size,Image.Resampling.LANCZOS) if k in tiles else cached(k),t))
 return im
def graph():
 graph={};refs={}
 for i in range(1,15):
  n=mb(i);r=ref('B',i);rt=rootid('B',i);s,=ids('M','B',i);(u,k),=dynamic('B',i).items()
  assert [s]==item(i)['static'] and [k]==item(i)['battle'] and rt==item(i)['root']
  def ptr(x):return struct.pack('<iq',0,int(x[3:]))
  raw=o(r).get_raw_data();assert ptr(rt) in raw and ptr(s) in raw
  go=o(rt).read();comp=go.m_Component[1].component.deref();rend=o(u).read()
  assert rend.m_Sprite.m_PathID==int(k[3:]) and not rend.m_Sprite.m_FileID
  graph[n]=dict(logical='MB'+str(i),row=r,root=rt,static=s,battle=k,renderer=u,sorting=rend.m_SortingOrder,tintRef=ptr(u) in comp.get_raw_data(),component='S2:'+str(comp.path_id),staticTint='hair',separateShadeGlow=[],uses=[j for j,row in rows.items() if s in row.get('M',[])+row.get('F',[]) or rt in row.get('roots',[])],trees=[j for j,t in trees.items() if k in t['renderers'].values()])
  if i in nums:
   for x in [rt,s,k,u]:refs[int(x[3:])]=[]
   print(n,graph[n]['tintRef'],graph[n]['trees'],roles.get(u))
 for idx,file in files.items():
  for fid in ([0] if idx=='S2' else [j+1 for j,x in enumerate(file.externals) if Path(x.path).name=='sharedassets2.assets']):
   pattern=re.compile(b'(?=('+b'|'.join(re.escape(struct.pack('<iq',fid,x)) for x in refs)+b'))')
   for pid,obj in file.objects.items():
    if obj.type.name not in ('MonoBehaviour','SpriteRenderer','AnimationClip','GameObject','MeshRenderer','SpriteAtlas','Material','Image'):continue
    for m in pattern.finditer(obj.get_raw_data()):
     if m.start()%4==0:refs[struct.unpack('<iq',m[1])[1]].append([idx+':'+str(pid),obj.type.name,m.start()])
 return dict(inventory=graph,refs=refs)
if __name__=='__main__':
 load6(pkg)
 page('source','064 / MF07','source assembly',[(mb(i),scene(i).crop((398,442,838,882))) for i in [9]+nums],4,350)
 m=graph();print(m['refs'])
 m.update(parent=F,order=parts('M',23,7,5),geometry={k:geo(k) for i in nums for k in item(i)['static']+item(i)['battle']})
 put(logdir/'map.json',m);mark('mapped',[logdir/'map.json',work/'source.png'],'art.py first')
