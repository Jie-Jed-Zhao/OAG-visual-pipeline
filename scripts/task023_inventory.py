"""Task023. Read container metadata only. Run with project Python -B, assertions on."""
from pathlib import Path
import json,struct,hashlib,collections
import UnityPy
root=Path(__file__).resolve().parents[1] if '__file__' in globals() and __file__!='<stdin>' else Path.cwd()
def j(p):return json.loads((root/'reports'/ (p+'.json')).read_text('utf-8-sig'))
game=Path(j('task020/deployment-proposal')['target']).parent
scripts={s['identity']['path_id']:s['class_name'] for s in j('task006/d8db201baf524edc8fec83ed2f5c16cd/monoscripts')}
files={};objs={};classes={};groups=collections.defaultdict(list);hashes={}
for a,n in [('R','resources.assets')]+[('S'+str(i),f'sharedassets{i}.assets') for i in range(5)]:
 data=(game/n).read_bytes(); hashes[n]=hashlib.sha256(data).hexdigest()
 f=UnityPy.load(data).file;files[n]=a
 for i,o in f.objects.items():
  k=f'{a}:{i}';objs[k]=o
  if o.type.name=='MonoBehaviour':
   s=o.parse_monobehaviour_head().m_Script
   if s.m_FileID and f.externals[s.m_FileID-1].path.endswith('globalgamemanagers.assets'):
    c=scripts.get(s.m_PathID);classes[k]=c;groups[c].append(k)
def name(k):return objs[k].peek_name()
def key(k,f,i):
 if not i:return None
 a=files.get(Path(objs[k].assets_file.externals[f-1].path).name,'?') if f else k.split(':')[0]
 return f'{a}:{i}'
def ptr(k,p):return key(k,*struct.unpack_from('<iq',objs[k].get_raw_data(),p))

assert hashes['resources.assets']==j('task013/resources/sources')['resources.assets']
for x in j('task013/containers/sources'):
 if x['file'] in hashes:assert hashes[x['file']]==x['sha256']
assert hashlib.sha256((game/'globalgamemanagers.assets').read_bytes()).hexdigest()==j('task013/resources/sources')['globalgamemanagers.assets']
def integer(b,p):return struct.unpack_from('<i',b,p)[0]
def skip(b,p):return p+4+((integer(b,p)+3)//4)*4
def array(k,p):
 n=integer(objs[k].get_raw_data(),p);assert 0<=n<=500
 return [ptr(k,p+4+12*i) for i in range(n)],p+4+12*n
def ref(k,v):return key(k,v.m_FileID,v.m_PathID)
def walk(k):
 go=objs[k].read()
 for entry in go.m_Component:
  v=ref(k,entry.component);t=objs[v].type.name
  if t in ('Transform','RectTransform'):
   for child in objs[v].read().m_Children:
    yield from walk(ref(k,child.deref_parse_as_object().m_GameObject))
  yield v
def describe(k):
 cs=list(walk(k));rs={};counts=collections.Counter()
 for v in cs:
  t=classes.get(v) or objs[v].type.name;counts[t]+=1
  if t=='SpriteRenderer':rs[v]=ref(v,objs[v].read().m_Sprite)
 return dict(name=name(k),counts=dict(counts),renderers=rs)
managers={}
for k in groups['AppearanceManager']:
 d=dict(manager=k,hair=ptr(k,32),face=ptr(k,44));p=56
 for field in ['main','off','base','shade']:d[field],p=array(k,p)
 assert p+12==len(objs[k].get_raw_data())
 managers[ptr(k,0)]=d
rows={};trees={}
def add(k,c,m,f,roots,**extra):
 for s in m+f:
  if s:assert objs[s].type.name=='Sprite'
 for g in roots:
  if g and g not in trees:trees[g]=describe(g)
 rows[k]=dict(category=c,name=name(k),M=m,F=f,roots=roots,**extra)
for k in groups['CharacterClass']:
 b=objs[k].get_raw_data()
 # Anchor on adjacent Outfit references to known AppearanceManager owners.
 ps=[p for p in range(32,len(b)-155,4) if integer(b,p)==0 and ptr(k,p) in managers and ptr(k,p+12) in managers]
 assert len(ps)==1,(k,ps)
 p=ps[0];v=[ptr(k,p+i*12) for i in range(13)]
 assert not v[2] or classes[v[2]]=='FaceExtra'
 assert all(not s or objs[s].type.name=='Sprite' for s in v[11:])
 add(k,'Class',v[3:7],v[7:11],v[:2],offset=p,helmet=v[2],icons=v[11:])
for k in groups['Face']:
 b=objs[k].get_raw_data();p=skip(b,skip(b,skip(b,28)))
 m,q=array(k,p+16);f,q=array(k,q)
 assert q+4==len(b)
 add(k,'Face',m,f,[ptr(k,p)],gender=integer(b,p+12),tail=len(b)-q)
for k in groups['FaceExtra']:
 b=objs[k].get_raw_data();p=skip(b,skip(b,28));assert p+68==len(b)
 flags=[integer(b,p+i) for i in (24,28,32,36)];assert set(flags)<={0,1}
 add(k,'Extra',[ptr(k,p+52)],[ptr(k,p+40)],[ptr(k,p),ptr(k,p+12)],flags=flags)
for k in groups['Beard']:
 b=objs[k].get_raw_data();p=skip(b,skip(b,28));assert p+28==len(b)
 add(k,'Beard',[ptr(k,p+16)],[],[ptr(k,p+4)])
instances=j('task013/containers/instances')
for x in instances:
 if x['class'] not in ('Hair','HairDatabase'):continue
 k=files[x['file']]+':'+str(x['path_id']);d=x['fields']
 def link(v):return key(k,v['file_id'],v['path_id'])
 if x['class']=='HairDatabase':
  for field,c in [('AllHairs','Hair'),('AllBeards','Beard')]:assert sorted(map(link,d[field]))==sorted(groups[c])
  bald=link(d['BaldHair']);continue
 def hair(g):return list(map(link,d['FrontPortrait'+g]+[d['MiddlePortrait'+g]]+d['BackPortrait'+g]))
 add(k,'Hair',hair('Male'),hair('Female'),[link(d['HairPrefab'])],alternate=d['UseAlternateHead'],gender=d['HairGenderState'],frontBack=[len(d[a+'Portrait'+g]) for g in ['Male','Female'] for a in ['Front','Back']])
assert set(groups['Hair'])<=rows.keys()
heads=collections.Counter(tuple(files[v['file']]+':'+str(v['path_id']) for field,v in x['targets'].items() if field.startswith('Face')) for x in instances if x['class']=='PortraitUI')
assert len(heads)==1
h=list(next(iter(heads)));add('S2:11439','Head',h[:6],h[6:],[],instances=sum(heads.values()))
def union(xs):return set(xs)-{None}
def stats(rs):
 m,f,g=[union(v for r in rs for v in r[a]) for a in ['M','F','roots']]
 z=union(v for k in g for v in trees[k]['renderers'].values())
 return [len(rs),len(m),len(f),len(m&f),len(m|f),len(g),len(z),len(z|m|f)]
summary={c:stats([r for r in rows.values() if c in (r['category'],'All')]) for c in ['Head','Class','Hair','Face','Beard','Extra','All']}
print(summary)
def path(k,g):
 parts=[]
 while k and k!=g:
  parts.append(name(k))
  parent=objs[k].read().m_Component[0].component.deref_parse_as_object().m_Father
  k=ref(k,parent.deref_parse_as_object().m_GameObject) if parent.m_PathID else None
 return '/'.join(reversed(parts))
for g,d in managers.items():
 d['mounts']=[path(d[k],g) for k in ('hair','face')]
 d['weapons']=sorted(union(v for k in d['main']+d['off'] for v in array(k,32)[0]))
 tree=trees[g]
 skin={ptr(v,0) for v in walk(g) if classes.get(v)=='SpriteSkin'}
 tree['skinned']=[];tree['paths']={}
 for v in tree['renderers']:
  owner=ref(v,objs[v].read().m_GameObject)
  if owner in skin:tree['skinned'].append(v)
  tree['paths'][v]=path(owner,g)
assert set(managers)==set(g for x in rows.values() if x['category']=='Class' for g in x['roots'])
sprites={};textures={};atlases={}
for k in sorted(union([s for r in rows.values() for s in r['M']+r['F']]+[v for t in trees.values() for v in t['renderers'].values()])):
 s=objs[k].read();a=ref(k,s.m_SpriteAtlas);rd=s.m_RD
 if a:
  if a not in atlases:atlases[a]=dict(objs[a].read().m_RenderDataMap)
  rd=atlases[a][s.m_RenderDataKey]
 tid=ref(a or k,rd.texture)
 sprites[k]=[name(k),a,tid,(rd.settingsRaw>>2)&15]
 if tid and tid not in textures:
  tex=objs[tid].read()
  textures[tid]=[tex.m_TextureFormat,tex.m_MipCount,tex.m_StreamData.path]
buckets=collections.defaultdict(set)
for g,d in managers.items():
 tree=trees[g];tree['parts']=parts=collections.defaultdict(set)
 for v,s in tree['renderers'].items():
  if not s:continue
  pathparts=tree['paths'][v].split('/')
  tag=('weapon' if v in d['weapons'] or any(x.startswith('WeaponSlot') for x in pathparts) else 'support' if any(x.startswith('StatusEffects') for x in pathparts) or 'BattleCharacterPedestals' in pathparts or tree['paths'][v] in ('Shadow','WholeBody/Shadow') else 'head' if 'Head_Template' in pathparts else 'body')
  parts[tag].add(s);buckets[tag].add(s)
 tree['parts']={k:sorted(v) for k,v in parts.items()}
for c in ['Hair','Face','Beard','Extra']:
 buckets[c]=union(s for r in rows.values() if r['category']==c for g in r['roots'] if g for s in trees[g]['renderers'].values())
buckets['portrait']=union(s for r in rows.values() for s in r['M']+r['F'])
buckets['core']=set().union(*(v for k,v in buckets.items() if k not in ('weapon','support')))
print({k:len(v) for k,v in buckets.items()})
buckets={k:sorted(v) for k,v in buckets.items()}
assert set(buckets['core']).isdisjoint(buckets['weapon']+buckets['support'])
assert set(sprites)==set(buckets['core']+buckets['weapon']+buckets['support'])
assert all(d['mounts']==['WholeBody/Head/Hair','WholeBody/Head/Face'] for d in managers.values())
assert all(trees[g]['parts']['head']==buckets['head'] for g in managers)
assert sum(len(trees[g]['parts']['body']) for g in managers)==len(buckets['body'])
assert set(buckets['Face']) & set(buckets['Extra'])=={'S2:1139'}
assert all(sprites[v][3]==0 and textures[sprites[v][2]][0]==12 for v in buckets['core'])
def streams(ids):
 return dict(collections.Counter(textures[t][2] for t in sorted({sprites[v][2] for v in ids})))
examples={}
for k in ['R:18822','R:18813','S1:44461']:
 row=rows[k];g=row['roots'][0];tree=trees[g]
 still=union(row['M']+h[:3]+rows['S2:7487']['M']+rows['S2:7468']['M'])
 battle=union(tree['parts']['body']+tree['parts']['head']+list(trees['S2:3559']['renderers'].values())+list(trees['S2:3343']['renderers'].values()))
 assert not still&battle and still|battle<=set(buckets['core'])
 examples[k]=dict(portrait=sorted(still),battle=sorted(battle),streams=streams(still|battle),
  skinnedBody=[v for v in tree['skinned'] if tree['renderers'][v] in tree['parts']['body']])
print(streams(buckets['core']),[(k,len(v['portrait']),len(v['battle']),v['streams']) for k,v in examples.items()])
out=root/'reports/task023'
out.mkdir(exist_ok=True)
(out/'inventory.json').write_text(json.dumps(dict(examples=examples,coreStreams=streams(buckets["core"]),buckets=buckets,sprites=sprites,textures=textures,weaponObjects=groups['BaseWeapon'],hashes=hashes,summary=summary,bald=bald,rows=rows,trees=trees,managers=managers),ensure_ascii=False,indent=1),encoding='utf8')
