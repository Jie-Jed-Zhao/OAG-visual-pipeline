"""Read-only weapon study. No asset, equipment or class reference writes."""
from task076 import *
import inspect
EQ={k:v for k,v in a.inv['equipment'].items() if v['type']=='BaseWeapon'}
hist=j(Y/'poses.json')
suite=j('reports/task072/production-units.json')
def integer(b,p):return struct.unpack_from('<i',b,p)[0]
def array(k,p):
 n=integer(o(k).get_raw_data(),p);assert 0<=n<200
 return [a.pointer(k,p+4+12*h) for h in range(n)],p+4+12*n
def typeOf(k):
 s=o(k).parse_monobehaviour_head().m_Script
 assert o(k).assets_file.externals[s.m_FileID-1].path.endswith('globalgamemanagers.assets')
 return scripts[s.m_PathID]
def scan():
 global scripts
 a.candidate();a.load(P)
 gp=game/'globalgamemanagers.assets'
 assert digest(gp)==j('reports/task013/resources/sources.json')['globalgamemanagers.assets']
 scripts={i:u.read().m_ClassName for i,u in UnityPy.load(gp.read_bytes()).file.objects.items() if u.type.name=='MonoScript'}
 sets={};eq={};incoming={};known={}
 for k,d in EQ.items():
  assert typeOf(k)=='BaseWeapon' and o(k).peek_name()==d['name'] and a.pointer(k,d['offset'])==d['icon']
  b=o(k).get_raw_data();p=d['arrayOffset'];m,p=array(k,p);off,p=array(k,p)
  assert len(b)==p+12 and m==d['main'] and off==d['off']
  code=integer(b,p);req=[]
  for at,v,typ,name in d['links']:
   if typ!='ObjectRequirements':continue
   assert a.pointer(k,at)==v and typeOf(v)==typ
   x=o(v).get_raw_data();arr,end=array(v,32+((integer(x,28)+3)//4)*4);assert end==len(x)
   for q in arr:
    c=integer(o(q).get_raw_data(),-4)
    assert c==code
    req.append([at,v,q,typeOf(q),o(q).peek_name(),c])
  assert req
  sets.setdefault((tuple(m),tuple(off)),[]).append(k)
  eq[k]=dict(name=d['name'],icon=d['icon'],offset=d['arrayOffset'],main=m,off=off,code=code,requirement=req,rawSha=sha(b))
  for side,li in [('main',m),('off',off)]:
   for j0,part in enumerate(li):
    assert o(part).type.name=='Sprite'
    incoming.setdefault(part,[]).append([k,side,j0])
 kits=[dict(main=list(m),off=list(o0),items=v) for (m,o0),v in sets.items()]
 assert kits==suite['weaponKits'] or sorted(kits,key=str)==sorted(suite['weaponKits'],key=str)
 graph=[set(v) for v in sets.values()]
 for entries in incoming.values():
  connected={x[0] for x in entries}
  related=[g for g in graph if connected&g]
  graph=[g for g in graph if not connected&g]+[set.union(*related)]
 assert sorted(sorted(g) for g in graph)==sorted(suite['weaponRegression'])
 assert (len(eq),len(kits),len(incoming),len(graph))==(89,75,162,74)
 for key in incoming:known[key]=dict(name=o(key).peek_name(),uses=incoming[key],texture=a.sprites[key]['texture'],fingerprint=fp.get(key) or extraWeapon())
 defaults={};classes={};slots=set();missing={};refs={};flags=[];orders={}
 for i,u in old.items():
  ck=u['classID'];rt=u['root'];mgr=cons['managers'][rt];k=mgr['manager'];p=56
  assert typeOf(k)=='AppearanceManager' and a.pointer(k,0)==rt
  code=integer(o(ck).get_raw_data(),-152)
  allR=a.roots[rt]['ids'];poses={n:{} for n in u['poses']};seen=set()
  for side in ['main','off','base','shade']:
   groups,p=array(k,p);assert groups==mgr[side]
   if side in ('base','shade'):continue
   for slot in groups:
    assert typeOf(slot)=='WeaponAppaeranceUI'
    slots.add(slot);rs,_=array(slot,32);assert rs==cons['slots'][slot]
    if not rs:flags.append([i,slot,'empty'])
    for ix,r in enumerate(rs):
     if not r:flags.append([i,slot,'null',ix]);continue
     assert r in allR
     seen.add(r);v,path,sk,mats,order,col=a.rend[r];n=path.split('/')[1]
     assert n in poses and not sk
     renderer=o(r).read();assert renderer.m_SortingOrder==order
     assert v in u['defaults'] and renderer.m_Sprite.m_PathID==int(v.split(':')[1])
     assert [r,v,order,None,False] in hist[i][n]
     poses[n][r]=[side,ix,slot,v,order]
     orders.setdefault(v,set()).add((side,ix))
     defaults.setdefault(v,[]).append([i,n,slot,r,side,ix,order,path,mats])
  assert sorted(seen)==mgr['weapons']
  for r in allR:
   v,path,sk,_,order,_=a.rend[r]
   if v not in u['defaults'] or r in seen:continue
   n=path.split('/')[1];missing[r]=[i,n,v,path,order];assert [r,v,order,None,False] in hist[i][n]
  compatible=[];exceptions=[]
  for item,kit in eq.items():
   if kit['code']!=code:continue
   if all(len(kit[h])==len(cons['slots'][slot]) for h in ('main','off') for slot in mgr[h] if cons['slots'][slot]) and all(not kit[h] or mgr[h] for h in ('main','off')):compatible.append(item)
   else:exceptions.append(item)
  classes[i]=dict(id=ck,root=rt,code=code,manager=k,defaults=u['defaults'],poses=poses,matchingArrays=compatible,incompleteKitOrLayout=exceptions)
 assert slots==set(cons['slots']) and len(defaults)==13 and not set(defaults)&set(incoming)
 for slot,fields in cons['unboundWeaponUI'].items():
  assert typeOf(slot)=='WeaponAppaeranceUI' and array(slot,32)[0]==fields[-1]
 for v,uses in defaults.items():
  refs[v]=dict(name=o(v).peek_name(),roles=[list(q) for q in sorted(orders[v])],uses=uses,extra=[r for r,d in missing.items() if d[2]==v],units=sorted(set(x[0] for x in uses)),fingerprint=fp[v])
 print('roles',[(v,r['roles']) for v,r in refs.items()]);print('flags',flags,'missing',missing)
 put('weapons',dict(candidate=a.candidate()['identity'],items=eq,kits=kits,networks=sorted(sorted(g) for g in graph),equipmentSprites=known,defaultSprites=refs,classes=classes,slotCount=len(slots),outsideManager=cons['unboundWeaponUI'],notListed=missing,empty=flags,countsByCode=dict(collections.Counter(u['code'] for u in eq.values())),sharedParts={k:[x[0] for x in v] for k,v in incoming.items() if len(v)>1},interpretation='Class length-152 and BaseWeapon length-12 match WeaponRequirement final i32 and known default slot families. Correlation, not execution. Matching arrays are diagnostic only.'))
 print([(i,len(c['matchingArrays']),len(c['incompleteKitOrLayout'])) for i,c in classes.items() if i.endswith('M')])
if __name__=='__main__' and sys.argv[1]=='scan':scan()
# All replacements occur in a transient render table. Preserve the very same renderer,
# flip, transform, order, mesh scale and pivot projection. Use the new Sprite's own mesh.
def renderer():
 src=inspect.getsource(a.battle)
 assert src.count('im,s,m=get(v)')==1
 src=src.replace('def battle(u,pose,draft=False,helmet=True):','def render076(u,pose,replace,draft=False,helmet=True):')
 src=src.replace('im,s,m=get(v)','v=replace.get(k,v);im,s,m=get(v)').replace('return panel.crop(panel.getbbox()),log','return panel,log')
 src=src.replace('(1040,900)','(1840,1700)').replace('  raster(panel','  dst=[p+400+400j for p in dst]\n  raster(panel')
 exec(src,vars(a));return a.render076
examples=[
 ('A','长枪','07M 05F 08M 08F','S2:7274','S1:44050'),
 ('B','双匕','06M 14F 23M','S2:8905','S2:8910'),
 ('C','剑盾','13M 16F 19M 26F','S2:8965','S2:8969'),
 ('D','双手剑','18M 18F 22M','S2:8921','R:19816'),
 ('E','法杖','10F 17M 27F','S2:8960','R:18681'),
 ('F','弓','09M 20F 21M','S2:8892','R:18668')]
def examine():
 a.candidate();a.load(P);a.get.cache_clear();study=j(R/'weapons.json');render=renderer()
 table={};samples=[];pilots=[];allparts={}
 def row(i,first,second,contains='',heuristic=False):
  u=old[i];info=study['classes'][i];pose=next(n for n in hist[i] if contains in n)
  links=info['poses'][pose].copy()
  if heuristic:
   assert not links and 'AttackAlt' in pose
   for r,(owner,n,part,path,z) in study['notListed'].items():
    if i!=owner or pose!=n:continue
    (role,)=study['defaultSprites'][part]['roles']
    links[r]=[*role,None,part,z]
  assert links
  record={};panels=[];before=None
  for item in [None,first,second]:
   if item:
    assert item in info['matchingArrays']
    repl={r:EQ[item][side][idx] for r,(side,idx,slot,v,z) in links.items()}
   else:repl={}
   im,log=render(u,pose,repl);box=im.getbbox()
   assert min(box[:2])>0 and box[2]<im.width and box[3]<im.height
   seq=[[r,repl.get(r,v),z,col,sk] for r,v,z,col,sk in hist[i][pose]]
   assert log==seq
   if not item:
    before=im;compare,base=a.battle(u,pose)
    assert log==base and im.crop(box).size==compare.size
   else:assert diff(flat(before),flat(im))
   for r,v,z,col,sk in log:
    if r not in links:continue
    ii,sp,me=a.get(v);allparts[v]=dict(name=sp.m_Name,pivot=[sp.m_Pivot.x,sp.m_Pivot.y],ppu=sp.m_PixelsToUnits,rect=ii.size,vertices=len(me.m_Vertices),alphaBounds=ii.getbbox())
   record[item or 'default']=dict(replacements=repl,bounds=box,rawHash=sha(im.tobytes()),order=log)
   panels.append(im)
  bxs=[im.getbbox() for im in panels];crop=tuple((min if n<2 else max)(b[n] for b in bxs) for n in range(4))
  imgs=[v.crop(crop) for v in panels];key=i+'_'+pose
  raw=Image.new('RGB',(imgs[0].width*3,imgs[0].height))
  for n,img in enumerate(imgs):raw.paste(flat(img),(img.width*n,0))
  name='kit-'+i+('-'+contains if contains else '')
  raw.save(V/(name+'.png'))
  table[key]=dict(unit=i,pose=pose,heuristic=heuristic,links=links,crop=crop,columns=record,raw=name+'.png')
  names=[i+' 默认',EQ[first]['name'],EQ[second]['name']]
  return [(label,pad(v,350,289)) for label,v in zip(names,imgs)]
 for tag,zh,ids,first,second in examples:
  cells=[]
  for i in ids.split():
   entry=row(i,first,second);cells+=entry
   if i in ('08M','06M','26F','22M','27F','09M'):samples+=entry
  page('weapons-'+tag,'离线诊断   /   '+tag+'   '+zh,'序列化默认件   →   基础样本   →   异形或华丽样本。按挂点数组代入，逐行锁定角色与尺度。未确认实机选装。',cells,3,350,289)
  print(tag,flush=True)
 for i,tag,pose in [('23M','B','HostileCasting'),('22M','D','DragonFury_Idle'),('09M','F','Attack'),('09M','F','AttackAlt')]:
  _,_,_,first,second=next(v for v in examples if v[0]==tag)
  entry=row(i,first,second,pose,'Alt' in pose);entry[0]=(i+' '+pose+('  假设' if 'Alt' in pose else ''),entry[0][1]);pilots+=entry
 page('weapons-alt','不同挂点   /   施法、龙怒、射击','首行仅主手。末行 AttackAlt 缺替换数组，按同名默认件推测。其余行有槽位证据。头部为静态诊断。',pilots,3,350,289)
 for n in [0,9]:page('weapons'+str(1+n//9),'武器诊断   /   '+('长枪、匕首与剑盾' if n==0 else '双手剑、法杖与弓'),'默认   /   基础样本   /   外观明显不同的装备样本。候选包离线装配，不代表实机装备、材料或稀有度。',samples[n:n+9],3,350,289)
 put('comparison',dict(candidate=study['candidate'],columns=['default','basic example','distinct example'],rows=table,geometry=allparts,renderer='075 battle, +400px integral margins then row union crop, replacement only at keyed renderers'))
if __name__=='__main__' and sys.argv[1]=='compare':examine()
def parts():
 # Color only the contribution of each assigned default segment in assembled frames.
 a.candidate();a.load(P);study=j(R/'weapons.json')
 src=inspect.getsource(a.battle).replace('def battle(u,pose,draft=False,helmet=True):','def contribution(u,pose,highlight,draft=False,helmet=True):')
 src=src.replace('  verts=[complex','  if v in highlight:\n   im=im.copy();im.paste(highlight[v],(0,0,*im.size));im.putalpha(channel(get(v)[0]))\n  verts=[complex')
 exec(src,vars(a))
 cells=[];details={};palette=['#55fbe3','#f53584','#ffba25','#bd6cff']
 for i in ['07M','06M','13M','18F','10F','09M','25M','23M']:
  u=old[i];pose=next(n for n in hist[i] if i!='23M' or 'HostileCasting' in n)
  slots=study['classes'][i]['poses'][pose]
  colors={v:palette[ix+(2 if hand=='off' else 0)] for hand,ix,_,v,z in slots.values()}
  im,log=a.battle(u,pose);overlay,_=a.contribution(u,pose,colors)
  parts={}
  for v,color in colors.items():
   changed,_=a.contribution(u,pose,{v:color})
   delta=ImageChops.difference(flat(im),flat(changed)).convert('L')
   parts[v]=dict(color=color,region=delta.getbbox(),visiblePixels=sum(delta.histogram()[1:]))
  details[i]=dict(pose=pose,parts=parts)
  cells.extend([(i+' 默认',pad(im,284,244)),(i+' 分件诊断',pad(overlay,284,244))])
 page('segments','默认武器   /   分件定位','右格临时着色。主手 0 青、1 粉，副手 0 黄、1 紫。握把常被手掌盖住。无资产写入。',cells,4,284,244)
 put('segments',details)
if __name__=='__main__' and sys.argv[1]=='parts':parts()
