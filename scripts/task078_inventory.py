"""Task078, from project root. Metadata only. No historical entry points."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, json, struct, subprocess, sys, re
if not __debug__: raise RuntimeError("assertions required")
game=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
cp=Path('artifacts/task076/package')
out=Path('reports/task078')
review=Path('artifacts/task078/review')
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def save(n,data,pretty=False):
    p=out/(n+'.json')
    assert p.parent==out and not p.is_symlink()
    p.with_suffix('.tmp').write_text(json.dumps(data,ensure_ascii=False,indent=2 if pretty else None),'utf8')
    p.with_suffix('.tmp').replace(p)
def git(*args):return subprocess.check_output(['git','--no-optional-locks',*args],encoding='utf8').strip()
def baseline():
    for p in [out,review,cp]:
        assert p.resolve().is_relative_to(Path.cwd()) and not any(d.is_symlink() or d.is_junction() for d in [p,*p.parents])
    out.mkdir(exist_ok=True)
    head=git('rev-parse','HEAD','HEAD^').split()
    assert head==['3b1787b7365a70cb5a320069c6beac8d20441baa','4b5db0ad1220ae4af887658cdf03bdf9f61d731d'],head
    e=read('reports/checkpoint018/evidence.json')
    assert e['checkpoint']=='CP018' and e['parentCommit']==head[1] and Path(e['futureParent'])==cp
    info=e['verified']
    changes=git('-c','core.quotePath=false','status','--short','--untracked-files=no').splitlines()
    inputs={}; identities={}
    for label,table,expect in [('CP018','fullPackage','1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'),('A','originalSHA256','829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'),('recovery','originalSHA256','829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c')]:
        h={}
        assert set(info[table])=={n+'.assets'+s for n in ('resources','sharedassets1','sharedassets2') for s in ('','.resS')}
        for n,expected in info[table].items():
            d=cp if label=='CP018' else game if label=='A' else Path('artifacts/task069/original' if n=='resources.assets' else 'artifacts/task029/installation/original')
            p=d/n
            assert p.resolve(strict=True).parent==d.resolve(strict=True) and not p.is_symlink()
            h[n]=inputs[str(p)]=sha(p)
            assert h[n]==expected,(p,expected,h[n])
        identities[label]=digest(json.dumps(h,sort_keys=True,separators=(',',':')).encode())
        print(label,identities[label],flush=True)
        assert len(h)==6 and identities[label]==expect
    for n,h in read('reports/task023/inventory.json')['hashes'].items():
        if str(game/n) not in inputs:inputs[str(game/n)]=sha(game/n)
        assert inputs[str(game/n)]==h
    for p in [game/'globalgamemanagers.assets',*('AGENTS.md 任务运行结果.md docs/current-state.md docs/checkpoint-018.md reports/checkpoint018/evidence.json docs/task072.md reports/task072/special-characters.json reports/task072/consumers.json scripts/task072_inventory.py reports/task023/inventory.json scripts/task023_inventory.py reports/task013/README.md reports/task013/metadata-expanded/source.json reports/task013/metadata-expanded/types.json reports/task013/containers/instances.json reports/task013/containers/sources.json docs/discovery.md docs/task050.md docs/task076.md docs/task077.md docs/checkpoint-017.md docs/class-art-production-guide.md reports/task070/coverage.json artifacts/task070/audit.json reports/task075/ledger.json reports/task075/fingerprints.json reports/task076/ledger.json reports/task076/fingerprints.json reports/task076/audit.json reports/task077/runtime-acceptance.json'.split())]:
        inputs[str(p)]=sha(p)
    data=dict(headParent=head,tracked=changes,untracked='既有维护及调查文件保留，未将未跟踪文件视作本任务输出',identity=identities,inputs=inputs,outputRoots=[str(out),str(review),'scripts/task078_*.py','docs/task078.md'])
    if (out/'baseline.json').exists():assert read(out/'baseline.json')==data
    else:save('baseline',data,True)
    if not (out/'resume.json').exists():mark(['baseline'])
def mark(done,checks='阶段断言已通过'):
    base=read(out/'baseline.json')
    files=[p for p in [*out.glob('*.json'),*Path('scripts').glob('task078_*.py'),Path('docs/task078.md'),*review.rglob('*')] if p.is_file() and p.name!='resume.json']
    remaining=[x for x in ['A','B','C','D','validation'] if x not in done]
    save('resume',dict(task='Task078',baseline=base['identity'],headParent=base['headParent'],inputs=base['inputs'],completed=done,remaining=remaining,outputs={str(p):sha(p) for p in files},validation=checks,limitations='本地静态和 mip0 证据，人工实机另列。未知开关、剧情分支和组合不外推。',next='先核对 baseline.json 及已完成报告哈希，复用已存阶段。根目录 .venv\\Scripts\\python.exe -B -X utf8 scripts\\task078_inventory.py baseline 仅核对基线。'),True)
if __name__=='__main__' and sys.argv[1]=='baseline':baseline()

files={n:('R' if n.startswith('resources') else 'S'+n[12]) for n in read('reports/task023/inventory.json')['hashes']}
objs={}; typ={}; groups=defaultdict(list); external={}
def load(folder=cp):
    import UnityPy
    base=read(out/'baseline.json')['inputs']
    def get(p):
        data=p.read_bytes()
        assert digest(data)==base[str(p)],p
        return UnityPy.load(data).file.objects
    scripts={i:o.read().m_ClassName for i,o in get(game/'globalgamemanagers.assets').items() if o.type.name=='MonoScript'}
    for n,a in files.items():
        source=folder if a in ['R','S1','S2'] else game
        for i,o in get(source/n).items():
            k=f'{a}:{i}'
            objs[k]=o;t=o.type.name
            if a not in external:external[a]=[a]+[files.get(Path(x.path).name,Path(x.path).name) for x in o.assets_file.externals]
            if t=='MonoBehaviour':
                s=o.parse_monobehaviour_head().m_Script
                if external[a][s.m_FileID]=='globalgamemanagers.assets':t=scripts[s.m_PathID]
            typ[k]=t;groups[t].append(k)
    return objs
def raw(k):return objs[k].get_raw_data()
def name(k):return objs[k].peek_name() if k in objs else None
def integer(b,p):return struct.unpack_from('<i',b,p)[0]
def skip(b,p):return p+4+(integer(b,p)+3)//4*4
def string(b,p):return b[p+4:p+4+integer(b,p)].decode('utf8','replace')
def key(k,f,i):
    a=external[k.split(':')[0]]
    return f'{a[f]}:{i}' if i and 0<=f<len(a) else None
def ptr(k,p):return key(k,*struct.unpack_from('<iq',raw(k),p))
def ref(k,v):return key(k,v.m_FileID,v.m_PathID)
def refs(k,start=32):
    b=raw(k)
    for p in range(start,len(b)-11,4):
        f,i=struct.unpack_from('<iq',b,p)
        if i>0 and (v:=key(k,f,i)) in objs:yield [p,v,typ[v],name(v)]


def dbarray(k,p,types):
    n=integer(raw(k),p); result=[ptr(k,p+4+12*i) for i in range(n)]
    assert len(result)==len(set(result)) and set(result)=={k for t in types for k in groups[t]}
    return result

def inspect_core():
    import UnityPy
    load()
    old=read('reports/task072/special-characters.json')
    assert len(groups['Character'])==15 and set(groups['Character'])==set(old['characters'])
    assert integer(raw('S2:8021'),44)==5
    fixed=[ptr('S2:8021',p) for p in range(48,108,12)]
    assert set(fixed)=={k for k,c in old['characters'].items() if c['db']}
    npc=dbarray('S2:8021',108,['NPC'])
    battle=dbarray('S2:8020',52,['BaseNonPlayableCharacter','EnemyBoss'])
    incoming=defaultdict(list);edges=defaultdict(list)
    focus={'Sprite','SpriteScriptableObject','Character','NPC','CharacterTemplate','Dialogue','DialogueScene','PortraitUI','BaseNonPlayableCharacter','EnemyBoss','CharacterClass','Face','Hair','Beard','FaceExtra'}
    for k,o in objs.items():
        if o.type.name!='MonoBehaviour':continue
        for p,v,t,n in refs(k):
            if t in focus:
                incoming[v].append([k,typ[k],p,name(k)])
                edges[k].append([p,v,t,n])
    # Reuse Unity serialization layouts stored inside the local bundle, no executable code.
    bundle,=(game/'StreamingAssets/aa/StandaloneWindows64').glob('dlc*')
    data=bundle.read_bytes(); h=digest(data); env=UnityPy.load(data)
    f=next(v for v in env.file.files.values() if hasattr(v,'objects'))
    scripts={i:o.read().m_ClassName for i,o in f.objects.items() if o.type.name=='MonoScript'}
    nodes={scripts.get(o.parse_monobehaviour_head().m_Script.m_PathID):o.serialized_type.node for o in f.objects.values() if o.type.name=='MonoBehaviour'}
    def link(k,d):return key(k,d['m_FileID'],d['m_PathID'])
    def decode(k):
        d=objs[k].read_typetree(nodes=nodes[typ[k]])
        assert d['m_Name']==name(k)
        return d
    sso={}; pictures=defaultdict(list); issues={}; used=Counter(); replacements={}
    for k in groups['SpriteScriptableObject']:
        v=link(k,decode(k)['Sprite'])
        assert v==ptr(k,len(raw(k))-12)
        if 'portrait' in name(k).lower() or any(t=='Character' for a,t,p,n in incoming[k]):
            sso[k]=dict(name=name(k),sprite=v,offset=len(raw(k))-12,consumers=incoming[k])
    for t,a in [('DecisionEvent','EventPicture'),('SimpleResultEvent','EventPicture'),('EventDecisionResult','EventPicture'),('Dialogue','BackGround'),('DialogueScene','Background')]:
        for k in groups[t]:
            try:d=decode(k)
            except ValueError as err:
                issues[k]=[t,str(err)]
                continue
            used[t]+=1
            v=link(k,d[a])
            if v:
                assert typ[v]=='Sprite'
                pictures[v].append([k,t,a])
            if t=='EventDecisionResult':
                for i,z in enumerate(d['EventDecisionResults']):
                    v=link(k,z['SpriteScriptableObject'])
                    if v:replacements[k]=dict(index=i,field='EventDecisionResults[].SpriteScriptableObject',target=v,values={a:b for a,b in z.items() if b and isinstance(b,(int,str))})
    assert replacements['S2:10282']['target']=='S2:10727'
    def locid(b,p):
        return [string(b,p),b[skip(b,p):skip(b,p)+8].hex()]
    nrows={};display={}
    for k in npc:
        d=decode(k);b=raw(k)
        m,=re.finditer(rb'\x20\x00\x00\x00([0-9a-f]{32})',b)
        g=m[1].decode();p=m.start()+44;v=link(k,d['StandardSprite'])
        assert g==d['AssetReferenceNPCDialogueEmotion']['m_AssetGUID'] and ptr(k,p)==v
        nrows[k]=dict(name=d['m_Name'],id=d['ID'],text=d['Name'],other=d['OtherName'],nameRef=locid(b,skip(b,skip(b,28))),emotionGUID=g,guidOffset=m.start(),standard=v,standardOffset=p,talk=link(k,d['TalkingDialogue']),candidateCounts=Counter(e[1] for e in incoming[k]),examples=incoming[k][:3])
    chars={}
    for k in groups['Character']:
        b=raw(k);r=old['characters'][k];token=string(b,skip(b,28)+4)
        assert all(x in list(refs(k)) for x in r['refs'])
        c=chars[k]=dict(name=name(k),token=token,db=k in fixed,links=edges[k],reverse=incoming[k])
        if k in fixed:
            (p,v,_,_),=[x for x in edges[k] if x[2]=='SpriteScriptableObject']
            assert sso[v]['sprite']==r['portrait'][0] and not any(b[p+12:p+32])
            q=p+32;en=string(b,q);label=locid(b,skip(b,q))
            owner,=[a for a,d in nrows.items() if d['nameRef']==label]
            assert en==read(out/'containers.json')['labels'][owner][4]
            tpl,=[a for a,t,_,_ in incoming[k] if t=='CharacterTemplate']
            c.update(kind='固定队员',english=en,nameRef=label,npc=owner,template=tpl,portrait=[p,v,sso[v]['sprite']],emptyAfterPortrait=20)
        elif name(k).startswith('Recruit'):c.update(kind='招募候选 · 未证实际入口')
        elif name(k).startswith('Test'):c.update(kind='测试候选 · 名称与测试 token')
        else:c.update(kind='基础对象 · GlobalVariableTable 引用候选')
    templates={}
    for k in groups['CharacterTemplate']:
        d=decode(k);templates[k]=dict(name=name(k),custom=d['IsCustomCharacter'],character=link(k,d['CustomCharacter']),job=link(k,d['CharacterClass']),reverse=incoming[k])
    assert {z['character'] for z in templates.values() if z['custom']}==set(fixed)
    bchars={}
    for k in battle:
        d=decode(k);pref=d['PrefabReference'];portrait=d['PortraitReference']
        bchars[k]=dict(name=name(k),id=d['ID'],text=d['Name'],type=typ[k],prefab=pref['m_AssetGUID'],portrait=portrait['m_AssetGUID'],sub=portrait['m_SubObjectName'],incoming=Counter(e[1] for e in incoming[k]))
    for k in groups['PortraitUI']:
        display[k]=dict(owner=ptr(k,0),size=len(raw(k)),refs={p:ptr(k,p) for p in (32,444,508,624)},inbound=incoming[k])
        assert typ[ptr(k,32)]==typ[ptr(k,508)]=='Image' and not ptr(k,624)
    # Independent dimension/name sweep, including unassigned candidates. No image export here.
    art={}; names={};allSeen=Counter();nonVisual=[]
    for k in groups['Sprite']:
        s=objs[k].read();w,h0=round(s.m_Rect.width),round(s.m_Rect.height);n=s.m_Name
        allSeen[(w,h0)]+=1
        if re.search(r'portrait|emotion|story|ending|event|cutscene|illust|daryl|alissa|misasa|selene|elan_|trainer|dialogue|adventurer|^unknown|^invisible|^generic',n,re.I):names[k]=n
        cat=None
        if k in {v['sprite'] for v in sso.values()}:cat='portrait'
        elif k in {v['standard'] for v in nrows.values()}:cat='standard'
        elif w==2048 and h0 in (2015,2048) and n not in ('TimelineV3','TableBackground'):cat='dialogueCandidate'
        elif k in pictures or (w,h0) in ((512,1024),(1024,2048),(1024,512)) and any(re.search('Event|Assignment|Dialogue|Quest|Report',t) for a,t,p,z in incoming[k]):cat='scene'
        elif (w,h0)==(2048,1152) or (w,h0) in ((512,1024),(1024,2048)) and re.search(r'Event|Assignment|Quest',n):cat='sceneLead'
        elif re.search(r'(SkillTreeBackground|^SeleneTreeBackground|^SeranTrainer$|^TsukiTrainer$|^BodyguardTrainer$|^GoblinPortrait$|^Unknown(V2)?$|^SideStoryUIPicture$|^.*SplashArt$)',n):cat='other'
        if cat:art[k]=dict(name=n,category=cat,wh=[w,h0],typed=pictures[k],candidates=incoming[k])
    for k in ['S2:1175','R:3124']:
        assert art[k]['wh']==[2048,2015]
    for k in fixed:assert art[chars[k]['portrait'][-1]]['wh']==[1024,1024]
    scope=dict(containers=files,objects=len(objs),mappedTypes={t:len(g) for t,g in groups.items() if objs[g[0]].type.name=='MonoBehaviour'},sprites=len(groups['Sprite']),textures=len(groups['Texture2D']),pictureTyped=used,failedTypeTree=issues,assetNames=names,textureHints={k:name(k) for k in groups['Texture2D'] if re.search('emotion|story|illustr|battleportrait|daryl|alissa|misasa|selene|elan_|ending',name(k),re.I)},inputs={str(bundle):h},notes=['借用本地 DLC 包同类型的 Unity 序列化字段树，需读完对象并校验名称。无新反编译。','typed 为字段解码。其余候选来自 R 与 S0–4 行为对象 +32 起四字节对齐，非穷尽引用，不推定触发或可见。','图像独立检索含 2048×2015/2048 大图、事件长图、剧情背景、名称线索。候选图非剧情归属证明。'])
    save('inventory',dict(scope=scope,db={'S2:8021+44':fixed,'S2:8021+108':npc,'S2:8020+52':battle},characters=chars,templates=templates,npc=nrows,battle=bchars,portraits=sso,replacements=replacements,display=display,art=art))
    print(len(art),Counter(d['category'] for d in art.values()),replacements,used,len(issues),flush=True)
if __name__=='__main__' and sys.argv[1]=='core':inspect_core()


def report(n):return read(out/(n+'.json'))
def frames(slot):return list(dict.fromkeys(x for x in [slot['base'],*slot['closed'],*slot['open']] if x))
def reconcile():
    i,u,c=map(report,['inventory','containers','components'])
    fixed=i['db']['S2:8021+44']; rows={}; ownership=defaultdict(list); battle=defaultdict(list)
    assert set(fixed)==set(c['fixed']) and len(c['specialSprites'])==14 and len(c['special'])==6
    assert len(i['npc'])==len({r['id'] for r in i['npc'].values()})==59
    for k,d in i['characters'].items():
        z=u['characterFields'][k]
        assert z['ID']==d['token'] and bool(z['CustomPortrait'])==d['db']
        if d['db']:
            assert z['CustomPortrait']==d['portrait'][1] and z['Gender']==int(c['fixed'][k]['sex']=='M')
            assert [z[x] for x in ['Face','Hair','CharacterClass']]==[c['fixed'][k][x] for x in ['face','hair','classID']]
            assert i['templates'][d['template']]['character']==k
    for k,d in i['npc'].items():
        assert d['standard']==u['npc'][k]['standard']
        link,=[a for a,v in u['emotions'].items() if k in v['npc']]
        data=u['emotions'][link]
        assert d['emotionGUID']==data['guid'] and link in u['catalog'][data['guid']]['ids']
        fr=list(dict.fromkeys(v for z in data['slots'] for v in frames(z)))
        char=next((s for s in fixed if i['characters'][s]['npc']==k),None)
        std=d['standard']; nm=i['art'][std]['name'] if std else ''
        kind=('固定队员' if char else '标准图为空' if not std else '不可见占位' if nm=='Invisible' else '通用冒险者图' if nm in ('MaleAdventurer','FemaleAdventurer') else '具名 / 角色称谓 · 有表情' if fr else '仅标准图')
        label=u['labels'].get(k)
        if char:assert label[1]==i['characters'][char]['nameRef'][1]
        related=[b for b in i['battle'] if label and (u['labels'].get(b) or [])[:3]==label[:3]]
        lines=u['speakers'].get(k,{}).get('lines',0)
        if char:scope='固定队员'
        elif kind in ('标准图为空','不可见占位','通用冒险者图'):scope='空图或共享视觉，身份不据此判定'
        elif k in ['S1:47030','S1:45088']:scope='物件形象'
        elif k in ['S1:44844','S1:44845','S1:45585']:scope='同键或共图，变体身份待证'
        elif k=='R:20896':scope='通称士兵，独立人物未证'
        elif not lines:scope='具名形象，主表未见台词行'
        else:scope='固定叙事形象候选'
        rows[k]=dict(name=d['name'],label=label,other=u['npc'][k]['otherLabel'],kind=kind,identityScope=scope,lines=lines,character=char,standard=std,emotion=link,slots=len(data['slots']),frames=fr,sameBattleLabel=related)
        for v in [std,*fr]:
            if v:ownership[v].append(k)
    for k,d in i['battle'].items():
        if d['portrait']:
            v,=[v for v in u['catalog'][d['portrait']]['ids'] if v in u['sprites'] and u['sprites'][v]['kind']=='battle']
            assert d['sub']==u['sprites'][v]['name'],(k,d,v)
            battle[v].append(k)
    pool={v['name']:k for k,v in u['sprites'].items() if v['kind']=='dialogue'}
    leads={k:pool[v['name']] for k,v in i['art'].items() if v['category'] in ('standard','dialogueCandidate') and v['name'] in pool}
    facts=dict(characters=Counter(d['kind'] for d in i['characters'].values()),npc=Counter(d['kind'] for d in rows.values()),templateCustom=sum(d['custom'] for d in i['templates'].values()),battleRecords=len(i['battle']),hasBattle=sum(map(len,battle.values())),battleSprites=len(battle),bundleBattleUnowned=[s for s,d in u['sprites'].items() if d['kind']=='battle' and s not in battle],standardSprites=len({d['standard'] for d in rows.values()}-{None}),dialogueSlots=sum(len(d['slots']) for d in u['emotions'].values()),frames=len(set(v for d in rows.values() for v in d['frames'])),bundleNpcUnmatched=[k for k,d in u['bundleNPC'].items() if not d['local']])
    save('identities',dict(counts=facts,npc=rows,shared={k:v for k,v in ownership.items() if len(v)>1},battleOwners=battle,nameLeads=leads,notes=['按 Character → NameLocalizedString 的表和键 ID 对齐 NPC 及本地化，含 Elan 的 ELAN_01 与 ELAN。','DemonWitch 与 Alternate 同键异图，MysteriousWoman 与前者同图异键。保留三条，未知是否同一剧情身份。两个 OtherName 为同记录备用名。','sameBattleLabel 只证同键，含职业、士兵或分身等，不据此归并。另有同名异表，不作精确对齐。','Invisible 指名为 Invisible 的占位引用。空标准图、空表情槽、无绑定分别记录。未把同名、同图、相同图集或对象数量当作人数。']))
    print(facts,Counter(d['identityScope'] for d in rows.values()))
    if not (out/'display.json').exists():mark(['baseline','A'])
if __name__=='__main__' and sys.argv[1]=='A':reconcile()


def complete_pictures():
    # Recover only those records whose original field walk lacked reference type information.
    import UnityPy
    i=report('inventory');s=i['scope']
    if not s['failedTypeTree']:return
    load();bundle,=(game/'StreamingAssets/aa/StandaloneWindows64').glob('dlc*')
    data=bundle.read_bytes();assert digest(data)==s['inputs'][str(bundle)]
    e=UnityPy.load(data);f=next(v for v in e.file.files.values() if hasattr(v,'objects'))
    scripts={p:o.read().m_ClassName for p,o in f.objects.items() if o.type.name=='MonoScript'}
    nodes={scripts.get(o.parse_monobehaviour_head().m_Script.m_PathID):o.serialized_type.node for o in f.objects.values() if o.type.name=='MonoBehaviour'}
    s['referenceTypes']=[v.m_ClassName for v in f.ref_types]
    for k,(t,err) in list(s['failedTypeTree'].items()):
        o=objs[k];o.assets_file.ref_types=f.ref_types
        d=o.read_typetree(nodes=nodes[t],check_read=True)
        assert d['m_Name']==name(k)
        field='Background' if t=='DialogueScene' else 'EventPicture'
        p=d[field];v=key(k,p['m_FileID'],p['m_PathID'])
        if v:
            assert v in i['art'],(k,v,name(v))
            i['art'][v]['typed'].append([k,t,field])
            i['art'][v]['category']='scene'
        if t=='EventDecisionResult':assert not any(z['SpriteScriptableObject']['m_PathID'] for z in d['EventDecisionResults'])
        s['pictureTyped'][t]+=1
        del s['failedTypeTree'][k]
    print(s['pictureTyped'])
    save('inventory',i)
if __name__=='__main__' and sys.argv[1]=='pictures':complete_pictures()

