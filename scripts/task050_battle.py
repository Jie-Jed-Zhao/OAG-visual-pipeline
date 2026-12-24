from task050_review import *
s=src('047_render')
exec(s[s.index('def unit'):s.index('@lru_cache')].replace("if t=='F' and tr","if t=='F' and i==8 and r.m_GameObject.deref_parse_as_object().m_Name!=state:continue\n   if t=='F' and i!=8 and tr"))
verify(pkg,D)
logs={};cells=[];frames=out/'combat';frames.mkdir(exist_ok=True)
for stage,path in [('CP015',parent),('050',pkg)]:
 load(path);style(-1)
 for n in faces:
  i=int(n[2:])
  for u,k in dynamic('F',i).items():
   if k and 'eyecolo' in o(k).read().m_Name.lower():roles[u]='eye'
  if path==pkg:cells.append((n+'  /  050',still(*sample(n)).crop((429,371,766,708)),bg))
  for pose in ['Idle','Attack']:
   key=n+pose
   im,log=unit(*sample(n),pose);sig=hashlib.sha256(im.tobytes()).hexdigest()
   if path==parent:logs[key]=[sig,log]
   else:
    assert logs[key]==[sig,log]
    x,y,r,b=im.getbbox();cx=(x+r)//2
    crop=im.crop((cx-295,max(0,y-10),cx+295,y+480))
    crop.save(frames/(key+'.png'));cells.append((n+'  /  '+pose,crop,bg))
  textures.clear();print(stage,n,flush=True)
 if path==parent:
  if not (out/'poses.json').exists():dump(out/'poses.json',logs)
  assert logs==read(out/'poses.json')
  resume('战斗回读中','CP015 24 帧摘要 poses.json，待 r1 对比。','未完成时运行 scripts/task050_battle.py')
plate('C',cells,262,222,6)
dump(out/'battle.json',dict(candidate=D,poses=digest(out/'poses.json'),image=digest(review/'C.png')))
resume('战斗回读完成','24 对待机、攻击像素与装配相同，review/C.png。','核验 static.json、audit.json 和图像，运行 scripts/checkpoint015_verify.py，完成报告')
