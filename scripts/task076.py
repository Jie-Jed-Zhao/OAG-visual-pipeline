"""Offline Task076 only. Run separate stages at project root."""
import task075 as a
from task073 import *
from PIL import ImageOps
import csv,datetime,math
t=a.t
W=Path('artifacts/task076');R=Path('reports/task076');D=W/'art';P=W/'package';V=W/'review';Q=W/'work'
Y=Path('reports/task075');parent=Path('artifacts/task075/package')
B=j(Y/'build.json')['files'];pin='66349412f7cffe03e53d13ebbabd6f6121ee0d1256f8e97d112f41897a134c1c'
old=j(Y/'ledger.json');fp=j(Y/'fingerprints.json')['after']
groups={'A':'04 25','B':'05 16 18 19','C1':'08 17 21','C2':'23 26 27'}
classes='04 05 08 16 17 18 19 21 23 25 26 27'.split()
units=[c+s for c in classes for s in 'MF']
issues=dict(zip(classes,'拳士过于素朴|紫钢胸甲过简|毛领遮弱单调胸甲|铜甲暗哑|男女钢色和围巾不一|金甲泛塑料光|大领欠层次与威仪|猎装工艺欠缺|暗甲层次不足|衣袍欠宗师感|银甲平白简单|披肩与衣料缺层次'.split('|')))
def verifyparent():
 assert pin==identity(B)==j(Y/'audit.json')['candidate']==j(Y/'resume.json')['latestIntegration']
 assert {p.name:digest(p) for p in parent.iterdir()}==B
 assert all(h==B[n] for n,h in F.items() if n not in [res,'sharedassets1.assets.resS'])
def mark(step,nxt,**kwargs):
 d=j(R/'resume.json') if (R/'resume.json').exists() else dict(task='076',baseline=identity(F),parent=pin,history=[],work={},isolated=[],runtime='RUNTIME_NOT_TESTED',art='PENDING_HUMAN',paths=[str(v) for v in [D,W/'patch',P,V,R/'ledger.json',R/'plan.json']])
 d['history'].append([a.now(),step]);d.update(kwargs,next=nxt,command=r'.venv\Scripts\python.exe -B -X utf8 scripts\task076.py '+nxt if nxt else None)
 put('resume',d);print(step,flush=True)
for k in 'W R D P V parent B pin verifyparent mark'.split():setattr(a,k,globals()[k])
t.reports=R;t.review=V
def setup():
 for p in (W,V,R,D,Q):p.mkdir(parents=True,exist_ok=True)
 assert not (R/'ledger.json').exists()
 (W/'.gitignore').write_text('*\n')
 check();verifyparent()
 prev=j(Y/'input.json')['parent']
 assert identity(prev)=='995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8'
 assert prev=={p.name:digest(p) for p in Path('artifacts/task074-r1/package').iterdir()}
 put('input',dict(CP017=F,parent=B,previous=prev,installed=A,backup=A,identities=list(map(identity,[F,B,prev,A])),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),time=a.now()))
 a.load(parent);L={};refs={};cov={r['root']:r for r in csv.DictReader(open('reports/task072/coverage.csv',encoding='utf-8-sig'))}
 assert len(cov)==54 and set(j(Y/'audit.json')['actual'])==set(j(Y/'plan.json')['allow'])
 for i,u in old.items():
  key=u['classID'];row=data[key];g=u['root'];r=a.roots[g]
  assert i==u['id'] and u['integration'] in [pin,'retained']
  assert [a.pointer(key,row['offset']+12*z) for z in range(13)]==row['roots']+[row['helmet']]+row['M']+row['F']+row['icons']
  assert row['roots']['MF'.index(i[-1])]==g and row[i[-1]]==u['slots'] and cov[g]['main']==u['slots'][0] and cov[g]['id']==key
  assert r['parts'].get('weapon',[])==u['defaults'] and r['parts']['body']==u['body']
  for rid in r['ids']:
   v=a.rend[rid][0];pt=o(rid).read().m_Sprite
   assert (pt.m_PathID==0 and not v) or (pt.m_PathID and pt.m_PathID==int(v.split(':')[1]) and (o(rid).assets_file is o(v).assets_file if not pt.m_FileID else Path(o(rid).assets_file.externals[pt.m_FileID-1].path).name==t.streams[v.split(':')[0]].name[:-5])),rid
  if i not in units:continue
  assert set(u['battle'])==set(u['body'])-set(u['tint'])
  for k in filter(None,u['slots']+u['extra']):assert sha(tile(k).tobytes())==fp[k][0]
  v={k:u[k] for k in 'classID name zh sex tier pattern root slots poses attachment extra tint defaults body'.split()}
  v.update(id=i,parent=pin,human=issues[i[:2]],portrait=u['slots'][:1],battle=[],staticStatus='pending',battleStatus='pending',rework=0,review='pending',integration='pending',batch=next(k for k,n in groups.items() if i[:2] in n))
  L[i]=v;refs[i]=dict(classOffset=row['offset'],rendererIDs=r['ids'],manager=cons['managers'][g],attachment=a.hats.get(row['helmet']))
 put('ledger',L);put('references',refs)
 mark('six-file inputs, class and renderer check','survey',incomplete=units,work=dict(static='survey',battle='survey',weapon='pending',integration='pending',verification='pending',review='pending'))
 survey()
def survey():
 a.load(parent);parts={};logs=j(Y/'poses.json')
 for i in units:
  u=old[i];idx=[];parts[i]=[]
  for k in u['battle']:
   im=tile(k);box=im.getbbox()
   if box:idx.append((channel(im).histogram()[255],k))
  for _,k in sorted(idx,reverse=True):
   parts[i].append(dict(sprite=k,name=a.sprites[k]['name'],renderers=[[x,a.rend[x][1]] for x in a.roots[u['root']]['ids'] if a.rend[x][0]==k]))
 put('parts',parts)
 for h in range(0,24,6):
  im=Image.new('RGB',(1380,6*122),'#344457');dr=ImageDraw.Draw(im)
  for r,i in enumerate(units[h:h+6]):
   for c,info in enumerate(parts[i][:15]):
    k=info['sprite'];s=tile(k);s=s.crop(s.getbbox());s.thumbnail((90,90))
    x=c*92;y=r*122;im.paste(flat(s),(x,y+20));dr.text((x,y),i+' '+str(c),fill='white',font=ImageFont.truetype('arial.ttf',15))
  im.save(Q/('parts'+str(h)+'.png'))
 for h in range(0,24,4):
  # 2x portrait design grid, 340 units. Zero at height 600.
  im=Image.new('RGB',(1360,800),'#495f77')
  for n,i in enumerate(units[h:h+4]):
   q=flat(a.still(old[i])).crop((0,535,1300,1300)).resize((680,400))
   d=ImageDraw.Draw(q,'RGBA')
   for x in range(0,340,20):
    d.line((x*2,0,x*2,400),fill=(255,255,255,55))
    d.text((x*2,0),str(x));d.text((x*2,386),str(x))
   for y in range(0,181,20):
    d.line((0,34+y*2,680,34+y*2),fill=(255,255,255,55));d.text((0,34+y*2),str(y));d.text((660,34+y*2),str(y))
   d.text((0,13),i)
   im.paste(q,(n%2*680,n//2*400))
  im.save(Q/('grid'+str(h)+'.png'))
 mark('source and parts maps','plan')
if __name__=='__main__' and sys.argv[1] in ['setup','survey']:globals()[sys.argv[1]]()
# Target only parts carrying the new material or structure. Indices in parts.json.
selection={
'04':([0,1,2,3,4,5,6],[0,1,2,3,4,6,7]),
'05':([],[]),
'08':([0,1,2,4,8,14],[0,1,2,3,8,14]),
'16':([0,1,3,4,8,9,12,13,14],[0,1,2,3,9,10,12,13,14]),
'17':([0,1,2,3,4,5,6,7,8,9,11,12],[0,1,2,3,4,5,6,7,8,9,10,11]),
'18':([],[]),
'19':([0,1,2,3,7,8,9,10,11,12,13,14],[0,1,2,3,7,8,9,10,11,12,13,14]),
'21':([0,1,2,3,11,12,14],[0,1,2,3,12,13,14]),
'23':([0,1,2,3,5,10,12],[0,1,2,3,4,10,12,14]),
'25':([0,1,2,3,4,5,10,11,12],[0,1,2,3,4,5,7,13]),
'26':([0,1,2,3,6,7,8,9,10,12],[0,1,2,3,7,8,9,11,13,14]),
'27':([0,1,2,3,5,6,7,8,9],[0,1,2,3,6,8,9,10,11,12,13])}
def plan():
 L=j(R/'ledger.json');parts=j(R/'parts.json');batches={};targets=[];protected=set();ind={};index={}
 for i,u in old.items():
  protected.update(u['defaults']+u['tint']+u['extra']+list(filter(None,u['slots'][1:])))
  if i not in units:protected.update([u['slots'][0]]+u['body']);continue
  v=L[i]
  if i[:2]=='17':
   v['portrait']=u['slots'][:2];protected.discard(u['slots'][1])
  sel=selection[i[:2]][i[-1]=='F']
  v['battle']=[parts[i][z]['sprite'] for z in sel]
  v['battleIndices']=sel
  ks=v['portrait']+v['battle'];targets.extend(ks);batches.setdefault(v['batch'],[]).extend(ks)
  index[i]={k:[r for r in a.roots[u['root']]['ids'] if a.rend[r][0]==k] for k in v['battle']}
  assert all(index[i].values()) and set(ks)<=set(u['actual'])
  assert all(k in fp for k in ks)
  if not sel:v.update(battleStatus='retained')
  v['scope']='static + battle' if sel else 'static only'
 for eq in a.inv['equipment'].values():protected.update(eq.get('main',[])+eq.get('off',[]))
 for obj,(kind,name,pairs) in cons['alignedCandidates'].items():
  for p,k in pairs:
   if k in targets or k in ['R:3073','R:3314','R:3477','R:3523','R:2859']:ind.setdefault(k,[]).append([obj,kind,p])
 assert not protected.intersection(targets) and len(set(targets))==len(targets)
 deps=inputHashes([Y/(n+'.json') for n in ['ledger','audit','plan','fingerprints','poses','build','input','resume','exceptions','revision']]+[R/(n+'.json') for n in ['parts','references','input']]+[Path('reports/task072')/n for n in ['consumers.json','inventory.json','coverage.csv','production-units.json','special-characters.json']])
 put('plan',dict(parent=pin,allow=sorted(targets),batches=batches,protected=sorted(protected),indirectCandidates=ind,battleRenderers=index,portraitUI=cons['portraitUI'],textures=sorted({a.sprites[k]['texture'] for k in targets}),dependencies=deps,time=a.now()))
 put('ledger',L)
 mark('prospective whitelist '+str(len(targets)),'paint',plan=digest(R/'plan.json'))
if __name__=='__main__' and sys.argv[1]=='plan':plan()
def paint(ids,redo=False):
 from task076_art import draw
 L=j(R/'ledger.json');a.load(parent);t.review=Q
 assert digest(R/'plan.json')==j(R/'resume.json')['plan']
 allowed=set(j(R/'plan.json')['allow'])
 for i in ids:
  u=L[i];assert i in units
  if u['staticStatus']!='pending' and not redo:continue
  if redo:
   assert u['rework']<2 and u['staticStatus']=='draft';u['rework']+=1
   for k in u['portrait']:
    dest=Q/(str(u['rework'])+'-'+a.art(k).name)
    if not dest.exists():shutil.copyfile(a.art(k),dest)
  for slot,k in enumerate(u['portrait']):
   base=tile(k);assert k in allowed and sha(base.tobytes())==fp[k][0]
   out=draw(base,i,slot);assert diff(base.convert('RGB'),out.convert('RGB'))
   a.saveart(k,out)
  u.update(staticStatus='draft',staticHashes=inputHashes([a.art(k) for k in u['portrait']]))
  put('ledger',L)
  flat(a.still(u,draft=True)).crop((0,470,1300,1300)).resize((640,409)).save(Q/(i+'.png'))
  print(i,flush=True)
 d=j(R/'resume.json')['work'];pend=[k for k,u in L.items() if u['staticStatus']=='pending']
 d['static']=dict(done=[i for i in units if i not in pend],pending=pend)
 mark('static '+','.join(ids),'paint' if pend else 'adapt',work=d)
if __name__=='__main__' and sys.argv[1] in ('paint','revise'):paint([i for i in units if not sys.argv[2:] or i[:2] in sys.argv[2:] or i in sys.argv[2:]],sys.argv[1]=='revise')
def adapt():
 from task076_art import battle
 a.load(parent);L=j(R/'ledger.json');targets=set(j(R/'plan.json')['allow'])
 assert digest(R/'plan.json')==j(R/'resume.json')['plan']
 for i,u in L.items():
  assert u['staticStatus']=='draft'
  if u['battleStatus']!='pending':continue
  for n,k in zip(u['battleIndices'],u['battle']):
   im=tile(k);assert k in targets and sha(im.tobytes())==fp[k][0]
   out=battle(im,i,n);assert diff(im.convert('RGB'),out.convert('RGB')),k
   a.saveart(k,out)
  u.update(battleStatus='draft',battleHashes=inputHashes([a.art(k) for k in u['battle']]))
  put('ledger',L);print(i,flush=True)
 d=j(R/'resume.json')['work'];d['battle']='178 drafts';mark('combat adaptation','integrate',work=d,artHashes=inputHashes(D.glob('*.png')))
if __name__=='__main__' and sys.argv[1]=='adapt':adapt()
# Scope the shared codec to the immediate parent. BC3 has separate color and alpha halves.
def allowed(ns,alias,tid,ks,size,base):
 desired=base.copy();active=Image.new('L',size);protected=Image.new('L',size);meta={}
 for k in sorted(ks):
  raw=tile(k);im=a.imagefile(a.art(k));rd=t.records[k];xy=tuple(rd['translation'])
  assert sha(raw.tobytes())==fp[k][0] and rd['texture']==tid and not diff(channel(raw),channel(im)),k
  delta=ImageChops.difference(raw.convert('RGB'),im.convert('RGB'))
  changed=a.white(ImageChops.lighter(ImageChops.lighter(*delta.split()[:2]),delta.split()[2]))
  m=ImageOps.flip(ImageChops.multiply(safe(im),changed))
  assert m.getbbox(),k
  desired.paste(ImageOps.flip(im),xy,m)
  active.paste(255,xy+tuple(v+w for v,w in zip(xy,m.size)),m)
  meta[k]=dict(uv=xy,size=raw.size,bbox=raw.getbbox(),pixels=m.histogram()[255],alpha=sha(channel(raw).tobytes()),input=fp[k][0],art=digest(a.art(k)))
 for k in ns['neighbours'][alias,tid]:
  mask=ns['meshmask'](k,size);box=mask.getbbox()
  if box:protected.paste(255,box,mask.crop(box))
 return desired,active,protected,meta
a.allowed=allowed
def integrate():
 st=j(R/'resume.json');assert digest(R/'plan.json')==st['plan'] and st['artHashes']==inputHashes(D.glob('*.png'))
 a.integrate()
 d=j(R/'resume.json')['work'];d['integration']=j(R/'build.json')['identity']
 mark('build recorded','verify',work=d)
def extraWeapon():
 k='R:2900';tex=o(a.sprites[k]['texture']).read();sd=tex.m_StreamData
 assert sd.path==res
 with t.streams['R'].open('rb') as f:
  f.seek(sd.offset);h=sha(f.read(sd.size))
 return dict(texture='R:545',stream=sd.path,offset=sd.offset,size=sd.size,format=tex.m_TextureFormat,sha=h,sprite=sha(o(k).get_raw_data()))
def verify():
 # Replay the same per-level guard and reversal checks as 075, binding 076 to 075 fingerprints.
 import inspect
 assert digest(R/'plan.json')==j(R/'resume.json')['plan']
 s=inspect.getsource(a.verification)
 s=s.replace("set(j('reports/task074-r1/audit.json')['after'])","set(previous076)").replace("prior=j('reports/task074-r1/audit.json')['after']","prior=previous076")
 s=s[:s.index(' assert all(before[k][0]')]+s[s.index(' actual={k for k,v in before.items()'):]
 s=s.replace("ks=u['portrait']+u['battle']+u['extra']","ks=u['portrait']+u['battle']").replace("u['attachmentStatus']='verified'","u['attachmentStatus']='retained'")
 a.previous076=fp
 exec(s,vars(a));a.verification()
 au=j(R/'audit.json');ff=j(R/'fingerprints.json')
 assert all(ff['before'][k]==v for k,v in fp.items())
 ws={k for e in a.inv['equipment'].values() for k in e.get('main',[])+e.get('off',[])}
 default=set(k for u in old.values() for k in u['defaults'])
 extra={}
 for tag,folder in [('parent',parent),('candidate',P)]:
  a.load(folder);extra[tag]=extraWeapon()
  extra[tag]['mage']=sha(o('R:3001').get_raw_data())
 assert extra['parent']==extra['candidate']
 narrative=[v['portrait'][0] for v in j('reports/task072/special-characters.json')['characters'].values() if 'portrait' in v]
 protected=set(j(R/'plan.json')['protected'])|set(narrative)|{'S1:1556','S1:1751','S1:2171','R:3001'}
 assert protected-set(fp)=={'R:2900'} and not protected.intersection(au['actual'])
 assert len(ws)==162 and len(default)==13 and set(au['actual'])==set(j(R/'plan.json')['allow'])
 au.update(controls=dict(priorFingerprints=len(fp),narrative=narrative,bald=['S1:1556','S1:1751','S1:2171'],weaponSprites=len(ws),defaults=sorted(default),weaponChanges=[],separateStream=extra,priorControls='075 unchanged except 076 allowlist',P0='CP017 via parent controls, bytes outside patch identical'),mips=[0,1,2,3,4])
 put('audit',au)
 d=j(R/'resume.json')['work'];d['verification']='OFFLINE_VERIFIED';mark('readback, weapon & historical controls','views',work=d,latestVerified=au['candidate'])
if __name__=='__main__' and sys.argv[1] in ['integrate','verify']:globals()[sys.argv[1]]()
def page(name,title,note,cells,cols,w,h):
 t.review=V;plate(name,title,note,cells,cols,w,h)
def views():
 a.candidate();L=j(R/'ledger.json')
 a.load(parent)
 for i in units:flat(a.still(L[i])).save(Q/('before-'+i+'.png'))
 a.load(P);skin={};alt=[];fit=[];grip=[]
 def ui(im):return im.crop((182,80,1012,1290))
 def read(i):return a.imagefile(V/(i+'.png')) if i in units else a.still(old[i])
 def caption(i):return i+' '+old[i]['zh']+'  T'+str(old[i]['tier'])
 for i,u in L.items():
  im=a.still(u);deep=a.still(u,skin=1);alternate=a.still(u,True)
  assert channel(im).tobytes()==channel(deep).tobytes()
  base=a.imagefile(Q/('before-'+i+'.png'));new=flat(im);new.save(V/(i+'.png'))
  pair=Image.new('RGB',(2600,1300));pair.paste(base);pair.paste(new,(1300,0));pair.save(V/('pair-'+i+'.png'),compress_level=3)
  crop=(0,850,1300,1300);z=ImageChops.difference(flat(im).crop(crop),flat(deep).crop(crop)).convert('L')
  skin[i]=dict(response=sum(z.histogram()[1:]),sameAlpha=True,tint=[k for k in u['slots'][2:] if k],front=u['slots'][1])
  alt.append((i,alternate.crop((8,147,1118,1300))))
  if u['extra']:
   for x,hat,hide,label in [(False,False,False,'无附件'),(False,True,False,'短发'),(True,True,False,'长发或须'),(False,True,True,'去发')]:
    fit.append((i+' '+label,a.still(u,x,hat,hide).crop((0,0,1170,1300))))
  if u['slots'][1]:
   grip+=[(i+' 短发',im),(i+' 长发或须',alternate)]
 put('skin',skin)
 page('fit','附件   /   银辉头盔与共用帽','强制组合压力检查。长发可能穿出头盔，显隐条件未知。',fit,4,306,340)
 page('grip','前景   /   长枪与法杖','05 枪柄、手与 17 的 01、0123 领片组合。',grip,4,322,322)
 page('alt','深肤与发须   /   回读','男 MH29、MB09，女 FH36。',alt,6,224,233)
 for n in [0,12]:
  page('overview'+str(1+n//12),'076    /    '+('拳士至骑士' if not n else '圣骑至魔巫女'),'候选实包回读   ·   同一脸型与照明   ·   附件另列',[(caption(i),read(i).crop((0,162,1138,1300))) for i in units[n:n+12]],4,332,332)
 for n in range(0,24,6):
  cells=[]
  for i in units[n:n+6]:
   for tag,img in [('075',a.imagefile(Q/('before-'+i+'.png'))),('076',read(i))]:
    cells.append((caption(i)+'   '+tag,img.crop((0,466,1300,1300))))
  page('changes'+str(1+n//6),'同框前后   /   每行一职，男、女各一对','左 075，右 076。全部来自六件包，未调色。',cells,4,402,258)
 lines=['07 05 08','10 17 27','09 20 21','13 16 26','12 14 23']
 for sex in 'MF':
  page('tiers'+sex,'缩图   /   位阶辨识   '+sex,'169 × 246   ·   视觉对照，非转职路线。',[(caption(k+sex),ui(read(k+sex))) for row in lines for k in row.split()],3,169,246)
 page('martial','拳士与剑术高手   /   UI 与缩图','337 × 491 与 169 × 246。同尺寸比较衣襟、褶线与系带。',[(caption(i),ui(read(i))) for i in ['04M','25M','04F','25F']],4,337,491)
 path=V/'martial.png';full=Image.open(path).convert('RGB');out=Image.new('RGB',(full.width,full.height+265),'#121f32');out.paste(full)
 for n,i in enumerate(['04M','25M','04F','25F']):out.paste(flat(ui(read(i))).resize((169,246),Image.Resampling.LANCZOS),(106+n*349,full.height))
 out.save(path)
 page('knight','18    /    钢色、皮革与围巾','上 075，下 076。保留男女不同剪裁。',[(i+'  '+tag,(a.imagefile(Q/('before-'+i+'.png')) if tag=='075' else read(i)).crop((0,405,1300,1300))) for tag in ('075','076') for i in ('18M','18F')],2,560,386)
 page('armor','材质   /   盾卫、骑士、圣骑与银辉','13 和 22 保留。检查钢、铜、金、银的暗面与反射。',[(caption(i),read(i).crop((24,454,1080,1300))) for k in ['13','16','18','19','26','22'] for i in [k+'M',k+'F']],4,352,282)
 page('magic','法系   /   领片、披肩与法帽','10 保留，17 与 27 重绘。末列戴帽。',[(caption(i),ui(a.still(old[i],hat=hat))) for sex in 'MF' for k,hat in [('10',False),('17',False),('27',False),('27',True)] for i in [k+sex]],4,264,385)
 page('spear','持枪与弓手   /   胸甲对照','07、09 保留。05 与 08 的前景与毛领不单独放大。',[(caption(i),read(i).crop((0,163,1100,1300))) for sex in 'MF' for k in ('07','05','08','09') for i in [k+sex]],4,300,310)
 d=j(R/'resume.json')['work'];d['review']='portraits';mark('static readback','poses',work=d)
def pad(im,w,h):
 im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);out=Image.new('RGBA',(w,h));out.alpha_composite(im,((w-im.width)//2,(h-im.height)//2));return out
def poses():
 L=j(R/'ledger.json');hist=j(Y/'poses.json');log={};pages=[];visual=[];active={};a.candidate()
 for src in [parent,P]:
  a.load(src);a.get.cache_clear();a.axes.cache_clear();a.skinlog.clear()
  for i,u in L.items():
   cells=[];hit=set()
   for n,pose in enumerate(hist[i]):
    im,order=a.battle(u,pose);assert order==hist[i][pose],(i,pose)
    h=sha(channel(im).tobytes());p=Q/(i+'-'+str(n)+'.png')
    if src==parent:
     im.save(p,compress_level=2);continue
    before=a.imagefile(p);assert before.size==im.size and sha(channel(before).tobytes())==h
    used=sorted(set(v[1] for v in order)&set(u['battle']));hit.update(used)
    change=bool(diff(flat(im),flat(before)))
    assert not change or used
    log.setdefault(i,{})[pose]=dict(size=im.size,alpha=h,order=order,used=used,change=change,parent=sha(before.tobytes()),candidate=sha(im.tobytes()))
    for tag,part in [('075',before),('076',im)]:
     cells.append((tag+' '+str(n+1)+' '+pose[-20:],pad(part,278,248)))
     if not n:pages.append((i+' '+tag,pad(part,212,200)))
    visual.append((i+' '+str(n+1),pad(im,154,138)))
   if src==P:
    assert hit==set(u['battle']),(i,hit)
    page('pose-'+i,i+'    /    '+u['zh'],'每对左 075，右 076。默认武器，序列化姿态。动画与头部动态未采样。',cells,4,278,248)
    if len(pages)==12:
     page('battle'+str(1+units.index(i)//6),'战斗   /   默认挂件','每对左 075，右 076。姿态内等比，头盔与法帽按示意装配。',pages,4,212,200);pages=[]
   print(i,end=' ',flush=True)
 for n in range(0,len(visual),48):page('states'+str(1+n//48),'战斗   /   全姿态检查','编号对应逐套战斗对照。离线姿态可能出现头身分离。',visual[n:n+48],8,154,138)
 put('poses',log);put('weights',a.skinlog)
 d=j(R/'resume.json')['work'];d['review']='static & battle readback';mark('pose comparison','weapons',work=d)
if __name__=='__main__' and sys.argv[1] in ['views','poses']:globals()[sys.argv[1]]()
def controls():
 a.candidate();a.load(P)
 L=j(R/'ledger.json');after=j(R/'fingerprints.json')['after'];atts={};masks={};p0={}
 for tag,seq in E['inventory'].items():
  for name in seq:
   key='S2:'+str({'B':7445,'H':7486,'F':7467}[tag[1]]+int(name[2:]))
   row=rows[key];ks=list(filter(None,row[name[0]]))
   assert ks and all(after[k]==fp[k] for k in ks if k in fp),(name,key,ks)
   p0[name]=[key,row['name'],ks]
 assert len(p0)==98
 keys={k for _,_,parts in p0.values() for k in parts}|set(E['bald'])
 refs={}
 for src0 in [cp,parent,P]:
  a.load(src0);ref={}
  for k in sorted(keys):
   img=tile(k);ref[k]=[sha(img.tobytes()),sha(channel(img).tobytes())]
  if refs:assert refs==ref
  refs=ref
 for i,u in L.items():
  if not u['slots'][2]:continue
  base=channel(tile(u['slots'][2]));mask=base.copy()
  if u['slots'][3]:mask=ImageChops.lighter(base,channel(tile(u['slots'][3])))
  for k in filter(None,u['slots'][:2]):mask=ImageChops.multiply(mask,ImageOps.invert(channel(tile(k))))
  masks[i]=dict(bounds=list(base.getbbox()),samples=sum(mask.histogram()[1:]))
  assert masks[i]==j(Y/'skinMasks.json')[i] and masks[i]['samples']
 for k in ('S1:44224','S1:44225'):
  h=a.hats[k];slots={r:ls for r,ls in j(R/'plan.json')['indirectCandidates'].items() if r in h['M']+h['F']}
  for v,ls in slots.items():
   for obj,kind,off in ls:
    if kind=='FaceExtra':assert a.pointer(obj,off)==v
    elif obj.split(':')[0] in t.files and kind=='Image':assert a.pointer(obj,off)==v
  for root,renderers in h['battle'].items():
   for r,v in renderers.items():
    pt=o(r).read().m_Sprite;assert pt.m_PathID==int(v.split(':')[1]) and after[v]==fp[v]
  atts[k]=dict(info=h,consumers=slots,classes=[i for i,u in L.items() if u['attachment']==k])
 put('controls',dict(attachments=atts,P0=p0,cp017ParentCandidate=refs,bald=E['bald'],masks=masks,notes='S3 entries are historical 072. Only R S1 S2 are included. Skin exposure count compares mask below garment only.'))
 for n in range(0,24,8):
  page('ui'+str(n//8+1),'正常尺度   /   337 × 491','076 六文件独立回读，沿用 074 的 UI 裁框。',[(i+' '+L[i]['zh'],a.imagefile(V/(i+'.png')).crop((182,80,1012,1290))) for i in units[n:n+8]],4,337,491)
 d=j(R/'resume.json')['work'];d['weapon']='89 / 75 / 162 / 74, 24 triptychs';d['review']='plates ready'
 mark('skin masks, P0, attachment and weapon evidence','index',work=d)
if __name__=='__main__' and sys.argv[1]=='controls':controls()
if __name__=='__main__' and sys.argv[1]=='weapons':
 for stage in ('scan','compare','parts'):
  subprocess.run([sys.executable,'-B','-X','utf8','scripts/task076_weapons.py',stage],check=True)
 mark('weapon chain and six families','controls')
if __name__=='__main__' and sys.argv[1]=='index':
 from task076_review import finish
 finish()
