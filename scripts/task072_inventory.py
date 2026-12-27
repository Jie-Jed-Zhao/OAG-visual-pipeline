"""Task072. Repository root, project Python -B. No save or production entrypoints."""
import sys,json,hashlib,subprocess,struct,collections,re,csv
from pathlib import Path
from collections import Counter,defaultdict
import UnityPy
if not __debug__:raise RuntimeError('assertions required')
out=Path('reports/task072')
out.mkdir(exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def j(p):return json.loads(Path(p).read_text('utf-8-sig'))
def write(n,v):
 p=out/(n+'.json')
 p.with_suffix('.tmp').write_text(json.dumps(v,ensure_ascii=False,indent=1 if n in ('resume','summary','special-characters') else None),'utf8')
 p.with_suffix('.tmp').replace(p)
cp=Path('artifacts/task070/package')
game=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
hist=j('reports/task023/inventory.json')
cov=j('reports/task043/coverage.json')
e=j('reports/checkpoint017/evidence.json')['verified']
head=subprocess.check_output(['git','rev-parse','HEAD','HEAD^'],text=True).split()
assert head==['4b5db0ad1220ae4af887658cdf03bdf9f61d731d','fddfb318183a0ac4dcbad9d7975c30fa378f8c66']
inputs={}
def verify(p,h=None):
 a=sha(p)
 if h:assert a==h,p
 inputs[str(p)]=a
 return a
for table,expected in [('fullPackage','1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11'),('originalSHA256','829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c')]:
 assert len(e[table])==6 and digest(json.dumps(e[table],sort_keys=True,separators=(',',':')).encode())==expected
 for n,h in e[table].items():
  verify((cp if table=='fullPackage' else game)/n,h)
  if table!='fullPackage':verify(Path('artifacts/task069/original' if n=='resources.assets' else 'artifacts/task029/installation/original')/n,h)
for n,h in hist['hashes'].items():assert inputs.get(str(game/n))==h or verify(game/n,h)
verify(game/'globalgamemanagers.assets',j('reports/task013/resources/sources.json')['globalgamemanagers.assets'])
for p in ['reports/task023/inventory.json','reports/task043/coverage.json','scripts/task023_inventory.py','scripts/task043_base.py','reports/checkpoint017/evidence.json','reports/task071/handoff.json']:verify(p)
outputs=[]
def save(phase,files,remaining):
 outputs.extend(out/f for f in files)
 write('resume',dict(task='Task072',commit_parent=head,inputs=inputs,completed=phase,remaining=remaining,validated='assertions passed through '+phase,limitations='Static metadata, aligned candidate pointers, mip0 only. No runtime or playability proof.',outputs={str(p):sha(p) for p in outputs+[Path(__file__)]},rerun=r'.venv\Scripts\python.exe -B -X utf8 scripts\task072_inventory.py'))
 print(phase,flush=True)
save('baseline',[],'A B C')
files={n:('R' if n.startswith('resources') else 'S'+n[12]) for n in hist['hashes']}
objs={};original={};classes={};groups=defaultdict(list)
scripts={i:o.read().m_ClassName for i,o in UnityPy.load((game/'globalgamemanagers.assets').read_bytes()).file.objects.items() if o.type.name=='MonoScript'}
for n,a in files.items():
 def load(folder):return {f'{a}:{i}':o for i,o in UnityPy.load((folder/n).read_bytes()).file.objects.items()}
 old=load(game);new=load(cp) if n in e['fullPackage'] else old
 assert old.keys()==new.keys() and not objs.keys()&new.keys()
 objs.update(new);original.update(old)
 for k,o in new.items():
  if o.type.name=='MonoBehaviour':
   s=o.parse_monobehaviour_head().m_Script
   if s.m_FileID and o.assets_file.externals[s.m_FileID-1].path.endswith('globalgamemanagers.assets'):
    c=scripts[s.m_PathID];classes[k]=c;groups[c].append(k)
# Reuse only Task023 pure metadata functions and class schema.
q=Path('scripts/task023_inventory.py').read_text('utf-8-sig')
exec(q[q.index('def name'):q.index('assert hashes')]+q[q.index('def integer'):q.index("for k in groups['Face']:")]+q[q.index('def union'):q.index('def stats')]+q[q.index('def path'):q.index('sprites={}')]+q[q.index('buckets='):q.index("for c in ['Hair'")])
print(files,len(rows),len(objs),{k:len(v) for k,v in buckets.items()})
def refs(k):
 b=objs[k].get_raw_data();n=len(objs[k].assets_file.externals)
 for p in range(32,len(b)-11,4):
  f,i=struct.unpack_from('<iq',b,p)
  if i>0 and 0<=f<=n:
   v=ptr(k,p)
   if v in objs:yield [p,v,classes.get(v,objs[v].type.name),name(v)]
assert set(rows)=={k for k,r in hist['rows'].items() if r['category']=='Class'}
assert all(hist['rows'][k]==r for k,r in rows.items())
assert all(t==hist['trees'][g] for g,t in trees.items()) and managers==hist['managers']
assert set(groups['BaseWeapon'])==set(hist['weaponObjects'])
assert set(array('S2:8021',11864)[0])==set(rows)
dbchars=array('S2:8021',44)[0]
assert all(classes[k]=='Character' for k in dbchars)
folder=game/'StreamingAssets/aa/StandaloneWindows64'
tables={}
for pat in ['*chinese*','*english*','*shared*']:
 path0,=folder.glob(pat);verify(path0)
 for o in UnityPy.load(path0.read_bytes()).objects:
  if o.type.name=='MonoBehaviour':tables[o.peek_name()]=o.get_raw_data()
def string(b,p):return b[p+4:p+4+integer(b,p)].decode()
def local(k):
 b=objs[k].get_raw_data();p=skip(b,skip(b,28));t=string(b,p);p=skip(b,p)
 if t.startswith('GUID:'):
  n,=[n[:-12] for n,v in tables.items() if n.endswith(' Shared Data') and t[5:].encode() in v]
  i=b[p:p+8]
 else:
  n=t;keyname=string(b,p+8);z=tables[n+' Shared Data'];u=z.index(struct.pack('<i',len(keyname))+keyname.encode());i=z[u-8:u]
 def value(n):
  z=tables[n];assert z.count(i)==1,(n,i)
  return string(z,z.index(i)+8)
 return [n,i.hex(),value(n+' Shared Data'),value(n+'_zh'),value(n+'_en')]
equipment={}
for t in ('BaseWeapon','BaseArmor','BaseAccessoir','BaseEquipmentTemplate'):
 for k in groups[t]:
  b=objs[k].get_raw_data()
  rr=[(p,v) for p,v,c,n in refs(k) if c=='Sprite']
  p,v=rr[0]
  item=equipment[k]=dict(type=t,name=name(k),icon=v,offset=p,links=[x for x in refs(k) if x[2] in ('BaseWeapon','ObjectRequirements','CharacterClass','BaseArmor')])
  if t=='BaseWeapon':
   options=[]
   for u in range(len(b)-100,len(b)-19,4):
    if not 1<=integer(b,u)<=5:continue
    try:a,w=array(k,u);d,w=array(k,w)
    except (AssertionError,IndexError,struct.error):continue
    if w==len(b)-12 and all(s in objs and objs[s].type.name=='Sprite' for s in a+d):options.append((u,a,d))
   (u,a,d),=options
   item.update(arrayOffset=u,main=a,off=d)
  item['otherCandidates']=[[q,v] for q,v in rr[1:] if v not in item.get('main',[])+item.get('off',[])]
print('icon deltas',Counter(r['offset']-skip(b,skip(b,skip(b,28))) for k,r in equipment.items() for b in [objs[k].get_raw_data()]))
routes=j('artifacts/task043/r1/routes.json')
for n in ('routes','requirements','links'):verify('artifacts/task043/r1/'+n+'.json')
relationships={}
for k,t in classes.items():
 if t in ('Trainer','ClassRequirement','CharacterTemplate','Character','CharactersDB','GeneralRequirement','ClassBook') or 'Tree' in t or k in rows or k in routes['inbound']:
  rr=[x for x in refs(k) if x[2] in ('CharacterClass','ClassRequirement','ClassBook','ObjectRequirements','BaseWeapon','Character','Trait') or 'Tree' in x[2]]
  if rr:relationships[k]=[t,name(k),rr]
def follow(k,depth):
 return [[p,v,t,n,follow(v,depth-1) if depth and 'Requirement' in t else []] for p,v,t,n in refs(k) if v in classes and v!=k]
requirements=j('artifacts/task043/r1/requirements.json')
for k,r in rows.items():
 n=r['name'];r['label']=local(k)
 r['requirements']=[[v,follow(v,3)] for p,v,t,z in refs(k) if t=='ObjectRequirements']
 assert r['requirements']==requirements[n]
 r['trainers']=[v for v,(t,z,rr) in relationships.items() if t=='Trainer' and any(x[1]==k for x in rr)]
 assert sorted(map(name,r['trainers']))==sorted(cov[n]['trainers'])
 for sex,g in zip('MF',r['roots']):
  h=cov[n][sex];d=trees[g]
  assert h['slots']==[i for i,s in enumerate(r[sex]) if s] and h['body']==len(d['parts']['body'])
  assert Counter(d['paths'][u].split('/')[1] for u,s in d['renderers'].items() if s in d['parts']['body'])==h['groups']
for k,(t,n,links) in routes['inbound'].items():
 assert links==[[p,z] for p,v,c,z in relationships[k][2] if c=='CharacterClass']
attachments={}
for r in rows.values():
 k=r['helmet']
 if k:
  b=objs[k].get_raw_data();p=skip(b,skip(b,28))
  a=hist['rows'][k];assert [ptr(k,p+i) for i in (0,12,40,52)]==a['roots']+a['F']+a['M']
  attachments[k]=dict(a,battle={g:describe(g)['renderers'] for g in a['roots'] if g})
write('inventory',dict(files=files,classes=rows,equipment=equipment,relations=relationships,attachments=attachments,db=['S2:8021',11864,44,dbchars]))
save('A',['inventory.json'],'B C')
# Phase B. Independent identity and consumer checks.
for k,r in equipment.items():
 assert all(p==r['offset']+8 for p,v in r['otherCandidates'])
static={s for r in rows.values() for g in 'MF' for s in r[g] if s}
parts={s for r in equipment.values() for s in r.get('main',[])+r.get('off',[])}
icons={r['icon'] for r in equipment.values()}
target=static|set.union(*buckets.values())|parts|icons|{s for r in rows.values() for s in r['icons'] if s}
for a in attachments.values():
 target.update(union(a['M']+a['F']+sum([list(z.values()) for z in a['battle'].values()],[])))
characters={}
for k in groups['Character']:
 rr=[x for x in refs(k) if x[2] in ('SpriteScriptableObject','CharacterClass','Face','Hair','Beard','BaseWeapon','BaseArmor','FaceExtra','Personality','Sprite')]
 rec=characters[k]=dict(name=name(k),refs=rr,db=k in dbchars)
 for p,v,t,n in rr:
  if t=='SpriteScriptableObject':
   s=ptr(v,len(objs[v].get_raw_data())-12);assert objs[s].type.name=='Sprite'
   rec['portrait']=[s,name(s)];target.add(s)
npc={}
for k,ch in [('S2:9064','S2:10937'),('R:19888','S2:9040')]:
 label=local(k);b=objs[ch].get_raw_data()
 npc[k]=dict(label=label,character=ch,token=string(b,skip(b,28)+4),sprites=[x for x in refs(k) if x[2]=='Sprite'])
 target.update(x[1] for x in npc[k]['sprites'])
print(npc,flush=True)
def occurrences(x):
 raw=x.encode();return [[k,objs[k].get_raw_data().find(raw)] for k,o in objs.items() if o.type.name in ('MonoBehaviour','TextAsset') and raw in o.get_raw_data()]
special=dict(characters=characters,npc=npc,aoLa=dict(matches=occurrences('奥拉'),exactLengthPrefixed=[n for n,b in tables.items() if struct.pack('<i',6)+'奥拉'.encode() in b],note='CharactersDB +9027 为莱奥拉子串。未定位观察角色。'),bishop=rows['S1:44440'],interpretation='Daryl、艾莉莎有专属静态候选和常规组件。固定记录分别指弓手、法师。实机职业、转职、显示开关及专属服装分层未证。需同角色职业页与立绘、战斗对照。')
write('special-characters',special)
slots={};renderers={};external={};materials=Counter()
for g,d in managers.items():
 for u in d['main']+d['off']:
  slots[u]=array(u,32)[0]
  assert all(not v or objs[v].type.name=='SpriteRenderer' for v in slots[u])
 for u,s in trees[g]['renderers'].items():
  v=objs[u].read()
  mats=[ref(u,m) for m in v.m_Materials];materials.update(mats)
  renderers[u]=[s,trees[g]['paths'][u],u in trees[g]['skinned'],mats,v.m_SortingOrder,[round(getattr(v.m_Color,i),4) for i in 'rgba']]
for k,o in objs.items():
 if o.type.name=='SpriteRenderer' and k not in renderers:
  v=o.read();s=ref(k,v.m_Sprite)
  if s in target:external[k]=[s,ref(k,v.m_GameObject),name(ref(k,v.m_GameObject))]
print('materials',materials,flush=True)
# Cross-check all mapped script types for candidate consumers (4-byte aligned PPtrs).
focus=target|set(rows)|set(groups['ClassRequirement'])|set(groups['BaseWeapon'])|set(dbchars)
incoming={}
for k,t in classes.items():
 b=objs[k].get_raw_data()
 if len(b)<44:continue
 matches=[]
 for m in re.finditer(rb'(?=(.{4}.{2}\x00{6}))',b[32:],re.S):
  if m.start()%4:continue
  f,i=struct.unpack('<iq',m[1])
  if i and 0<=f<=len(objs[k].assets_file.externals):
   v=key(k,f,i)
   if v in focus:matches.append([32+m.start(),v])
 if matches:incoming[k]=[t,name(k),matches]
from PIL import Image,ImageDraw
from UnityPy.helpers.MeshHelper import MeshHandler
import texture2ddecoder
atlases={};metadata={};bytex=defaultdict(list)
def rd_for(k,s,source):
 a=ref(k,s.m_SpriteAtlas)
 if not a:return a,s.m_RD
 key0=(a,id(source))
 if key0 not in atlases:atlases[key0]=dict(source[a].read().m_RenderDataMap)
 return a,atlases[key0][s.m_RenderDataKey]
for k in sorted(target):
 s=objs[k].read();a,rd=rd_for(k,s,objs);tid=ref(a or k,rd.texture)
 assert tid in objs and objs[tid].type.name=='Texture2D'
 bytex[tid].append(k)
 metadata[k]=dict(name=s.m_Name,atlas=a,texture=tid,size=[round(s.m_Rect.width),round(s.m_Rect.height)],packing=(rd.settingsRaw>>2)&15,objectChanged=objs[k].get_raw_data()!=original[k].get_raw_data())
neighbors=defaultdict(list)
for k,o in objs.items():
 if o.type.name=='Sprite' and k not in target:
  s=o.read();a,rd=rd_for(k,s,objs);tid=ref(a or k,rd.texture)
  if tid in bytex:neighbors[tid].append(k)
print('textures',len(bytex),Counter((objs[t].read().m_TextureFormat,objs[t].read().m_StreamData.path) for t in bytex),flush=True)
# Task024 mesh-masked mip0. Only record hashes, no pixel exports.
def masked(k,source,img):
 obj=source[k];s=obj.read();a,rd=rd_for(k,s,source)
 assert ref(a or k,rd.texture)==metadata[k]['texture'] and not (rd.settingsRaw>>2)&15
 w,h=round(s.m_Rect.width),round(s.m_Rect.height)
 x=round(rd.uvTransform.y-w*s.m_Pivot.x);y=round(rd.uvTransform.w-h*s.m_Pivot.y)
 mesh=MeshHandler(s.m_RD,obj.version);mesh.process()
 vertices=[(vx*s.m_PixelsToUnits+w*s.m_Pivot.x,vy*s.m_PixelsToUnits+h*s.m_Pivot.y) for vx,vy,_ in mesh.m_Vertices]
 mask=Image.new('L',(w,h));draw=ImageDraw.Draw(mask)
 for group in mesh.get_triangles():
  for tri in group:draw.polygon([vertices[i] for i in tri],fill=255)
 tile=Image.composite(img.crop((x,y,x+w,y+h)),Image.new('RGBA',(w,h)),mask).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 return digest(tile.tobytes()),len(vertices),bool(tile.getbbox())
for tid,ks in bytex.items():
 t=objs[tid].read();stream=t.m_StreamData;n=stream.path
 assert objs[tid].get_raw_data()==original[tid].get_raw_data()
 assert n in e['fullPackage']
 if t.m_TextureFormat!=12 or any(metadata[k]['packing'] for k in ks):
  def streamhash(folder):
   with (folder/n).open('rb') as f:
    f.seek(stream.offset);return digest(f.read(stream.size))
  match=streamhash(cp)==streamhash(game)
  for k in ks:metadata[k]['streamEqual']=match
  if t.m_TextureFormat!=12:continue
 for source,folder0,field in [(original,game,'A'),(objs,cp,'CP')]:
  with (folder0/n).open('rb') as f:
   f.seek(stream.offset);raw=f.read(stream.size)
  img=Image.frombytes('RGBA',(t.m_Width,t.m_Height),texture2ddecoder.decode_bc3(raw,t.m_Width,t.m_Height),'raw','BGRA')
  for k in ks:
   m=metadata[k]
   if m['packing']:continue
   m[field],m['vertices'+field],m['visible'+field]=masked(k,source,img)
changed={k for k,m in metadata.items() if m.get('A')!=m.get('CP')}
print('changed',len(changed),'unknown',len([m for m in metadata.values() if 'CP' not in m]),flush=True)
assert all(m.get('streamEqual') or 'CP' in m for m in metadata.values())
assert set(groups['WeaponAppaeranceUI'])>=slots.keys()
print('unbound',[(k,ptr(k,0),name(ptr(k,0)),array(k,32)[0]) for k in set(groups['WeaponAppaeranceUI'])-slots.keys()])
print('mat',[(k,name(k)) for k in materials])
portraitUI={}
for k in groups['PortraitUI']:
 links=[[p,v,ptr(v,0),name(ptr(v,0)),ptr(v,88)] for p,v,t,n in refs(k) if t=='Image' and len(objs[v].get_raw_data())>=100 and ptr(v,88) in static]
 assert set(x[-1] for x in links)==set(rows['S1:44452']['F'])
 portraitUI[k]=links
assert len(portraitUI)==8
write('consumers',dict(portraitUI=portraitUI,materials={k:name(k) for k in materials},unboundWeaponUI={k:[ptr(k,0),name(ptr(k,0)),array(k,32)[0]] for k in set(groups['WeaponAppaeranceUI'])-slots.keys()}, sprites=metadata,neighbors=neighbors,managers=managers,slots=slots,rendererFields=['sprite','path','skin','materials','order','rgba'],renderers=renderers,external=external,alignedCandidates=incoming,roots={g:dict(name=t['name'],parts=t['parts'],ids=list(t['renderers'])) for g,t in trees.items()}))
save('A B',['special-characters.json','consumers.json'],'C')
# Phase C. Unit choices are planning assumptions, separate from observations.
assert len(static)==sum(bool(s) for r in rows.values() for g in 'MF' for s in r[g])
assert len(buckets['body'])==sum(len(t['parts']['body']) for t in trees.values())
assert sum(map(len,buckets.values()))==len(set.union(*buckets.values()))
assert not parts&(static|icons|set.union(*buckets.values()))
for p in ['artifacts/task029/final/verification.json','artifacts/task030/verification.json','artifacts/task032/check.json','reports/task043/summary.json','reports/task044/summary.json','reports/task064/after.json','scripts/task024_assemble.py','docs/checkpoint-011.md','docs/checkpoint-012.md','docs/checkpoint-014.md','docs/task064.md']:verify(p)
assert j('reports/task064/after.json')['companion64']==sha(cp/'resources.assets')
articles={'R:3709':'artifacts/task030/verification.json','R:2870':'artifacts/task032/check.json','R:3120':'reports/task043/summary.json','R:3001':'reports/task044/summary.json'}
assert changed&static==set(articles)
assert changed&parts==set(j(articles['R:3709'])['changed'])&parts=={'S2:1484','S2:1774','S2:1390'}
assert changed==set(articles)|(buckets['body']&changed)|(parts&changed)
assert {k for k,m in metadata.items() if m['objectChanged']}=={'R:3001'}
units={};matrix=[];used=defaultdict(set);finger=defaultdict(list);poses={}
for k,r in rows.items():
 for sex,g in zip('MF',r['roots']):
  s=r[sex];t=trees[g];a=managers[g];body=set(t['parts']['body'])
  tint=union(t['renderers'][u] for u in a['base']+a['shade'])&body
  art=s[0] in articles
  if art:assert body&changed==body&set(j(articles[s[0]])['changed'])
  else:assert not body&changed
  assert not tint&changed
  bypose=defaultdict(set)
  for u,v in t['renderers'].items():
   if v in body:bypose[t['paths'][u].split('/')[1]].add(v)
  poses[g]={p:[len(ids),len(ids&changed)] for p,ids in bypose.items()}
  for v in body:
   m=metadata[v];finger[(*m['size'],m['CP'])].append(v)
  for v in body|union(s):used[metadata[v]['texture']].add(g)
  pattern=''.join(str(i) for i,v in enumerate(s) if v)
  # One reference unit = a standard integrated clothing pair of portrait and pose work for one sex.
  score=1+0.25*bool(s[1])+0.25*bool(r['helmet'])+0.25*(len(body-tint)>45)+0.25*(len(bypose)>5)+0.25*(pattern=='02')
  units[g]=dict(classID=k,sex=sex,status='accepted sample' if art else 'unchanged',articleEvidence=articles.get(s[0]),pattern=pattern,front=s[1],attachment=r['helmet'],skinControls=sorted(tint),changed=sorted(body&changed),poses=poses[g],points=0 if art else score)
  matrix.append(dict(id=k,name=r['name'],zh=r['label'][3],sex=sex,root=g,pattern='s'+pattern,main=s[0],staticChanged=int(art),body=len(body),changed=len(body&changed),tint=len(tint),skinRenderers=len(t['skinned']),poseGroups=len(bypose),attachment=r['helmet'],defaults=' '.join(t['parts'].get('weapon',[])),points=units[g]['points']))
with (out/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(matrix[0]));writer.writeheader();writer.writerows(matrix)
kits=defaultdict(list);freq=Counter()
for k,d in equipment.items():
 if 'main' in d:
  kits[(tuple(d['main']),tuple(d['off']))].append(k);freq.update(d['main']+d['off'])
def groupsby(seq):
 d=defaultdict(list)
 for v in seq:d[tuple(trees[v]['parts'].get('weapon',[]))].append(v)
 return [[list(k),sorted(v)] for k,v in d.items()]
repeat=[sorted(v) for v in finger.values() if len(v)>1]
connected=[]
for (a,b),ids in kits.items():
 ids=set(ids);ss=set(a+b)
 for prior in connected[:]:
  if ss&prior[0]:
   connected.remove(prior);ss.update(prior[0]);ids.update(prior[1])
 connected.append((ss,ids))
assert sum(len(ss) for ss,ids in connected)==len(parts)
print('weapon networks',len(connected),[(len(ss),len(ids)) for ss,ids in connected if len(ids)>2])
write('production-units',dict(weaponRegression=[sorted(ids) for ss,ids in connected],clothing=units,weaponKits=[dict(main=a,off=b,items=ids) for (a,b),ids in kits.items()],defaultRegression=groupsby(managers),sharedParts={s:n for s,n in freq.items() if n>1},sharedTextures={k:sorted(v) for k,v in used.items() if len(v)>1},exactBodyPairs=sorted(repeat)))
todo=[r for r in matrix if not r['staticChanged']]
summary=dict(objects=len(objs),scriptMapped=len(classes),classes=len(rows),roots=len(managers),sex={g:dict(static=sum(bool(s) for r in rows.values() for s in r[g]),patterns=Counter(v['pattern'] for v in matrix if v['sex']==g),body=sum(v['body'] for v in matrix if v['sex']==g)) for g in 'MF'},buckets={k:len(v) for k,v in buckets.items()},renderers=len(renderers),skinned=sum(r[2] for r in renderers.values()),tint=sum(v['tint'] for v in matrix),equipment=Counter(r['type'] for r in equipment.values()),icons=len(icons),weaponNetworks=len(connected),weaponKits=len(kits),weaponParts=len(parts),sharedWeaponParts=sum(n>1 for n in freq.values()),changedParts=sorted(parts&changed),sharedTextures=sum(len(v)>1 for v in used.values()),textures=len(used),bodyRepeats=len(repeat),changed=len(changed),pixelChecks=sum('CP' in m for m in metadata.values()),streamChecks=sum('CP' not in m for m in metadata.values()),remaining=dict(units=len(todo),front=sum('1' in v['pattern'] for v in todo),body=sum(v['body'] for v in todo),tint=sum(v['tint'] for v in todo),points=sum(v['points'] for v in todo)),validations=['CP017 and original SHA256','DB array and historical class rows, roots, managers, groups, requirements, trainers','disjoint buckets, unique static and body assignments','mesh masked mip0 or unchanged stream','article body change sets vs 030 032 043 044, companion vs 064'])
assert len(matrix)==54 and len(units)==54 and len(todo)==50
assert all(set(m['weapons'])<=set(trees[g]['renderers']) for g,m in managers.items())
assert all(npc[k]['token']==npc[k]['label'][2] for k in npc)
assert all(s in metadata for r in rows.values() for s in r['icons'] if s)
print(summary,flush=True)
write('summary',summary)
save('A B C',['coverage.csv','production-units.json','summary.json'],'See docs/task072.md for limits and next objective')
