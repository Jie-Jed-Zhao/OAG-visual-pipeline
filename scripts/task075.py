"""075. Run from project root, stages in separate processes."""
import task073 as t
from task073 import *
from PIL import ImageOps
import time,datetime,math,itertools,csv
W=Path('artifacts/task075');R=Path('reports/task075');P=W/'package';V=W/'review';D=W/'art'
t.review=V;t.reports=R
parent=Path('artifacts/task074-r1/package')
B=j('reports/task074-r1/build.json')['files'];pin='995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8'
inv=j('reports/task072/inventory.json');hats=inv['attachments']
U=j('reports/task072/production-units.json')['clothing'];rem=j('reports/task074/remaining.json')
sprites=cons['sprites'];roots=cons['roots'];rend=cons['renderers']
T=[1,2,2,2,2,2,1,3,1,1,1,1,1,2,2,2,2,2,2,2,3,3,3,3,3,3,3]
def art(k):return D/(k.replace(':','_')+'.png')
def imagefile(p):return Image.open(p).convert('RGBA')
def now():return datetime.datetime.now().isoformat(timespec='seconds')
def verifyparent():
 assert identity(B)==pin==j('reports/task074-r1/audit.json')['candidate']
 assert {p.name:digest(p) for p in parent.iterdir()}==B
 assert all(B[n]==h for n,h in F.items() if n!=res)
def mark(step,nxt,**info):
 d=j(R/'resume.json') if (R/'resume.json').exists() else dict(task='075',baseline=identity(F),parent=pin,started=now(),history=[],paths=['reports/task075/ledger.json','reports/task075/plan.json','artifacts/task075/art','scripts/task075*.py','reports/task072','artifacts/task074-r1/package'])
 d['history'].append([now(),step,shutil.disk_usage('.').free]);d.update(info,next=nxt,command=r'.venv\Scripts\python.exe -B -X utf8 scripts\task075.py '+nxt if nxt else None)
 put('resume',d);print(step,flush=True)
def load(folder):
 t.load(folder);t.at={}
# Cache the atlas table once per loaded package.
exec(t.q[t.q.index('def sprite('):t.q.index('def rgb(')].replace('atlas = s.m_SpriteAtlas.deref_parse_as_object()','ak=index,s.m_SpriteAtlas.m_PathID\n        if ak not in at:at[ak]=dict(s.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap)').replace('next(v for k, v in atlas.m_RenderDataMap if k == s.m_RenderDataKey)','at[ak][s.m_RenderDataKey]'),vars(t))
def pointer(k,p):
 f,i=struct.unpack_from('<iq',o(k).get_raw_data(),p)
 if not i:return None
 return (k.split(':')[0] if not f else {'resources.assets':'R','sharedassets1.assets':'S1','sharedassets2.assets':'S2'}[Path(o(k).assets_file.externals[f-1].path).name])+':'+str(i)
def setup():
 for p in [V,R,D,W/'qa']:p.mkdir(parents=True,exist_ok=True)
 (W/'.gitignore').write_text('*\n')
 check();verifyparent();load(parent)
 for s in j('reports/task074-r1/resume.json')['stages'].values():
  for path,h in s['files'].items():
   if 'package' not in path:assert digest(path)==h
 put('input',dict(CP017=F,parent=B,installed=A,backup=A,identities=list(map(identity,[F,B,A])),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),time=now()))
 L={};batch={};uses=collections.defaultdict(list)
 for obj,(kind,name,pairs) in cons['alignedCandidates'].items():
  for p,k in pairs:uses[k].append([obj,kind,p])
 for i,(key,r) in enumerate(data.items(),1):
  assert [pointer(key,r['offset']+12*z) for z in range(13)]==r['roots']+[r['helmet']]+r['M']+r['F']+r['icons'],key
  for sex,root in zip('MF',r['roots']):
   u=U[root];slots=r[sex];body=roots[root]['parts']['body']
   assert u['classID']==key and u['sex']==sex
   id=f'{i:02}{sex}';s=root in rem['static'];b=root in rem['battle']
   att=hats.get(r['helmet']);extra=[] if not att else att[sex]+list(next(iter(att['battle'].values())).values())
   main=[v for v in slots[:2] if v] if s else []
   battle=[v for v in body if v not in u['skinControls']] if b else []
   for rid in roots[root]['ids']:
    val=rend[rid][0]
    assert (str(o(rid).read().m_Sprite.m_PathID) if val else '0')==(val.split(':')[1] if val else '0')
   group=f'T{T[i-1]}-{(i-1)//3+1}'
   batch.setdefault(group,[]).extend(main+battle+extra)
   L[id]=dict(id=id,classID=key,root=root,sex=sex,tier=T[i-1],name=r['name'],zh=r['label'][3],input=pin,batch=group,slots=slots,pattern=u['pattern'],attachment=u['attachment'],extra=extra,poses=list(u['poses']),body=body,tint=u['skinControls'],defaults=roots[root]['parts'].get('weapon',[]),portrait=main,battle=battle,staticStatus='pending' if s else 'retained',battleStatus='pending' if b else 'retained',attachmentStatus='pending' if extra else 'n/a',rework=0,review='pending',integration='pending' if b else 'protected',issues=[])
 assert len(list(csv.DictReader(open('reports/task072/coverage.csv',encoding='utf-8-sig'))))==len(L)==54
 assert [sum(bool(v['portrait']) and v['tier']==i for v in L.values()) for i in (1,2,3)]==[9,23,15]
 assert [sum(len(v[k]) for v in L.values()) for k in ['body','portrait','battle']]==[2283,54,1482]
 assert len(set(k for v in L.values() for k in v['extra']))==11
 candidates=sorted(set(itertools.chain(*batch.values())))
 print(len(candidates),hats,flush=True)
 put('ledger',L);put('plan',dict(parent=pin,batches={k:sorted(set(v)) for k,v in batch.items()},allow=candidates,indirectCandidates={k:uses[k] for k in candidates if uses[k]},textures=sorted(set(sprites[k]['texture'] for k in candidates)),dependencies=inputHashes([Path('reports/task072')/x for x in ('consumers.json','production-units.json','inventory.json','coverage.csv')]+[Path('reports/task074/remaining.json')]),rendererIndex='task072/consumers.json roots.ids -> renderers. Serialized companions identical to CP017.'))
 mark('inputs and prospective inventory','survey',incomplete=[n for n,v in L.items() if v['battle']],isolated=[])
def still(u,alt=False,hat=False,hide=False,draft=False,skin=None):
 g=u['sex'];m=g=='M';h=(29 if alt else 24) if m else (36 if alt else 13)
 a=rows['S2:'+str(7486+h)];H=a[g];nf,nb=a['frontBack'][:2] if m else a['frontBack'][2:]
 if hide:H=[None]*len(H)
 head=['S1:1796','S1:1862','S1:2423'] if m else ['S1:2385','S1:2101','S1:2303']
 main,front,base,shade=u['slots']
 layers=[(H[-1] if nb else None,'hair'),(base,'base'),(shade,'shade'),(main,None),(head[0],'base'),(head[1],'shade'),(H[0],'shade'),(head[2],None),(H[nf],'hair'),*zip(rows['S2:7469'][g],[None,None,'eye',None,None]),(rows['S2:7454']['M'][0] if m and alt else None,'hair'),(H[1],'hair'),(H[2] if nf==3 else None,None),(front,None),(u['extra'][0] if hat and u['extra'] else None,None)]
 sk=alt if skin is None else skin
 colors=dict(hair=(119,69,57),base=[(253,228,221),(141,81,61)][sk],shade=[(241,178,158),(99,48,44)][sk],eye=(70,185,195))
 im=Image.new('RGBA',(1300,1300))
 for k,c in layers:
  if not k:continue
  z=imagefile(art(k)) if draft and art(k).exists() else tile(k)
  if z.size!=im.size:z=z.resize(im.size,Image.Resampling.LANCZOS)
  if c:z=ImageChops.multiply(z,Image.new('RGBA',im.size,colors[c]+(255,)))
  im.alpha_composite(z)
 return im
def survey():
 load(parent);L=j(R/'ledger.json')
 ref=[];proof=[]
 for id,u in L.items():
  im=still(u)
  if not u['portrait']:ref.append((id+' '+u['zh'],im))
  proof.append((id+' '+u['name'],im.crop((0,600,1300,1300))))
 for i in range(0,54,12):plate('source'+str(i//12),'075    /    父包衣装定位','074-R1，未改。',proof[i:i+12],2,442,238)
 plate('reference','075    /    七套静态参考','CP017 四首件、073 女牧师及主教、074-R1 女圣者 C。统一从 074-R1 回读。',sorted(ref,key=lambda v:L[v[0][:3]]['tier']),4,365,365)
 mark('references','paint')
if __name__=='__main__' and sys.argv[1]=='setup':setup();survey()
if __name__=='__main__' and sys.argv[1]=='survey':survey()
q=src('024_assemble')
exec(q[q.index('def local(tr'):q.index('mount=world')])
exec(q[q.index('def uv(s'):q.index('def battle(h')].replace("o('S1:'+str(i))","o(k.split(':')[0]+':'+str(i))"))
q=src('032_base');exec(q[q.index('def projected'):q.index('def femaleBattle')])
S=1
def screen(p):return complex(520+p.real*100,630-p.imag*100)*S
trees=j('reports/task023/inventory.json')['trees']
roles=j('artifacts/task035/roles.json')
colors=dict(hair=(119,69,57,255),base=(253,228,221,255),shade=(241,178,158,255),eye=(70,185,195,255))
@functools.lru_cache(200)
def get(k):return t.sprite(k.split(':')[0],int(k.split(':')[1]))
def battle(u,pose,draft=False,helmet=True):
 mgr=cons['managers'][u['root']];root=roots[u['root']]
 mount=world(tr(o(mgr['hair']).read()));assert mount==world(tr(o(mgr['face']).read()))
 items=[]
 for k in root['ids']:
  v,path,sk,_,z,rgba=rend[k]
  if v and ('/Head_Template/' in path or path.startswith('WholeBody/'+pose+'/')):
   items.append((k,v,False,sk,'base' if k in mgr['base'] else 'shade' if k in mgr['shade'] else roles.get(k)))
 state='Hit' if 'Hit' in pose else 'Attack' if 'Attack' in pose or 'Strike' in pose else 'Chanting' if 'Cast' in pose else 'Idle'
 extra=u['attachment'] if helmet else None
 keys=['S2:7469']
 if not extra or u['id'][:2] in ['06','27']:keys.append('S2:7510' if u['sex']=='M' else 'S2:7499')
 if extra:keys.append(extra)
 for id in keys:
  for k,v in trees[rows[id]['roots'][0]]['renderers'].items():
   if not v:continue
   r=o(k).read()
   if id=='S2:7469':
    a=tr(r.m_GameObject.deref_parse_as_object())
    if a.m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name!=state:continue
   items.append((k,v,True,False,roles.get(k,'hair' if r.m_SortingOrder in (0,120,131) else 'shade' if r.m_SortingOrder in (100,110) else None) if id!=extra else None))
 items.sort(key=lambda item:o(item[0]).read().m_SortingOrder)
 panel=Image.new('RGBA',(1040,900));log=[]
 for k,v,mounted,sk,color in items:
  r=o(k).read();go=r.m_GameObject.deref_parse_as_object();x,y,z=basis(k,go)
  if mounted:x,z=combine(mount,(x,z));y*=mount[0]
  im,s,m=get(v)
  if draft and art(v).exists():im=imagefile(art(v))
  verts=[complex(i,h) for i,h,_ in m.m_Vertices]
  if not verts:continue
  dst=skin(k,go,s,m) if sk else [screen(x*(-p.real if r.m_FlipX else p.real)+y*(-p.imag if r.m_FlipY else p.imag)+z) for p in verts]
  if color:im=ImageChops.multiply(im,Image.new('RGBA',im.size,colors[color]))
  raster(panel,im,[uv(s,p) for p in verts],dst,[tri for group in m.get_triangles() for tri in group])
  log.append([k,v,r.m_SortingOrder,color,sk])
 return panel.crop(panel.getbbox()),log
def battlepages(folder,draft=False):
 load(folder);get.cache_clear();log={};cells=[]
 dest=V if folder==P else W/'qa'
 t.review=dest
 for id,u in j(R/'ledger.json').items():
  log[id]={};group=[]
  for pose in sorted(u['poses'],key=lambda p:('Idle' not in p,len(p))):
   try:
    im,l=battle(u,pose,draft);log[id][pose]=l
    im.thumbnail((330,290),Image.Resampling.LANCZOS)
    pad=Image.new('RGBA',(330,290));pad.alpha_composite(im,((330-im.width)//2,(290-im.height)//2))
    group.append((pose.replace(u['name'],'')[-31:],pad))
   except Exception as e:
    import traceback
    if not any('error' in v for x in log.values() for v in x.values()):traceback.print_exc()
    log[id][pose]=dict(error=str(e));print(id,pose,repr(e),flush=True)
  if group:
   plate('pose-'+id,id+'   '+u['zh'],'序列化姿态，按默认挂件与代表表情合成。未采样动画。',group,3,330,290)
   cells.append((id+' '+u['zh'],group[0][1]))
  if len(cells)==18 or id=='27F':
   plate('battle-'+id,'战斗    /    代表姿态','默认挂件与头饰示意，按格缩放。',cells,6,205,180);cells=[]
  print(id,end=' ',flush=True)
 put('poses' if folder==P else 'probe',log)

def inspect():
 import traceback
 load(parent);L=j(R/'ledger.json');seen=set()
 for id,logs in j(R/'probe.json').items():
  for p,l in logs.items():
   if isinstance(l,dict):
    try:battle(L[id],p)
    except:
     a=traceback.format_exc().splitlines()[-3:];print(id,a)
    break
 cells=[]
 for k in dict.fromkeys(k for u in L.values() for k in [u['slots'][1],*u['extra']] if k):
  im=tile(k);print(k,im.size,im.getbbox())
  cells.append((k,im))
 t.review=W/'qa';plate('slots','前景与附件','位置检查',cells,5,225,225)
if __name__=='__main__' and sys.argv[1]=='inspect':inspect()
# Some transforms include rotation out of plane and anisotropic scale.
@functools.lru_cache(None)
def axes(a,i):
 n=o(a+':'+str(i)).read()
 if not n.m_Father.m_PathID:return 1,1j,0,0
 u,v,d,z=axes(a,n.m_Father.m_PathID)
 q=n.m_LocalRotation;s=n.m_LocalScale;p=n.m_LocalPosition
 x,y,r,w=q.x,q.y,q.z,q.w
 return ((u*(1-2*(y*y+r*r))+v*2*(x*y+w*r)+d*2*(x*r-w*y))*s.x,
 (u*2*(x*y-w*r)+v*(1-2*(x*x+r*r))+d*2*(y*r+w*x))*s.y,
 (u*2*(x*r+w*y)+v*2*(y*r-w*x)+d*(1-2*(x*x+y*y)))*s.z,z+u*p.x+v*p.y+d*p.z)
def basis(k,go):
 x,y,d,z=axes(k.split(':')[0],go.m_Component[0].component.m_PathID);return x,y,z
def skin(k,go,s,mesh):
 raw=go.m_Component[2].component.deref().get_raw_data()
 n=struct.unpack_from('<i',raw,44)[0];assert n==len(s.m_RD.m_Bindpose)
 ids=[struct.unpack_from('<iq',raw,48+12*i) for i in range(n)]
 assert not any(f for f,i in ids)
 mats=[(axes(k.split(':')[0],i),m) for (_,i),m in zip(ids,s.m_RD.m_Bindpose)]
 pts=[];irregular=[]
 for (x,y,_),ws,ix in zip(mesh.m_Vertices,mesh.m_BoneWeights,mesh.m_BoneIndices):
  sm=sum(ws)
  if abs(sm-1)>.001:irregular.append(sm)
  if sm<.001:
   a,b,z=basis(k,go);p=a*x+b*y+z
  else:
   p=0j
   for w,i in zip(ws,ix):
    if not w:continue
    (a,b,d,z),m=mats[i]
    p+=w/sm*(a*(m.e00*x+m.e01*y+m.e03)+b*(m.e10*x+m.e11*y+m.e13)+d*(m.e20*x+m.e21*y+m.e23)+z)
  pts.append(screen(p))
 assert len(pts)==len(mesh.m_Vertices)
 skinlog[k]=[n,len(pts),irregular]
 return pts
if __name__=='__main__' and sys.argv[1]=='test':
 battlepages(parent);put('skinprobe',skinlog)

def saveart(k,im):
 assert im.size==tile(k).size and not diff(channel(im),channel(tile(k))),k
 path=art(k);tmp=path.with_suffix('.tmp')
 im.save(tmp,format='PNG',compress_level=3);tmp.replace(path)
def paint():
 from task075_art import draw
 L=j(R/'ledger.json');load(parent)
 selected=sys.argv[2:]
 for n in range(1,28,3):
  group=[u for u in L.values() if n<=int(u['id'][:2])<n+3]
  if selected and not any(v['id'] in selected for v in group):continue
  for u in group:
   id=u['id']
   if not u['portrait'] or (selected and id not in selected):continue
   if u['staticStatus'] in ('verified','draft') and not selected:continue
   for slot,k in enumerate(u['portrait']):
    im=draw(tile(k),id,slot)
    saveart(k,im)
   u.update(staticStatus='draft',method='B' if int(id[:2]) in (2,5,8,10,13,15,17,18,19,22,23,24,25,26,27) else 'A',staticHashes={str(art(k)):digest(art(k)) for k in u['portrait']})
   put('ledger',L)
  t.review=W/'qa';plate('draft'+str(n),'075    /    衣装试装','父包组件与新稿合成',[(u['id'],still(u,draft=True).crop((0,600,1300,1300))) for u in group],2,460,248)
  mark('static '+str(n),'polish' if sys.argv[1]=='polish' else 'paint' if n<25 else 'adapt',drafts=sum(v['staticStatus'] in ('draft','verified') for v in L.values()))
if __name__=='__main__' and sys.argv[1]=='paint':paint()
def partsheet():
 load(parent);L=j(R/'ledger.json');logs=j(R/'probe.json');cells=[]
 for id,u in L.items():
  if not u['battle']:continue
  ks=[v[1] for v in next(iter(logs[id].values())) if v[1] in u['battle']]
  for k in sorted(ks,key=lambda a:channel(tile(a)).histogram()[255],reverse=True)[:2]:
   im=tile(k);b=im.getbbox();v=im.crop(b);v.thumbnail((109,95))
   bg=Image.new('RGBA',(112,96));bg.alpha_composite(v,(0,0));cells.append((id+' '+k,bg))
 page=Image.new('RGB',(112*10,120*10),'#36475b')
 for i,(n,v) in enumerate(cells):
  x=i%10*112;y=i//10*120;page.paste(flat(v),(x,y+16));ImageDraw.Draw(page).text((x,y),n)
 page.save(W/'qa/parts.png')
if __name__=='__main__' and sys.argv[1]=='parts':partsheet()
def revise(ids):
 L=j(R/'ledger.json');q=W/'alternates';q.mkdir(exist_ok=True)
 for id in ids:
  for k in L[id]['portrait']:
   if not (q/art(k).name).exists():shutil.copyfile(art(k),q/art(k).name)
  L[id]['rework']=1
 put('ledger',L);paint()
if __name__=='__main__' and sys.argv[1]=='revise':revise(sys.argv[2:])
def adapt():
 from task075_art import small,marks
 load(parent);L=j(R/'ledger.json');seen=set();counts=collections.Counter()
 for id,u in L.items():
  if not u['battle']:continue
  if u['battleStatus'] in ('verified','draft') and id not in sys.argv[2:]:continue
  if sys.argv[2:] and id not in sys.argv[2:]:continue
  hashes={}
  for k in u['battle']+u['extra']:
   if k not in seen:
    raw=tile(k);assert sha(raw.tobytes())==sprites[k]['CP'],k
    im=small(raw,int(id[:2]),k,k in u['extra'])
    saveart(k,im);seen.add(k)
   hashes[str(art(k))]=digest(art(k))
  u.update(battleStatus='draft',battleMethod='A',battleHashes=hashes,accents=sorted(marks.intersection(u['battle'])),attachmentStatus='draft' if u['extra'] else 'n/a')
  put('ledger',L)
  if id.endswith('F') and int(id[:2])%3==0:mark('adapt '+id,'adapt',battleDrafts=sum(x['battleStatus']=='draft' for x in L.values()))
 mark('adapt finished','integrate',battleDrafts=sum(x['battleStatus']=='draft' for x in L.values()))
if __name__=='__main__' and sys.argv[1]=='adapt':adapt()
def compatibility(draft):
 t.review=W/'qa' if draft else V;cells=[];load(parent if draft else P)
 for id,u in j(R/'ledger.json').items():
  if not u['extra']:continue
  for alt,hat,hide,name in [(False,False,False,'无'),(False,True,False,'带发'),(True,True,False,'长发或须'),(False,True,True,'去发')]:
   cells.append((id+' '+name,still(u,alt,hat,hide,draft).crop((0,0,1100,1100))))
  if id in ['22F','27F']:
   plate('fit-'+id,'头饰选择压力检查','从左起为无头饰、强制叠加、深肤长发或须、去发。仅供观察，未判断游戏实际选择。',cells,4,290,290);cells=[]
if __name__=='__main__' and sys.argv[1]=='draftqa':
 compatibility(True);battlepages(parent,True)
def extras():
 from task075_art import small
 load(parent);L=j(R/'ledger.json');seen=set()
 for id,u in L.items():
  if id[:2] not in ['22','26','27']:continue
  for k in u['extra']:
   if k not in seen:
    shutil.copyfile(art(k),W/'alternates'/art(k).name)
    saveart(k,small(tile(k),int(id[:2]),k,True));seen.add(k)
   u['battleHashes'][str(art(k))]=digest(art(k))
  u['attachmentRework']=1
 put('ledger',L);mark('attachment alignment','integrate')
if __name__=='__main__' and sys.argv[1]=='extras':extras()
def white(im):return im.point(lambda z:255 if z else 0)
def codecmaps(L):
 plan=j(R/'plan.json');assert all(digest(p)==h for p,h in plan['dependencies'].items())
 targets=set(plan['allow'])
 assert set(art(k) for k in targets)==set(D.glob('*.png'))
 assert all(digest(p)==h for u in L.values() for tag in ('staticHashes','battleHashes') for p,h in u.get(tag,{}).items())
 q=src('026');q=q[q.index('groups=collections.defaultdict(list)'):q.index("package=out/'package'")]
 ns=dict(vars(t),targets=targets,records={k:dict(texture=int(sprites[k]['texture'].split(':')[1])) for k in targets})
 exec(q.replace("for a in ('R','S2'):","for a in ('R','S1'):").replace("print(a,tid,t.m_Width,t.m_Height,len(ks),len(neighbours[a,tid]),flush=True)","assert t.m_TextureFormat==12"),ns)
 return ns
def decode(raw,dims):return Image.frombytes('RGBA',dims,texture2ddecoder.decode_bc3(raw,*dims),'raw','BGRA')
def patchfile(tex):
 return W/('patch2' if (R/'revision.json').exists() and tex in j(R/'revision.json')['textures'] else 'patch')/tex.replace(':','_')
def allowed(ns,a,tid,ks,size,base):
 active=Image.new('L',size);protected=Image.new('L',size);desired=base.copy();meta={}
 for k in sorted(ks):
  raw=tile(k);im=imagefile(art(k));rd=t.records[k];xy=tuple(rd['translation'])
  assert sha(raw.tobytes())==sprites[k]['CP'] and rd['texture']==tid,k
  assert not diff(channel(raw),channel(im))
  m=ImageOps.flip(safe(im));desired.paste(ImageOps.flip(im),xy,m)
  active.paste(255,tuple(xy)+tuple(v+w for v,w in zip(xy,m.size)),m)
  meta[k]=dict(uv=xy,size=raw.size,bbox=raw.getbbox(),pixels=m.histogram()[255],alpha=sha(channel(raw).tobytes()),input=sprites[k]['CP'],art=digest(art(k)))
 for k in ns['neighbours'][a,tid]:
  mask=ns['meshmask'](k,size);box=mask.getbbox()
  if box:protected.paste(255,box,mask.crop(box))
 return desired,active,protected,meta
def limit(active,protected,dims):
 blocks=tuple(v//4 for v in dims)
 guard=white(protected.resize(dims,Image.Resampling.BOX)).filter(ImageFilter.MaxFilter(3))
 eligible=white(white(active.resize(dims,Image.Resampling.BOX)).resize(blocks,Image.Resampling.BOX))
 ok=ImageChops.subtract(eligible,white(guard.resize(blocks,Image.Resampling.BOX)))
 return ok.tobytes(),guard,eligible.histogram()[255]-ok.histogram()[255]
def integrate():
 L=j(R/'ledger.json');verifyparent()
 assert all(u['staticStatus']!='pending' and u['battleStatus']!='pending' for u in L.values())
 load(parent);ns=codecmaps(L);(W/'patch').mkdir(exist_ok=True)
 stats={};P.mkdir(exist_ok=True)
 for a in ('R','S1'):
  source=t.streams[a];buf=bytearray(source.read_bytes());assert sha(buf)==B[source.name]
  for aa,tid in sorted(ns['groups']):
   if aa!=a:continue
   tex=f'{a}:{tid}';ta=o(tex).read();st=ta.m_StreamData
   assert st.path==source.name;pos=st.offset;w,h=size=ta.m_Width,ta.m_Height
   ks=sorted(ns['groups'][a,tid]);others=sorted(ns['neighbours'][a,tid])
   patch=patchfile(tex);proof=patch.with_suffix('.json')
   if proof.exists():
    log=j(proof);assert log['parent']==pin and log['patch']==digest(patch) and log['others']==others and sorted(log['items'])==ks
    assert all(digest(art(k))==info['art'] for k,info in log['items'].items())
    for off,b,c in struct.iter_unpack('<Q8s8s',zlib.decompress(patch.read_bytes())):
     assert buf[off:off+8]==b;buf[off:off+8]=c
    stats[tex]=log;continue
   base=decode(bytes(buf[pos:pos+w*h]),size)
   desired,active,protected,meta=allowed(ns,a,tid,ks,size,base)
   delta=bytearray();levels=[]
   for level in range(min(ta.m_MipCount,5)):
    x,y=dims=w>>level,h>>level;assert not (x%4 or y%4)
    ok,guard,skip=limit(active,protected,dims)
    colors=desired.resize(dims,Image.Resampling.BOX)
    encoded=etcpak.compress_bc3(colors.tobytes(),x,y);cnt=0
    for ix,yes in enumerate(ok):
     if not yes:continue
     p=ix*16+8;off=pos+p;b=buf[off:off+8];c=encoded[p:p+8]
     if b==c:continue
     delta.extend(struct.pack('<Q8s8s',off,b,c));buf[off:off+8]=c;cnt+=1
    levels.append([pos,cnt,skip]);pos+=x*y
   assert pos<=st.offset+st.size
   patch.write_bytes(zlib.compress(delta,6));info=dict(parent=pin,texture=tex,items=meta,others=others,levels=levels,patch=digest(patch))
   proof.write_text(json.dumps(info,indent=1),'utf8');stats[tex]=info
   mark('patch '+tex,'integrate',patches=list(stats))
   del desired,active,protected,base,colors,delta,encoded
  dst=P/source.name
  if not dst.exists() or digest(dst)!=sha(buf):
   if dst.exists():assert digest(dst)==j(R/'iteration1/build.json')['files'][source.name]
   tmp=W/(source.name+'.tmp');tmp.write_bytes(buf);assert digest(tmp)==sha(buf);tmp.replace(dst)
  del buf
 for n in B:
  if not (P/n).exists():shutil.copyfile(parent/n,P/n)
 out={p.name:digest(p) for p in P.iterdir()}
 assert set(out)==set(B) and {n for n in B if out[n]!=B[n]}=={res,'sharedassets1.assets.resS'}
 put('build',dict(files=out,identity=identity(out),parent=pin,textures=stats))
 mark('single cumulative candidate','verify',candidate=identity(out),validation='pending independent verification')
if __name__=='__main__' and sys.argv[1]=='integrate':integrate()

def candidate():
 build=j(R/'build.json')
 assert set(build['files'])==set(B) and build['identity']==identity(build['files'])
 assert {p.name:digest(p) for p in P.iterdir()}==build['files']
 return build
def verification():
 check();verifyparent();build=candidate()
 L=j(R/'ledger.json');load(parent);ns=codecmaps(L);stats=build['textures']
 controls=set(j('reports/task074-r1/audit.json')['after'])|{k for k,v in sprites.items() if 'CP' in v}
 targets=set(j(R/'plan.json')['allow']);audit={};items={};restored=dict(build['files'])
 for a in ('R','S1'):
  source=t.streams[a];buf=bytearray((P/source.name).read_bytes())
  with source.open('rb') as prev:
   for aa,tid in sorted(ns['groups']):
    if aa!=a:continue
    tex=f'{a}:{tid}';log=stats[tex];ta=o(tex).read();st=ta.m_StreamData;pos=st.offset
    assert log['parent']==pin and st.path==source.name and log['others']==sorted(ns['neighbours'][a,tid])
    controls.update(log['others'])
    w,h=size=ta.m_Width,ta.m_Height;prev.seek(pos)
    desired,active,protected,meta=allowed(ns,a,tid,ns['groups'][a,tid],size,decode(prev.read(w*h),size))
    assert json.loads(json.dumps(meta))==log['items']
    items.update(meta);path=patchfile(tex);assert digest(path)==log['patch']
    blocks=struct.iter_unpack('<Q8s8s',zlib.decompress(path.read_bytes()));prev.seek(pos)
    levels=[]
    for m,(offset,count,skipped) in enumerate(log['levels']):
     assert pos==offset;mw,mh=dims=w>>m,h>>m;length=mw*mh
     ok,guard,skip=limit(active,protected,dims);assert skip==skipped
     new=decode(bytes(buf[pos:pos+length]),dims);old=decode(prev.read(length),dims)
     assert not diff(channel(new),channel(old))
     delta=ImageChops.difference(old.convert('RGB'),new.convert('RGB'))
     assert not Image.composite(delta,Image.new('RGB',dims),guard).getbbox()
     err=ImageStat.Stat(ImageChops.difference(desired.resize(dims,Image.Resampling.BOX).convert('RGB'),new.convert('RGB')),white(active.resize(dims,Image.Resampling.BOX))).mean
     last=-1
     for idx in range(count):
      off,prior,val=next(blocks);q,r=divmod(off-pos,16)
      assert r==8 and last<q<len(ok) and ok[q] and val!=prior and val==buf[off:off+8]
      last=q;buf[off:off+8]=prior
     levels.append(dict(level=m,changed=count,skipped=skip,rgbMAE=err,alphaDiff=0,guardDiff=0))
     pos+=length
    assert next(blocks,None)==None
    audit[tex]=levels;print(tex,end=' ',flush=True)
    del desired,active,protected,guard
  restored[source.name]=sha(buf);del buf
 assert restored==B and set(items)==targets
 put('reverse',dict(restored=restored,identity=identity(restored),mips=audit))
 mark('reverse and mip bounds','verify')
 controls-=targets
 def fingerprints(folder):
  load(folder);fp={}
  for k in sorted(controls|targets,key=lambda k:sprites.get(k,{}).get('texture',k)):
   im=tile(k);fp[k]=[sha(im.tobytes()),sha(channel(im).tobytes())]
   if k in targets:assert t.records[k]['translation']==list(items[k]['uv'])
  return fp
 before=fingerprints(parent);print('parent read',flush=True)
 after=fingerprints(P)
 prior=j('reports/task074-r1/audit.json')['after']
 assert all(before[k]==h for k,h in prior.items())
 assert all(before[k][0]==v['CP'] for k,v in sprites.items() if 'CP' in v and k not in {'R:3656','R:2718','R:2948','R:2761','R:2826'})
 actual={k for k,v in before.items() if after[k]!=v}
 assert not actual-targets and all(before[k][1]==after[k][1] for k in before)
 put('fingerprints',dict(before=before,after=after))
 print('unchanged targets',sorted(targets-actual))
 assert not targets-actual
 put('audit',dict(candidate=build['identity'],parent=pin,baseline=identity(F),installedAndBackup=identity(A),actual=sorted(actual),protected=len(controls),previous=len(prior),unexpected=[],unchangedFiles=sorted(n for n in B if build['files'][n]==B[n]),blocks=sum(v['changed'] for m in audit.values() for v in m),levels=len(audit),identityRestored=identity(restored),alphaChanges=[],technical='OFFLINE_VERIFIED',runtime='RUNTIME_NOT_TESTED',art='PENDING_HUMAN'))
 for id,u in L.items():
  ks=u['portrait']+u['battle']+u['extra']
  u.update(actual=ks,output={k:after[k][0] for k in ks},verification='OFFLINE_VERIFIED',integration=build['identity'] if ks else 'retained',art='PENDING_HUMAN' if ks else 'previous')
  if u['portrait']:u['staticStatus']='verified'
  if u['battle']:u['battleStatus']='verified'
  if u['extra']:u['attachmentStatus']='verified'
 put('ledger',L)
 mark('six files, actual allowlist, controls','views',incomplete=[],completedBatches=list(j(R/'plan.json')['batches']),validation='OFFLINE_VERIFIED',latestIntegration=build['identity'])
if __name__=='__main__' and sys.argv[1]=='verify':verification()
def label(u):
 return u['id']+' '+u['zh']+'  T'+str(u['tier'])+('' if u['portrait'] else '  保留')
def views():
 build=candidate();L=j(R/'ledger.json')
 t.review=V;skincheck={};prior=W/'qa'
 load(parent)
 for id,u in L.items():
  before=prior/(id+'.png')
  if not before.exists():flat(still(u)).save(before,compress_level=2)
 load(P);cells=[];alter=[];pairs=[]
 for id,u in L.items():
  nowim=still(u);alt=still(u,True);deep=still(u,skin=1)
  assert not diff(channel(nowim),channel(deep))
  box=(0,850,1300,1300);z=ImageChops.difference(nowim.crop(box).convert('RGB'),deep.crop(box).convert('RGB'))
  n=sum(z.convert('L').histogram()[1:]);skincheck[id]=dict(responseBelow850=n,slots=u['slots'][2:],alpha='same')
  flat(nowim).save(V/(id+'.png'),compress_level=3)
  old=Image.open(prior/(id+'.png')).convert('RGB')
  assert bool(diff(old,flat(nowim)))==bool(u['portrait'])
  pair=Image.new('RGB',(2600,1300));pair.paste(old);pair.paste(flat(nowim),(1300,0));pair.save(V/('pair-'+id+'.png'),compress_level=3)
  def scaled(im):return im.crop((15,185,1095,1300)).resize((326,337),Image.Resampling.LANCZOS)
  cells.append((label(u),scaled(nowim)));alter.append((label(u),scaled(alt)))
  if u['portrait']:
   pairs.extend([(id+'   074-R1',old.crop((0,515,1300,1300)).convert('RGBA')),(label(u)+'   075',nowim.crop((0,515,1300,1300)))])
  if id.endswith('F') and int(id[:2])%3==0:
   plate('change-'+id,'左   074-R1     /     右   075','仅列新静态。使用同一头脸、镜头和光色。',pairs,4,393,237);pairs=[]
   print(id,flush=True)
  if len(cells)==18:
   plate('all-'+id,'075    /    全职业静态','独立候选回读，未叠头饰。标注保留的七套为既有参考。',cells,6,246,254)
   plate('alt-'+id,'深肤与发须兼容性','男 MH29 与 MB09，女 FH36。前景按上层合成。未叠头饰。',alter,6,246,254)
   cells=[];alter=[]
 put('skin',skincheck)
 groups=['07M','05M','08M','09F','20F','21F','13F','16F','26F','11M','15M','24M','11F','15F','24F']
 plate('tiers','位阶    /    大形与色块','同类构造比较，每行 T1、T2、T3。只作美术对照。',[(label(L[n]),imagefile(V/(n+'.png')).crop((182,80,1012,1290))) for n in groups],3,169,246)
 plate('front','前景与非常规槽位','同一候选，短发、长发或须。枪杆和手、披领与发梢按静态层次近似叠放。',[(label(u),still(u,a).crop((0,120,1090,1300))) for u in L.values() if u['slots'][1] or u['pattern']=='02' for a in (False,True)],4,275,298)
 compatibility(False)
 mark('candidate portraits and pressure tests','poses')
if __name__=='__main__' and sys.argv[1]=='views':views()
if __name__=='__main__' and sys.argv[1]=='poses':
 candidate();battlepages(P);put('skinweights',skinlog);mark('candidate poses','contact')
def locate():
 load(P);L=j(R/'ledger.json');ns=codecmaps(L);ks=ns['groups']['S1',85];ta=o('S1:85').read();size=ta.m_Width,ta.m_Height
 desired,a,b,meta=None,None,None,j(R/'build.json')['textures']['S1:85']['items']
 act=Image.new('L',size);guard=Image.new('L',size)
 for k in ks:
  im=tile(k);xy=tuple(meta[k]['uv']);act.paste(255,xy+tuple(v+w for v,w in zip(xy,im.size)),ImageOps.flip(safe(im)))
 for k in ns['neighbours']['S1',85]:
  mask=ns['meshmask'](k,size);box=mask.getbbox()
  if box:guard.paste(255,box,mask.crop(box))
 skip=ImageChops.multiply(white(act.resize(tuple(v//4 for v in size),Image.Resampling.BOX)),white(guard.filter(ImageFilter.MaxFilter(3)).resize(tuple(v//4 for v in size),Image.Resampling.BOX)))
 box=tuple(x*4 for x in skip.getbbox());x,y=box[:2];out=[]
 for k in ks:
  im=tile(k);dx,dy=meta[k]['uv'];px=x-dx;py=im.height-(y-dy)-4
  region=(px,py,px+4,py+4)
  if not safe(im.crop(region)).getbbox():continue
  id=next(id for id,u in L.items() if k in u['battle']+u['extra']+u['portrait'])
  out.append(dict(id=id,sprite=k,region=region))
  c=flat(im);d=ImageDraw.Draw(c);d.rectangle((px-2,py-2,px+6,py+6),'#feea57' if False else None,outline='#feea57')
  c.crop((px-46,py-46,px+50,py+50)).resize((384,384)).save(W/'qa/skip.png')
 put('skip',dict(texture='S1:85',box=box,objects=out));print(box,out)
if __name__=='__main__' and sys.argv[1]=='locate':locate()
def contact():
 L=j(R/'ledger.json');logs=j(R/'poses.json');res={};t.review=W/'qa'
 for i in range(0,54,9):
  page=Image.new('RGB',(1380,9*147),'#111c30');d=ImageDraw.Draw(page)
  for row,id in enumerate(list(L)[i:i+9]):
   sheet=Image.open(V/('pose-'+id+'.png'));d.text((5,row*147+60),id,'white')
   for n,pose in enumerate(logs[id]):
    x,y=22+342*(n%3),116+334*(n//3)
    cell=sheet.crop((x,y,x+330,y+290)).resize((160,140))
    page.paste(cell,(40+n*165,row*147))
  page.save(W/'qa'/('groups'+str(i)+'.jpg'),quality=90)
 for id,u in L.items():
  bypose={};issues=[]
  for pose,log in logs[id].items():
   assert isinstance(log,list)
   parsed={r[0]:r for r in log}
   expected={a for a in roots[u['root']]['ids'] if rend[a][1].startswith('WholeBody/'+pose+'/') and rend[a][0] in u['body']}
   assert expected and expected<=set(parsed)
   assert all(parsed[k][1]==rend[k][0] and parsed[k][2]==rend[k][4] and parsed[k][4]==rend[k][2] for k in expected)
   assert all(parsed[k][3] in ('base','shade') for k in expected if rend[k][0] in u['tint'])
   for k in expected:
    if k in sw and sw[k][-1]:issues.append([pose,k,len(sw[k][-1])])
   bypose[pose]=[len(expected),len({rend[k][0] for k in expected}&set(u['battle'])),len({rend[k][0] for k in expected}&set(u['tint']))]
  assert set(bypose)==set(u['poses']) and set(u['body'])<={r[1] for v in logs[id].values() for r in v}
  res[id]=dict(poses=bypose,zeroWeightFallback=issues)
 put('coverage',res)
if __name__=='__main__' and sys.argv[1]=='contact':
 sw=j(R/'skinweights.json');contact()
retouch='01M 01F 02M 03F 05M 05F 06F 07M 07F 11M 14M 14F 15M 17M 17F 22F 26M 26F'.split()
def archive():
 candidate();L=j(R/'ledger.json')
 old=R/'iteration1';old.mkdir(exist_ok=True);q=W/'iteration1';q.mkdir(exist_ok=True)
 for p in R.glob('*.json'):
  if not (old/p.name).exists():shutil.copyfile(p,old/p.name)
 for p in (Path('scripts/task075.py'),Path('scripts/task075_art.py')):
  if not (q/p.name).exists():shutil.copyfile(p,q/p.name)
 for id in retouch:
  for k in L[id]['portrait']:
   if not (q/art(k).name).exists():shutil.copyfile(art(k),q/art(k).name)
 mark('iteration 1 reversible using original patch and iteration1/build.json','polish',incomplete=retouch)
if __name__=='__main__' and sys.argv[1]=='archive':archive()

if __name__=='__main__' and sys.argv[1]=='polish':
 L=j(R/'iteration1/ledger.json');keys=[k for id in retouch for k in L[id]['portrait']]
 (W/'patch2').mkdir(exist_ok=True);put('revision',dict(units=retouch,textures=sorted({sprites[k]['texture'] for k in keys}),first=j(R/'iteration1/build.json')['identity'],changes='Emblem and blade alignment, remove overlapping trims, adjust panel shading'))
 sys.argv[2:]=retouch
 paint();current=j(R/'ledger.json')
 for id in retouch:current[id]['rework']=L[id]['rework']+1
 put('ledger',current);mark('polish completed','integrate')
detached={'01':[1],'03':[1,3],'04':[2],'05':[2],'08':[1,2],'14':[4],'15':[2],'16':[1,2],'17':[1],'18':[1],'19':[2],'22':[3,4],'23':[3],'25':[3,4],'26':[1,2],'27':[1]}
def compare():
 L=j(R/'ledger.json');poses=j(R/'poses.json');cards=[];evidence={};load(parent);get.cache_clear()
 for id,u in L.items():
  for n in detached.get(id[:2],[]):
   pose=list(poses[id])[n];im,log=battle(u,pose)
   evidence[id,pose]=(im,log)
 load(P);get.cache_clear();log={}
 for (id,pose),(im,config) in evidence.items():
  im2,log2=battle(L[id],pose)
  assert im.size==im2.size and config==log2 and channel(im).tobytes()==channel(im2).tobytes()
  log[id+' '+pose]=dict(alpha=sha(channel(im).tobytes()),size=im.size,sameOrder=True)
  if id in ['01M','03F','05M','08F','15M','19F','22F','25M','26M','27F'] and not any(n.startswith(id) for n,_ in cards):
   for label0,p in [('父包',im),('候选',im2)]:
    p.thumbnail((205,190),Image.Resampling.LANCZOS);mat=Image.new('RGBA',(205,190));mat.alpha_composite(p,((205-p.width)//2,(190-p.height)//2))
    cards.append((id+' '+label0+' '+pose[-11:],mat))
 t.review=V;plate('rest','离线姿态的局限   /   头身错位对照','每两张一组。左 074-R1，右 075。保留序列化节点，未读取动画帧。两侧轮廓一致。',cards,4,205,190)
 put('rest',log)
if __name__=='__main__' and sys.argv[1]=='compare':compare()
def supplementary():
 L=j(R/'ledger.json');load(P);at={};out={}
 for id,u in L.items():
  if not u['slots'][2]:continue
  masks=[]
  for k in u['slots'][2:]:
   if k:masks.append(channel(tile(k)))
  a=masks[0].copy()
  if len(masks)==2:a=ImageChops.lighter(a,masks[1])
  for k in u['slots'][:2]:
   if k:a=ImageChops.multiply(a,ImageOps.invert(channel(tile(k))))
  out[id]=dict(bounds=masks[0].getbbox(),exposed=a.histogram()[1:],samples=sum(a.histogram()[1:]))
  del out[id]['exposed']
 for key,r in hats.items():
  for rid,k in next(iter(r['battle'].values())).items():
   m=o(rid).read().m_Sprite;assert str(m.m_PathID)==k.split(':')[1]
  assert set(r['M']+r['F'])=={k for k,v in j(R/'plan.json')['indirectCandidates'].items() for obj,kind,offset in v if obj==key and kind=='FaceExtra' and pointer(key,offset)==k}
  at[key]=dict(r,classes=[id for id,u in L.items() if u['attachment']==key])
 put('attachment',at);put('skinMasks',out)
 print('No exposed tint in garment only:',[k for k,v in out.items() if not v['samples']])
if __name__=='__main__' and sys.argv[1]=='extraCheck':supplementary()
designs=[
'琥珀板甲与菱形肩章','蓝紫魔钢与红晶胸甲','短披肩、领巾与琴颈','单肩袈裟与护腕','分片胸甲与枪刃','交叠襟口与紫护臂','分格札甲、绑带与枪杆','冰蓝管线与分束毛领','斜胸甲和弓臂','星纹衣领与黑紫袍','象牙白披肩与杖','蓝灰裹巾与皮革','冷钢圆肩与星芒盾','骨甲、袖刃与飞刀带','深蓝礼带与白金法衣','古铜甲与绿色扣饰','星图披风与硬领','冷锻甲片与革带','浅金肩甲与日轮','蜡革肩片与护腕','兽皮毛束与猎装织带','翼鳞与红黑甲','破月胸甲与暗紫衬里','折扇白绸与红绒礼披','水墨衣襟与青玉扣','银翼叠甲与月白反光','蝠翼斗篷与莓红缎面']
def index():
 import re
 L=j(R/'ledger.json');summary=j(R/'audit.json');coverage=j(R/'coverage.json')
 check();verifyparent();build=candidate()
 assert summary['candidate']==build['identity'] and summary['identityRestored']==pin
 assert set(coverage)==set(L) and len(L)==54 and len(j(R/'attachment.json'))==4
 assert set(summary['actual'])==set(j(R/'plan.json')['allow'])=={k for u in L.values() for k in u['actual']}
 assert all(u['verification']=='OFFLINE_VERIFIED' and u['integration'] in ('retained',build['identity']) for u in L.values())
 reports=j(R/'resume.json')
 groups=['09F','18F','27F']
 def link(p,title):return f'<a href="{p}.png">{title}</a>'
 def links(prefix,nums=groups):
  return ' '.join(link(prefix+'-'+n,f'{int(n[:2])-8:02}–{n[:2]}') for n in nums)
 def gallery(prefix):
  return ''.join(f'<a href="{prefix}-{n}.png"><img loading="lazy" src="{prefix}-{n}.png" alt="{prefix}-{n}"></a>' for n in groups)
 html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
 <title>075 · 职业衣装审图</title>
 <style>body{background:#101a29;color:#dde5f0;margin:auto;padding:0 4vw 10vh;max-width:1320px;font:16px/1.7 "Microsoft YaHei",sans-serif}
 h1,h2,h3{color:#ffe6bb;font-weight:500}h2{padding-top:64px;border-top:1px solid #48607a}small,p{color:#b1c3da}
 a{color:#8bdded;text-decoration:none;padding:4px 5px}a:hover{color:#fff3d0;text-decoration:underline}nav{background:#101a29eb;position:sticky;top:0;padding:12px 0;z-index:2}img{width:100%;display:block}
 .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:13px}.card{background:#1c2b40;padding:14px;border-radius:7px}.card h3{margin:0}.card a{padding:3px}.card p{font-size:14px;margin:5px 0}details{padding:12px 0}summary{cursor:pointer;color:#ffe1a6}.note{border-left:3px solid #d79855;padding-left:15px}section{scroll-margin-top:90px}</style>
 <nav><a href="#a">立绘</a> · <a href="#b">战斗</a> · <a href="#c">重点复核</a> · <a href="#d">前后对照</a> · <a href="#e">逐套查看</a></nav>
 <h1>075　职业衣装审图</h1>
 <p>54 套 · 新立绘 47 · 新战斗 50 · 头饰 4 组　｜　离线候选回读，待人工审美确认</p>
 <div class="note">先看立绘与战斗总览。遇到问题只记编号、部位或姿态，例如「22F 肩甲」「07M 握枪」。M 男，F 女。点击图片查看原尺寸。对照左侧为父包。</div>"""
 html+=f'<h2 id="a">01　全职业立绘</h2>{link("reference","七套保留参考")} · {link("tiers","三阶缩图")} · {links("all")}{gallery("all")}'
 html+=f'<h2 id="b">02　战斗默认装配</h2><p>取代表姿态，使用序列化节点和默认武器。各格独立缩放。下方可按编号展开 289 组姿态。部分动作的头身位置依赖动画。</p>{links("battle")}{gallery("battle")}'
 html+='<h2 id="c">03　优先复核</h2>'
 issues=[
 ('头饰与发须','22、26 强制带发时可穿盔。06 面罩与浓须、27 帽檐与长发检查遮挡。没有改动显隐逻辑。','fit-22F','fit-27F'),
 ('前景与握点','03M 高领、05 与 07 枪刃和握点、17 杖与手、22F 缺独立肤色阴影。07 的手套或手部区域在本次肤色合成中保持固定色。','front'),
 ('体量与材质','留意 08 与 21 的毛领是否过于规则，22 与 26 的肩片是否显硬，24M 礼服能否与女圣者同阶。','tiers'),
 ('动作诊断','攻击、跳跃、受击等可能悬头、错位或遮挡武器。父包与候选抽查 44 组，装配 Alpha 和排序相同。05M、21F、22M、27F 有零权重顶点，预览采用节点位置。','rest')]
 for title,note,*plates in issues:html+=f'<details><summary>{title}</summary><p>{note}</p>'+''.join(f'<img loading="lazy" src="{p}.png" alt="{p}">' for p in plates)+'</details>'
 html+=f'<p>深肤、男须与女长辫　{links("alt")}</p>'
 html+='<h2 id="d">04　衣装改动</h2><p>仅列新增立绘，左 074-R1，右 075。每组 3 个职业。</p>'
 for i in range(3,28,3):html+=link('change-'+f'{i:02}F',f'{i-2:02}–{i:02}')+'　'
 html+='<h2 id="e">05　按编号查看</h2><p>点击头像查看整幅立绘。战斗使用保留的四首件或本轮新稿。武器替换和动画未实测。</p><div class="cards">'
 exceptions={}
 for id,u in L.items():
  i=int(id[:2]);u['design']=designs[i-1] if u['portrait'] else 'retained'
  u['review']='INTERNAL_ART_REVIEWED';u['runtime']='RUNTIME_NOT_TESTED'
  u['preserved']=dict(skin=[k for k in u['slots'][2:] if k],battleTint=u['tint'],defaultWeapons=u['defaults'],priorStatic=[] if u['portrait'] else list(filter(None,u['slots'][:2])),priorBattle=[] if u['battle'] else u['body'])
  u['issues']=[]
  if u['extra']:u['issues'].append(issues[0][1])
  if u['slots'][1] or u['pattern']=='02':u['issues'].append(issues[1][1])
  if i in (8,21,22,24,26):u['issues'].append(issues[2][1])
  if id[:2] in detached:u['issues'].append('序列化姿态头身接合需结合动画判断，见 rest.json 对照')
  if coverage[id]['zeroWeightFallback']:u['issues'].append(coverage[id]['zeroWeightFallback'])
  if id=='07F':u['issues'].append('S1:2678 左缘最高分辨率保护块，见 skip.json')
  if u['issues']:exceptions[id]=u['issues']
  u['views']=[id+'.png','pair-'+id+'.png','pose-'+id+'.png']
  im=Image.open(V/(id+'.png'));assert im.size==(1300,1300)
  im.resize((340,340),Image.Resampling.LANCZOS).save(V/('thumb-'+id+'.jpg'),quality=90)
  stat='新立绘' if u['portrait'] else '保留立绘';combat='新战斗' if u['battle'] else '保留战斗'
  html+=f"""<section class="card" id="{id}"><h3>{id}　{u['zh']}　T{u['tier']}</h3><small>{stat} · {combat} · {len(u['poses'])} 组</small>
  <a href="{id}.png"><img loading="lazy" src="thumb-{id}.jpg" alt="{id}"></a>{link('pair-'+id,'前后对照')} · {link('pose-'+id,'全部姿态')}
  <p>{designs[i-1] if u['portrait'] else '既有立绘参考'}<br>{u['classID']}　{u['root']}</p></section>"""
 html+='</div><p>候选 SHA-256　'+build['identity']+'</p></html>'
 files=sorted(set(re.findall(r'(?:href|src)="([^"#]+)"',html)))
 for f in files:
  with Image.open(V/f) as im:im.verify()
 (V/'index.html').write_text(html,encoding='utf8')
 put('ledger',L);put('exceptions',dict(priorities=issues,units=exceptions,isolated=[],failed=[]))
 effort=dict(newStatic=sum(bool(u['portrait']) for u in L.values()),newBattle=sum(bool(u['battle']) for u in L.values()),reviewed=54,newPoses=sum(len(u['poses']) for u in L.values() if u['battle']),allPoses=sum(len(u['poses']) for u in L.values()),rework=collections.Counter(v['rework'] for v in L.values()),methods=collections.Counter(v['method'] for v in L.values() if v['portrait']),attachments=4,attachmentRework=3,usageBytes=sum(p.stat().st_size for p in W.rglob('*') if p.is_file()),externalCalls=0,USD=0,elapsedSeconds=round((datetime.datetime.now()-datetime.datetime.fromisoformat(reports['started'])).total_seconds()))
 put('review',dict(identity=build['identity'],effort=effort,files=inputHashes([V/f for f in files]+[V/'index.html']),code=inputHashes([Path('scripts/task075.py'),Path('scripts/task075_art.py')]),internal='INTERNAL_ART_REVIEWED',human='PENDING_HUMAN',runtime='RUNTIME_NOT_TESTED'))
 print(effort,len(files))
 mark('consolidated review',None,status='COMPLETE',validation='OFFLINE_VERIFIED',drafts=47,battleDrafts=50,incomplete=[],isolated=[],review='artifacts/task075/review/index.html',decision='Human artistic review',recheck=r'.venv\Scripts\python.exe -B -X utf8 scripts\task075.py verify')
if __name__=='__main__' and sys.argv[1]=='index':index()
