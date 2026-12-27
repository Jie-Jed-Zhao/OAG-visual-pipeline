"""Task078 A. Read-only component graph after the six-file baseline. Run from repository root."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, json, re, struct
import UnityPy

if not __debug__:
    raise RuntimeError('assertions required')
out = Path('reports/task078/components.json')
inputs = {}

def read(p, expected=None):
    path = Path(p)
    data = path.read_bytes()
    value = hashlib.sha256(data).hexdigest()
    assert expected is None or value == expected, path
    inputs[str(path)] = value
    return data

def report(n):
    return json.loads(read(f'reports/{n}.json').decode('utf-8-sig'))

cp = report('checkpoint018/evidence')['verified']
base = report('task078/baseline')
assert base['identity']['CP018'] == cp['identitySHA256'] and base['identity']['A'] == cp['originalIdentity']
assert cp['identitySHA256'] == '1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
assert cp['originalIdentity'] == '829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'
game, folder = Path(cp['destination']), Path('artifacts/task076/package')
assert game == Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
hist = report('task023/inventory')
known = report('task072/special-characters')['characters']
types = {x['name']: x for x in report('task013/metadata-expanded/types')}
db = report('task013/resources/sources')
instances = report('task013/containers/instances')
files = {'resources.assets':'R', **{f'sharedassets{i}.assets':f'S{i}' for i in range(5)}}
for scene in report('task013/containers/sources'):
    if scene['file'].startswith('level'):
        files[scene['file']] = 'L' + scene['file'][5:]
        hist['hashes'][scene['file']] = scene['sha256']
files.update(level0='L0',level4='L4')
mono = UnityPy.load(read(game/'globalgamemanagers.assets', db['globalgamemanagers.assets'])).file
scripts = {i:o.read().m_ClassName for i,o in mono.objects.items() if o.type.name == 'MonoScript'}
objs, classes, groups = {}, {}, defaultdict(list)
diff = defaultdict(list)

def load(root, filename, digest):
    # Named local pair, no automatic search for an installed texture. Only metadata is needed here.
    env = UnityPy.Environment()
    sf = env.load_file(read(root/filename, digest), name=filename)
    stream = root/(filename+'.resS')
    if stream.is_file():
        assert stream.resolve(strict=True).parent == root.resolve(strict=True) and not stream.is_symlink()
        if filename in cp['fullPackage']:
            inputs[str(stream)] = base['inputs'][str(stream)]
            assert inputs[str(stream)] == cp['fullPackage' if root == folder else 'originalSHA256'][stream.name]
        else:
            with stream.open('rb') as f: inputs[str(stream)] = hashlib.file_digest(f,'sha256').hexdigest()
        env.load_file(stream.open('rb'), name=stream.name)
    elif filename in cp['fullPackage']:
        raise FileNotFoundError(stream)
    return sf

for n, a in files.items():
    old = load(game,n,hist['hashes'].get(n))
    sf = load(folder,n,cp['fullPackage'][n]) if n in cp['fullPackage'] else old
    assert sf.objects.keys() == old.objects.keys()
    assert [x.path for x in sf.externals] == [x.path for x in old.externals]
    for i,o in sf.objects.items():
        k = f'{a}:{i}'
        objs[k] = o
        if sf is not old and o.get_raw_data() != old.objects[i].get_raw_data():
            diff[o.type.name].append(k)
        if o.type.name == 'MonoBehaviour':
            v = o.parse_monobehaviour_head().m_Script
            if v.m_FileID and sf.externals[v.m_FileID-1].path.endswith('globalgamemanagers.assets'):
                classes[k] = scripts[v.m_PathID]
                groups[classes[k]].append(k)
assert set(diff) <= {'Sprite','SpriteAtlas'} and 'R:3001' in diff['Sprite']

def kind(k): return classes.get(k,objs[k].type.name)
def name(k): return objs[k].peek_name()
def data(k): return objs[k].get_raw_data()
def num(k,p): return struct.unpack_from('<i',data(k),p)[0]
def skip(k,p): return p+4+((num(k,p)+3)//4)*4
def string(k,p): return data(k)[p+4:p+4+num(k,p)].decode()
def key(k,f,i):
    if not i: return None
    a = files.get(Path(objs[k].assets_file.externals[f-1].path).name,'?') if f else k.split(':')[0]
    return f'{a}:{i}'
def ptr(k,p): return key(k,*struct.unpack_from('<iq',data(k),p))
def ref(k,v): return key(k,v.m_FileID,v.m_PathID)
def array(k,p):
    n = num(k,p)
    assert 0 <= n <= 500 and p+4+12*n <= len(data(k))
    return [ptr(k,p+4+12*i) for i in range(n)],p+4+12*n
def refs(k):
    b = data(k)
    for m in re.finditer(rb'(?=(.{4}.{2}\x00{6}))',b[32:],re.S):
        if m.start()%4: continue
        f,i = struct.unpack('<iq',m[1])
        if i and 0 <= f <= len(objs[k].assets_file.externals):
            v = key(k,f,i)
            if v in objs: yield m.start()+32,v
def tree(k,path=''):
    for entry in objs[k].read().m_Component:
        v = ref(k,entry.component)
        if kind(v) in ('Transform','RectTransform'):
            for child in objs[v].read().m_Children:
                u = ref(v,child)
                g = ref(u,objs[u].read().m_GameObject)
                yield from tree(g,(path+'/'+name(g)).lstrip('/'))
        yield k,v,path

# A1. Re-read fields, variable-size arrays and prefabs. Check against historical snapshots.
def fields(t): return [f['name'] for f in types[t]['fields']]
assert fields('FaceMonoB') == ['EyeColorRenders','Attack','Hit','Idle','Chanting']
assert fields('HairMonoB') == ['SpriteRenderers','SkinColorShade','SkinColorBase']
assert fields('FaceExtra')[2:6] == ['FrontOfFace','Helmet','HideHair','FrontOfAll']
assert fields('AppearanceManager')[:2] == ['Hair','Face']
records, links = {}, defaultdict(list)
for k in groups['Face'] + groups['Hair'] + groups['Beard'] + groups['FaceExtra']:
    cat, p = kind(k), skip(k,skip(k,28))
    r = records[k] = dict(name=name(k),category='Extra' if cat=='FaceExtra' else cat)
    if cat == 'Face':
        r['label'] = string(k,p)
        p = skip(k,p)
        m,q = array(k,p+16)
        f,q = array(k,q)
        assert q+4 == len(data(k))
        r.update(gender=num(k,p+12),M=m,F=f,roots=[ptr(k,p)])
    elif cat == 'Hair':
        m,q = array(k,p+12)
        f,q = array(k,q)
        m.append(ptr(k,q))
        f.append(ptr(k,q+12))
        back,q = array(k,q+24)
        rear,q = array(k,q)
        r.update(gender=num(k,q+4),alternate=bool(num(k,q)),M=m+back,F=f+rear,roots=[ptr(k,p)],label=string(k,q+8))
        assert skip(k,q+8)==len(data(k))
    elif cat == 'FaceExtra':
        r.update(roots=[ptr(k,p),ptr(k,p+12)],M=[ptr(k,p+52)],F=[ptr(k,p+40)],
                 flags={v:num(k,p+24+4*i) for i,v in enumerate(fields(cat)[2:6])})
        assert p+68==len(data(k)) and list(r['flags'].values())==hist['rows'][k]['flags']
    else:
        assert p+28==len(data(k))
        p += 4
        r.update(roots=[ptr(k,p)],M=[ptr(k,p+12)],F=[])
    assert all(r[x]==hist['rows'][k][x] for x in r.keys() - {'label','flags'})
    r['prefabOffset'] = p
    battle = set()
    for g in sorted(set(r['roots']) - {None}):
        nodes = list(tree(g))
        renderers = {v:ref(v,objs[v].read().m_Sprite) for _,v,_ in nodes if kind(v)=='SpriteRenderer'}
        assert renderers == hist['trees'][g]['renderers']
        battle.update(renderers.values())
        for u,v,path in nodes:
            if kind(v) == 'SpriteRenderer' and renderers[v]:
                links[renderers[v]].append([k,g,v,u,path])
            if kind(v) in ('FaceMonoB','HairMonoB'):
                assert ptr(v,0) == u and u == g
                rr,q = array(v,32)
                values = [ptr(v,q+12*i) for i in range(len(fields(kind(v)))-1)]
                assert q+12*len(values)==len(data(v))
                r['control'] = dict(id=v,**dict(zip(fields(kind(v)),[rr]+values)))
                if cat == 'Face':
                    r['states'] = {field:sorted({renderers[c] for _,c,_ in tree(go) if c in renderers and renderers[c]})
                                   for field,go in zip(fields('FaceMonoB')[1:],values) if go}
    r['battle'] = sorted(battle - {None})
    assert all(kind(s)=='Sprite' for s in r['M']+r['F']+r['battle'] if s)

hairDB, = groups['HairDatabase']
hairs,p = array(hairDB,40)
beards,p = array(hairDB,p)
bald = ptr(hairDB,p)
faces,x = array('S2:8021',13544)
extras,y = array('S2:8021',x)
assert set(hairs)==set(groups['Hair']) and set(beards)==set(groups['Beard']) and p+12==len(data(hairDB))
assert bald == hist['bald'] and records[bald]['alternate']
assert set(extras)==set(groups['FaceExtra']) and x==13728 and set(groups['Face'])-set(faces)=={'S1:44226'}
for inst in instances:
    if inst['class']=='Hair':
        k = files[inst['file']]+':'+str(inst['path_id'])
        assert inst['fields']['Name']==records[k]['label']
special = sorted(k for k in hairs+faces if k!=bald and not any(records[k]['M']+records[k]['F']))
sprites = sorted({s for k in special for s in records[k]['battle']})
assert len(special)==6 and len(sprites)==14
assert all(not records[k]['control']['SpriteRenderers'] and not records[k]['control']['SkinColorBase']
           and not records[k]['control']['SkinColorShade'] for k in special if k in hairs)
assert {s for s in sprites if len(links[s])>1}=={'S2:1139'}
assert {a[0] for a in links['S2:1139']}=={'S2:7466','S2:7467'}
assert records['S2:7467']['states']['Attack']==records['S2:7467']['states']['Chanting']

# A2. Validate DB Character blocks by field order, alignment and independently typed references.
fixed, mounts = {}, {}
dbchars,_ = array('S2:8021',44)
assert set(dbchars)=={k for k,r in known.items() if r['db']}
schema = fields('Character')
assert schema[schema.index('Gender'):schema.index('Personality')+1]==['Gender','Sexuality','Personality']
assert schema[schema.index('Face'):schema.index('Beard')+1]==['Face','Hair','HairColor','Beard']
ledger = report('task075/ledger')
for k in groups['CharacterClass']:
    h = hist['rows'][k]
    row = [ptr(k,h['offset']+i*12) for i in range(13)]
    assert row == h['roots']+[h['helmet']]+h['M']+h['F']+h['icons']
    for sex,g in zip('MF',h['roots']):
        nodes = list(tree(g))
        m, = [v for u,v,path in nodes if u==g and kind(v)=='AppearanceManager']
        z = mounts[g] = dict(classID=k,sex=sex,manager=m,hair=ptr(m,32),face=ptr(m,44))
        assert ptr(m,0)==g
        for field in ('hair','face'):
            assert {path for u,v,path in nodes if u==z[field]}=={'WholeBody/Head/'+field.capitalize()}
        renderers = {v:ref(v,objs[v].read().m_Sprite) for u,v,path in nodes if kind(v)=='SpriteRenderer'}
        assert renderers == hist['trees'][g]['renderers']
assert len(mounts)==54 and {v['manager'] for v in mounts.values()}==set(groups['AppearanceManager'])
for k in dbchars:
    relevant = {kind(v):(p,v) for p,v in refs(k) if kind(v) in ('Hair','Face','Beard','CharacterClass','Personality')}
    assert relevant == {c:(p,v) for p,v,c,n in known[k]['refs'] if c in relevant}
    f,face = relevant['Face']
    c,cls = relevant['CharacterClass']
    p = relevant['Personality'][0]-8
    assert relevant['Hair'][0]==f+12 and relevant['Beard'][0]==f+40 and num(k,p) in (0,1)
    h = hist['rows'][cls]
    z = fixed[k] = dict(name=name(k),sex='FM'[num(k,p)],genderOffset=p,face=face,hair=ptr(k,f+12),
                        hairRGBA=struct.unpack_from('<4f',data(k),f+24),beard=ptr(k,f+40),
                        classID=cls,className=name(cls),roots=h['roots'],offsets={t:q for t,(q,v) in relevant.items()})
    for sex,g in zip('MF',h['roots']):
        t = hist['trees'][g]
        code, = [i for i,item in ledger.items() if item['root']==g]
        idle = sorted({s for u,s in t['renderers'].items() if s in t['parts']['body'] and 'idle' in t['paths'][u].lower()})
        assert ledger[code]['slots']==h[sex] and set(ledger[code]['body'])==set(t['parts']['body'])
        z[sex] = dict(static=h[sex],body=t['parts']['body'],head=t['parts']['head'],idleBody=idle,ledger=code,root=g)
assert set(special) == {z[f] for z in fixed.values() for f in ('hair','face') if not any(records[z[f]]['M']+records[z[f]]['F'])}

# A3. Renderer references are typed. Keep aligned candidate references clearly separate.
targets = set(records) | set(sprites) | {g for r in records.values() for g in r['roots'] if g}
assert max(int(v.split(':')[1]) for v in targets)<65536
incoming, typed, transforms = defaultdict(list), defaultdict(list), {}
for k in classes:
    for p,v in refs(k):
        if v in targets:
            incoming[v].append([k,kind(k),p,name(k)])
for k in groups['TransformEffect']:
    transforms[k] = dict(name=name(k),candidates=[[p,v,kind(v),name(v)] for p,v in refs(k)
                           if kind(v) in ('EnemyBoss','BaseNonPlayableCharacter','GameObject')])
for k,o in objs.items():
    if o.type.name!='SpriteRenderer': continue
    v = o.read()
    s = ref(k,v.m_Sprite)
    if s in links:
        u = ref(k,v.m_GameObject)
        typed[s].append(dict(renderer=k,owner=u,ownerName=name(u),enabled=v.m_Enabled,order=v.m_SortingOrder))
for s in links:
    assert {a[2] for a in links[s]} <= {a['renderer'] for a in typed[s]}
for s in sprites:
    assert {a[2] for a in links[s]} == {a['renderer'] for a in typed[s]} and s not in incoming
for k,z in fixed.items():
    for t in ('hair','face'):
        assert [k,'Character',z['offsets'][t.capitalize()],z['name']] in incoming[z[t]]
assert [k for k in extras if len(incoming[k])==1] == ['S2:7466']
extraSources = Counter(c for k in extras for u,c,p,n in incoming[k] if c!='CharactersDB')
assert extraSources=={'CharacterClass':4,'Trait':3,'BaseAccessoir':6}
assert any(k=='S1:46638' and p==200 for k,c,p,n in incoming['S1:44226'])
extra = sorted(extras)
focus = sorted(set(sprites) | {s for k in extra+['S1:44226',bald] for s in records[k]['battle']})
output = dict(inputs=inputs,scope=dict(files=files,objects=len(objs),mappedScripts=len(classes),
    renderers=sum(o.type.name=='SpriteRenderer' for o in objs.values()),objectChangesAtoCP={k:len(v) for k,v in diff.items()},
    coverage='A 与 CP018 对应序列化对象逐字节比对，S0/S3/S4 及 L0–4 仅安装侧。图像另见覆盖报告。六件中的配套流哈希引用 baseline.json，未解码纹理。'),
    counts=Counter(kind(k) for k in records),records=records,special=special,specialSprites=sprites,
    fixed=fixed,mounts=mounts,extra=extra,extraSources=extraSources,transformEffects=transforms,
    db=dict(hairs=[hairDB,40,len(hairs)],bald=[hairDB,852,bald],faces=['S2:8021',13544,len(faces)],
            extras=['S2:8021',13728,len(extras)],outsideFaceArray=['S1:44226']),
    reverseFields=['source','type','offset','name'],alignedCandidates=incoming,
    treeFields=['record','root','renderer','owner','path'],treeLinks={s:links[s] for s in focus},
    spriteRenderers={s:typed[s] for s in focus},
    hideHair=[k for k in extra if records[k]['flags']['HideHair']],
    evidence=[
      'Task013 metadata-expanded/types 字段顺序，Task023 历史树与本次直接读取一致。fixed.sex 按 Personality 偏移 −8 推定，CharacterClass.GetOutfit IL 74–90 映射 0 女、1 男。M/F 保留两种可选根。职业主图与躯干仅在对应路径被选时受益。',
      '54 个 AppearanceManager +32/+44 各指向 WholeBody/Head/Hair 与 WholeBody/Head/Face。ChangeHair 54–82、ChangeFace 61–91 支持挂接，ChangeFace 114–192 与 ChangeHair 141–156 支持遮发可能。未运行预览或实战。',
      '五个特殊 Hair 的 HairMonoB.SpriteRenderers 均空且肤色槽为空。HairMonoB.ChangeHairColor 的列表染色缺少序列化目标。特殊 Face 的 EyeColorRenders 为空，Attack 与 Chanting 共用状态。未排除运行时另行赋值。',
      'S2:1139 有两个独立 SpriteRenderer，分别在 CustomFace01 与 Freckles。S2:7466 只命中 CharactersDB 注册，未知是否另有人物使用。S2:7485 子节点含 Custom_Hair03，按实际根及渲染器指针归 Misasa。',
      'GetFaceExtras IL 6–253 支持特质、职业和饰品三路候选。S1:46638 +200 对齐命中龙怒脸 S1:44226，GetFace 1–22 允许 TempFace 优先，未证明写入关系或当前角色触发。TransformEffect 仅为候选替换，不能归并身份。',
      'alignedCandidates 为从每个已映射 MonoBehaviour +32 起按四字节对齐匹配 PPtr，目标为部件、根及 14 特殊 Sprite。未经字段验证不得当作确定消费者。树与 spriteRenderers 为直接引用。未覆盖动态创建、脚本字符串查找、动画曲线或其他包。'])
# WRITE
assert out.resolve().is_relative_to(Path.cwd()) and not any(p.is_symlink() or p.is_junction() for p in [out,*out.parents])
raw = json.dumps(output,ensure_ascii=False,allow_nan=False)
if out.exists():
    assert out.read_text('utf8')==raw, 'Existing report differs'
else:
    with out.open('x',encoding='utf8') as f: f.write(raw)
print(len(records),len(special),len(sprites),dict(extraSources),len(mounts),len(objs))
