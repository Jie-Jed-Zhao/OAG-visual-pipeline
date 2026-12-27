"""Task078. Unity serialized metadata and selected review thumbnails only.
Run 'metadata' after baseline, 'pixels' for masked fingerprints and review thumbnails,
then 'replicas' after the main coverage.json has been produced (no additional image writes).
"""
from collections import Counter, defaultdict
from pathlib import Path
import base64, gc, re, struct, sys
import UnityPy
from task078_inventory import read,save,game,out,review,digest

aa=game/'StreamingAssets'/'aa'
folder=aa/'StandaloneWindows64'
aliases={'resources.assets':'R',**{f'sharedassets{i}.assets':f'S{i}' for i in range(5)}}
tags=dict(DLC='dlc_package_',AA='defaultlocalgroup_')
inputs={}
def binary(p):
    data=p.read_bytes()
    h=digest(data)
    if str(p) in frozen:assert h==frozen[str(p)],p
    inputs[str(p)]=h
    return data
def bundle(prefix):
    p,=folder.glob(prefix+'*.bundle')
    x=UnityPy.load(binary(p))
    f,=[v for v in x.file.files.values() if hasattr(v,'objects')]
    return p,x,f

def guidmap():
    import json
    cat=json.loads(binary(aa/'catalog.json').decode('utf-8-sig'))
    keys,buckets,entries=[base64.b64decode(cat[f'm_{s}DataString']) for s in ('Key','Bucket','Entry')]
    def count(b):return struct.unpack_from('<i',b)[0]
    rows=list(struct.iter_unpack('<7i',entries[4:]))
    assert len(rows)==count(entries) and count(keys)==count(buckets)
    r={}; p=4
    for _ in range(count(buckets)):
        start,n=struct.unpack_from('<ii',buckets,p); p+=8
        loc=struct.unpack_from(f'<{n}i',buckets,p);p+=4*n
        if keys[start]!=0:continue
        m=struct.unpack_from('<i',keys,start+1)[0]
        g=keys[start+5:start+5+m].decode('utf8')
        if not re.fullmatch('[0-9a-f]{32}',g):continue
        path,={cat['m_InternalIds'][rows[i][0]] for i in loc}
        types=[cat['m_resourceTypes'][rows[i][6]]['m_ClassName'] for i in loc]
        assert g not in r
        if set(types)&{'UnityEngine.GameObject','NPCDialogueEmotions','UnityEngine.Sprite'} and path.startswith('Assets/'):
            r[g]=dict(path=path,types=types,ids=[])
    assert p==len(buckets)
    return r,dict(internalIds=len(cat['m_InternalIds']),entries=len(rows),buckets=count(buckets),
                  filter='ASCII GUID bucket → entry ×7 (InternalId, TypeIndex) → 精确 AssetBundle.m_Container 路径，限 Assets/ 下 GameObject、Sprite 和 NPCDialogueEmotions')

def localization():
    tables={}; ids={}; guids={}; langs={}; sources={}; matches=[]
    for lang,prefix in [('keys','localization-assets-shared'),('zh','localization-string-tables-chinese'),('en','localization-string-tables-english')]:
        p,x,f=bundle(prefix)
        for i,o in f.objects.items():
            if o.type.name!='MonoBehaviour':continue
            d=o.read_typetree()
            if lang=='keys':
                n=d['m_TableCollectionName'];guid=d['m_TableCollectionNameGuidString']
                tables[n]={v['m_Id']:v['m_Key'] for v in d['m_Entries']}
                ids[n]={v:k for k,v in tables[n].items()}
                assert len(ids[n])==len(tables[n])==len(d['m_Entries'])
                guids['GUID:'+guid]=n
                sources[n]=dict(keys=str(i),guid=guid,count=len(ids[n]))
            else:
                n=d['m_Name'][:-3]
                assert d['m_LocaleId']['m_Code']==lang and str(d['m_SharedData']['m_PathID'])==sources[n]['keys']
                row=langs[n,lang]={v['m_Id']:v['m_Localized'] for v in d['m_TableData']}
                sources[n][lang]=str(i)
                assert len(row)==len(d['m_TableData'])
                for j,v in row.items():
                    if '奥拉' in v:matches.append([n,lang,str(j),v=='奥拉'])
    def byid(n,i):
        if i not in tables.get(n,{}):return None
        return [n,struct.pack('<q',i).hex(),tables[n][i],langs[n,'zh'].get(i),langs[n,'en'].get(i)]
    def label(d):
        t=d['m_TableReference']['m_TableCollectionName']; n=guids.get(t,t)
        e=d['m_TableEntryReference']
        return byid(n,e['m_KeyId'] or ids.get(n,{}).get(e['m_Key']))
    names={k:byid('Dialogues',i)[3:] for k,i in ids['Dialogues'].items() if re.fullmatch('[A-Z_]{2,26}',k) and 'DIALOGUE' not in k}
    return label,names,sources,matches

def pptr(tag,f,r):
    i=r['m_PathID']; j=r['m_FileID']
    if j:tag=aliases.get(Path(f.externals[j-1].path).name,'?')
    return f'{tag}:{i}' if i else None
def types(f):
    scripts={i:o.read().m_ClassName for i,o in f.objects.items() if o.type.name=='MonoScript'}
    return scripts
def resolve(f,scripts):
    seen={}
    for i,o in f.objects.items():
        if o.type.name!='MonoBehaviour':continue
        if o.type_id not in seen:
            v=o.parse_monobehaviour_head().m_Script
            seen[o.type_id]=scripts.get(v.m_PathID) if not v.m_FileID or f.externals[v.m_FileID-1].path.endswith('globalgamemanagers.assets') else None
        yield i,o,seen[o.type_id]

def local_records(nodes,label,scripts,r,ref_types):
    npc=r['npc'];base=r['base']; labels=r['labels']; speakers=r['speakers']
    for fn,tag in aliases.items():
        f=UnityPy.load(binary(game/fn)).file
        f.ref_types=ref_types  # serialized localization variable descriptors, process memory only
        for i,o,t in resolve(f,scripts):
            if t not in ('NPC','BaseNonPlayableCharacter','CharacterTemplate','DialogueScene'):continue
            k=f'{tag}:{i}'
            try:d=o.read_typetree(nodes=nodes[t],check_read=True)
            except Exception as e:
                r['exceptions'].append([k,t,str(e)[:140]])
                continue
            ref=lambda v:pptr(tag,f,v)
            r['completeRead'][t]+=1
            if t=='DialogueScene':
                for j,line in enumerate(d['DialogueSceneDialogues']):
                    nk=ref(line['NPC'])
                    if not nk:continue
                    s=speakers.setdefault(nk,dict(lines=0,emotionCounts=Counter(),hidden=0,samples={}))
                    e=line['NPCEmotion']
                    s['lines']+=1;s['emotionCounts'][e]+=1;s['hidden']+=int(bool(line['HideNPC']))
                    s['samples'].setdefault(e,[k,j,line['NPCTalking'],line['HideNPC']])
                continue
            if t=='CharacterTemplate':
                r['templates'][k]=dict(name=d['m_Name'],custom=d['IsCustomCharacter'],character=ref(d['CustomCharacter']),classId=ref(d['CharacterClass']))
                continue
            labels[k]=label(d['NameKey'])
            if t=='NPC':
                npc[k]=dict(name=d['m_Name'],id=d['ID'],standard=ref(d['StandardSprite']),emotionGuid=d['AssetReferenceNPCDialogueEmotion']['m_AssetGUID'],alternate=d['AlternateName'],otherLabel=label(d['OtherNameKey']),talk=ref(d['TalkingDialogue']))
            elif t=='BaseNonPlayableCharacter':
                base[k]=dict(name=d['m_Name'],id=d['ID'],prefab=d['PrefabReference']['m_AssetGUID'],portrait=d['PortraitReference']['m_AssetGUID'],sub=d['PortraitReference']['m_SubObjectName'])
    assert labels['S2:9064'][2:] == ['DARYL','达瑞尔','Daryl'] and labels['R:19888'][2:]==['ALISSA','艾莉莎','Alissa']
    assert npc['S2:9064']['standard']=='S2:1175' and npc['R:19888']['standard']=='R:3124'
    print('local',r['completeRead'],len(r['exceptions']),r['exceptions'][:2],flush=True)

def metadata():
    catalog,scan=guidmap()
    label,names,loc,match=localization()
    scripts=types(UnityPy.load(binary(game/'globalgamemanagers.assets')).file)
    r=dict(inputs=inputs,scan=scan,catalog=catalog,dialogKeys=names,localization=loc,aoLa=match,npc={},base={},templates={},labels={},characterFields={},speakers={},completeRead=Counter(),schema={},bundle={},bundleNPC={},bundleCharacter={},bundleBase={},battleRoots={},artLeads={},emotions={},sprites={},sceneUI={},sceneData={},exceptions=[])
    nodes={}
    for tag,prefix in tags.items():
        print(tag,flush=True)
        p,x,f=bundle(prefix)
        bs=types(f)
        records=defaultdict(list)
        for i,o,t in resolve(f,bs):
            if t in ('NPC','Character','CharacterTemplate','BaseNonPlayableCharacter','NPCDialogueEmotions','DialogueScene'):
                records[t].append(i)
                if t not in nodes:
                    nodes[t]=o.serialized_type.node
                    r['schema'][t]=dict(id=f'{tag}:{i}',fields=[v.m_Name for v in nodes[t].m_Children],hash=o.serialized_type.old_type_hash.hex())
        r['bundle'][tag]=dict(path=str(p),cab=f.name,files=list(x.file.files),externals=[u.path for u in f.externals],objects=len(f.objects),scripts=sorted(bs.values()),records={k:len(v) for k,v in records.items()})
        print(r['bundle'][tag]['records'],flush=True)
        if tag=='DLC':
            r['refTypes']=[v.m_ClassName for v in f.ref_types]
            local_records(nodes,label,scripts,r,f.ref_types)
        inspect_bundle(f,tag,records,r,label)
        if tag=='AA' and 'Character' in nodes:
            for fn,a in aliases.items():
                sf=UnityPy.load(binary(game/fn)).file
                sf.ref_types=f.ref_types
                for j,u,c in resolve(sf,scripts):
                    if c!='Character':continue
                    k=f'{a}:{j}'
                    try:d=u.read_typetree(nodes=nodes[c],check_read=True)
                    except Exception as e:
                        r['exceptions'].append([k,c,str(e)[:140]])
                        continue
                    r['completeRead'][c]+=1
                    r['characterFields'][k]={b:(pptr(a,sf,v) if type(v)==dict and 'm_PathID' in v else v) for b,v in d.items() if re.search('^ID$|^m_Name$|^Name$|Portrait|^Face$|^Hair$|^Beard$|^PrimaryClass$|^CharacterClass$|^TempFace$|^TargetClass$|^PreviewCharacter$|^Gender$|^IsFemale$',b) and (type(v) in (str,int,float,bool) or type(v)==dict and 'm_PathID' in v)}
                    if 'NameLocalizedString' in d and type(d['NameLocalizedString'])==dict and 'm_TableReference' in d['NameLocalizedString']:r['labels'][k]=label(d['NameLocalizedString'])
        del f,x,o
        gc.collect()
    for i,v in r['bundleCharacter'].items():
        v['local']=[k for k,u in r['characterFields'].items() if v['ID'] and v['ID']==u['ID']]
    assert len(r['characterFields'])==15 and len(r['npc'])==59 and len(r['templates'])==23
    assert all(v['ids'] for v in catalog.values())
    assert all(v['npc'] for v in r['emotions'].values())
    assert all(not v['portrait'] or v['portrait'] in catalog for v in r['base'].values())
    r['scan'].update(schema='读取 bundle 内置 TypeTree，按 MonoScript 类名匹配本地对象，使用包内本地化变量 refTypes，check_read=True 完整消费。字段仅支持序列化状态。',speakers='逐条 DialogueSceneDialogues.NPC 非空；样例 [所在场景,零基序号,NPCTalking,HideNPC]，含隐藏/非发言；不等同实机台词次数。',labels='共享表 GUID 或表名 → 64 位键（小端十六进制）→ [表, 键 ID, 文本键, 简中, 英文]。aoLa 检查 36 张英/简中值子串及精确相等。',scope='读取两个本地 AssetBundle 内置 CAB 和对应同包资源流。仅检查本地结构，无 DLC 授权或可达性推断。技术集成若涉及包外成员，需另行授权与独立容器、目录关联和恢复方案。')
    scenes(r,scripts)
    save('containers',r)

def inspect_bundle(f,tag,records,r,label):
    cat=r['catalog']
    bypath={v['path']:k for k,v in cat.items()}
    pathById={}
    sprites={}
    for path,asset in f.container.container:
        if path not in bypath:continue
        g=bypath[path]
        i=asset.asset.m_PathID
        assert asset.asset.m_FileID==0
        k=f'{tag}:{i}'
        cat[g]['ids'].append(k)
        pathById[i]=g
        if f.objects[i].type.name=='Sprite':sprites[i]='battle'
    for i in records['NPCDialogueEmotions']:
        o=f.objects[i]; d=o.read_typetree()
        slots=[]
        def add(ref):
            assert not ref['m_FileID']
            j=ref['m_PathID']
            if j:
                sprites[j]='dialogue'
                return f'{tag}:{j}'
        for s in d['DialogueSprites']:
            slots.append(dict(emotion=s['Emotion'],base=add(s['BaseSprite']),closed=list(map(add,s['ClosedMouthSpriteSheet'])),open=list(map(add,s['OpenMouthSpriteSheet']))))
        g=pathById.get(i)
        r['emotions'][f'{tag}:{i}']=dict(name=d['m_Name'],guid=g,path=cat.get(g,{}).get('path'),npc=[k for k,v in r['npc'].items() if v['emotionGuid']==g],slots=slots)
    for i in records['NPC']:
        d=f.objects[i].read_typetree()
        sprite=d['StandardSprite']['m_PathID']
        if sprite and sprite not in sprites:sprites[sprite]='standard'
        r['bundleNPC'][f'{tag}:{i}']=dict(name=d['m_Name'],id=d['ID'],local=[k for k,v in r['npc'].items() if d['ID'] and d['ID']==v['id']],label=label(d['NameKey']),guid=d['AssetReferenceNPCDialogueEmotion']['m_AssetGUID'],standard=pptr(tag,f,d['StandardSprite']))
    for i in records['BaseNonPlayableCharacter']:
        d=f.objects[i].read_typetree()
        r['bundleBase'][f'{tag}:{i}']=dict(name=d['m_Name'],id=d['ID'],local=[k for k,v in r['base'].items() if d['ID'] and v['id']==d['ID']],portrait=d['PortraitReference']['m_AssetGUID'],prefab=d['PrefabReference']['m_AssetGUID'])
    for i in records['Character']:
        d=f.objects[i].read_typetree()
        r['bundleCharacter'][f'{tag}:{i}']=dict(name=d['m_Name'],ID=d['ID'],Name=d['Name'],portrait=pptr(tag,f,d['CustomPortrait']),hair=pptr(tag,f,d['Hair']))
    scripts=types(f)
    def component(o):
        if o.type.name!='MonoBehaviour':return o.type.name
        return scripts.get(o.parse_monobehaviour_head().m_Script.m_PathID)
    for g in sorted({v['prefab'] for v in r['base'].values()}):
        if not g:continue
        for key in cat[g]['ids']:
            if not key.startswith(tag+':'):continue
            o=f.objects[int(key.split(':')[1])]; go=o.read()
            components={f'{tag}:{z.component.m_PathID}':component(f.objects[z.component.m_PathID]) for z in go.m_Component}
            r['battleRoots'][key]=dict(name=go.m_Name,components=components,fields={})
            for c,t in components.items():
                if t not in ('BattleCharacter','RandomAdventurerBattleCharacter','BattleNPCRandomizer'):continue
                d=f.objects[int(c.split(':')[1])].read_typetree()
                r['battleRoots'][key]['fields'][c]={a:(pptr(tag,f,v) if type(v)==dict and 'm_PathID' in v else v) for a,v in d.items() if re.search('Portrait|Hair|Face|Character|Class|Appearance|Custom',a) and (type(v) in (int,bool,str) or type(v)==dict and 'm_PathID' in v)}
    leads={}
    for i,o in f.objects.items():
        if o.type.name!='Sprite' or i in sprites:continue
        name=o.peek_name() or ''
        s=o.read()
        if re.search('portrait|daryl|alissa|misasa|selene|^elan|bodyguard|genericadventurer|kaede|story|illustration|cutscene',name,re.I) or (s.m_Rect.width>=1024 and s.m_Rect.height>=1024):
            leads[f'{tag}:{i}']=[name,round(s.m_Rect.width),round(s.m_Rect.height)]
    r['artLeads'][tag]=leads
    atlases={}; textures={}
    for i,kind in sprites.items():
        o=f.objects[i];assert o.type.name=='Sprite'
        s=o.read();a=s.m_SpriteAtlas.m_PathID
        if a and a not in atlases:atlases[a]=dict(f.objects[a].read().m_RenderDataMap)
        rd=atlases[a][s.m_RenderDataKey] if a else s.m_RD
        assert not rd.texture.m_FileID
        tid=rd.texture.m_PathID
        if tid not in textures:textures[tid]=f.objects[tid].read()
        t=textures[tid];stream=t.m_StreamData
        r['sprites'][f'{tag}:{i}']=dict(name=s.m_Name,w=round(s.m_Rect.width),h=round(s.m_Rect.height),texture=f'{tag}:{tid}',atlas=f'{tag}:{a}' if a else None,kind=kind,guid=pathById.get(i),packing=(rd.settingsRaw>>2)&15,rect=[rd.textureRect.x,rd.textureRect.y,rd.textureRect.width,rd.textureRect.height],format=t.m_TextureFormat,stream=[stream.path,stream.offset,stream.size],vertices=s.m_RD.m_VertexData.m_VertexCount)
    print(tag,Counter(sprites.values()),Counter((v['format'],v['packing']) for v in r['sprites'].values()),flush=True)

def replicas(f,tag,r,core,detail,rows):
    # Additional *metadata/fingerprints only*. No second export for local copies.
    scripts=types(f);refs=defaultdict(list)
    portraits=detail['portraits']; replacements=detail['replacements']
    names=defaultdict(list)
    for k,v in core['art'].items():
        if v['category'] in ('portrait','scene','standard','dialogueCandidate','other'):
            names[v['name'],*v['wh']].append(k)
    fields={'DecisionEvent':'EventPicture','SimpleResultEvent':'EventPicture','EventDecisionResult':'EventPicture','Dialogue':'BackGround','DialogueScene':'Background','SpriteScriptableObject':'Sprite'}
    for i,o,t in resolve(f,scripts):
        if t not in fields:continue
        k=f'{tag}:{i}'
        try:d=o.read_typetree()
        except Exception as e:
            detail['exceptions'].append([k,t,str(e)[:100]])
            continue
        field=fields[t]
        if t=='SpriteScriptableObject':
            if not any(v['name']==d['m_Name'] for v in core['portraits'].values()):continue
            field,=[a for a,v in d.items() if type(v)==dict and 'm_PathID' in v and a not in ('m_Script','m_GameObject')]
            portraits[k]=dict(name=d['m_Name'],sprite=pptr(tag,f,d[field]),characters=[c for c,v in r['bundleCharacter'].items() if v['portrait']==k])
        if t=='EventDecisionResult':
            for j,z in enumerate(d['EventDecisionResults']):
                w=pptr(tag,f,z['SpriteScriptableObject'])
                if w:replacements[k]=dict(target=w,index=j,effect=z['EventDecisionResultEffectType'])
        if field in d and d[field]['m_PathID']:
            refs[pptr(tag,f,d[field])].append([k,t,field])
    atlases={}
    for i,o in f.objects.items():
        if o.type.name!='Sprite':continue
        k=f'{tag}:{i}'
        if k in r['sprites']:continue
        s=o.read();w=round(s.m_Rect.width);h=round(s.m_Rect.height)
        local=names.get((s.m_Name,w,h),[])
        src=[j for j,v in r['sprites'].items() if (v['name'],v['w'],v['h'])==(s.m_Name,w,h) and v['kind']!='battle']
        if not (local or src or k in refs):continue
        kind='portrait' if any(v[1]=='SpriteScriptableObject' for v in refs.get(k,[])) else 'scene' if k in refs or any(core['art'][p]['category']=='scene' for p in local) else 'frame'
        a=s.m_SpriteAtlas.m_PathID
        if a and a not in atlases:atlases[a]=dict(f.objects[a].read().m_RenderDataMap)
        rd=atlases[a][s.m_RenderDataKey] if a else s.m_RD
        assert not rd.texture.m_FileID
        rows[k]=dict(name=s.m_Name,w=w,h=h,local=local,frameCandidates=src,texture=f'{tag}:{rd.texture.m_PathID}',atlas=f'{tag}:{a}' if a else None,typed=refs[k],kind=kind,packing=(rd.settingsRaw>>2)&15)
    print(tag,'replicas',Counter(v['kind'] for v in rows.values()),flush=True)

def pixels(extra=False):
    from PIL import Image, ImageDraw
    import texture2ddecoder
    from UnityPy.helpers.MeshHelper import MeshHandler
    r=read(out/'containers.json')
    rr=r['sprites'] if not extra else {}
    if extra:
        core=read(out/'inventory.json')
        known=read(out/'bundles.json')['sprites']
        detail=dict(portraits={},replacements={},exceptions=[],sprites=rr,scope='仅补充主清单以外：同名同尺寸候选，或序列化事件、背景和专像包装器引用。local 未经哈希前不证明同图。sameFrame 为 AA/DLC 同名同尺寸同 mesh 掩膜 RGBA 哈希。')
        detail['inputs']={str(p):digest(p.read_bytes()) for p in (out/'inventory.json',out/'bundles.json',out/'coverage.json')}
        cp=read(out/'coverage.json')['sprites']
    p=review/'img'
    assert p.resolve().is_relative_to(Path.cwd()) and not any(v.is_symlink() or v.is_junction() for v in [p,*p.parents])
    p.mkdir(parents=True,exist_ok=True)
    ids=[k for v in r['emotions'].values() if set(v['npc'])&{'S2:9064','R:19888','R:19915','S1:45712','S2:9065'} for slot in v['slots'] for k in [slot['base'],*slot['closed'],*slot['open']] if k]
    select='Bodyguard_BattlePortrait Kaede TheEmperor Gilbert DemonicWitch WitchDisciple WizardKing BanditKing BanditKingUltimate DivineMessenger_BattlePortrait BaiPortrait Assassin Unknown Soldier Cultist Angel EmperorsChampion'.split()
    if not extra and (out/'bundles.json').exists():
        cache=read(out/'bundles.json')
        done={k:v for k,v in cache['sprites'].items() if not v['img'] or (review/v['img']).is_file()}
        assert all(r['inputs'][k]==v for k,v in cache['inputs'].items())
    else:done={}
    seen={v['sha256']:v['img'] for v in done.values() if v['img']}
    def persist():
        if extra:return
        save('bundles',dict(inputs={b['path']:r['inputs'][b['path']] for b in r['bundle'].values()},sprites=done,
             method='Task072 口径。CAB 自有 .resS 读取 BC3 或 RGBA32 mip0，按 atlas UV、pivot、mesh 三角遮罩复原逻辑 RGBA，上下翻转后 SHA-256。仅输出已选审阅缩图，重复哈希共用路径。',battleSample=select))
    def pid(k):return int(k.split(':')[1])
    for tag,prefix in tags.items():
        groups=defaultdict(list)
        for k,v in rr.items():
            if k.startswith(tag+':') and k not in done:groups[v['texture']].append(k)
        if not groups and not extra:continue
        print(tag,'textures',len(groups),flush=True)
        path,x,f=bundle(prefix)
        assert inputs[str(path)]==r['inputs'][str(path)]
        if extra:
            replicas(f,tag,r,core,detail,rr)
            detail['inputs'][str(path)]=inputs[str(path)]
            for k,v in rr.items():
                if k.startswith(tag+':'):groups[v['texture']].append(k)
        atlases={}
        for ix,(tid,ks) in enumerate(groups.items()):
            t=f.objects[pid(tid)].read();st=t.m_StreamData
            if extra and (not st.path or t.m_TextureFormat not in (12,4,10,3)):
                for k in ks:
                    detail['exceptions'].append([k,'stream/format',st.path,t.m_TextureFormat])
                    done[k]=None
                continue
            assert st.path==f'archive:/{f.name}/{f.name}.resS'
            stream=x.file.files[f.name+'.resS']
            stream.Position=st.offset
            wh=t.m_Width,t.m_Height
            fmt=t.m_TextureFormat
            assert fmt in (10,12,3,4)
            n=((wh[0]+3)//4)*((wh[1]+3)//4)*(8 if fmt==10 else 16) if fmt in (10,12) else wh[0]*wh[1]*fmt
            assert n<=st.size
            raw=stream.read_bytes(n)
            if fmt in (10,12):
                decode=texture2ddecoder.decode_bc3 if fmt==12 else texture2ddecoder.decode_bc1
                img=Image.frombytes('RGBA',wh,decode(raw,*wh),'raw','BGRA')
            else:
                img=Image.frombytes('RGBA' if fmt==4 else 'RGB',wh,raw).convert('RGBA')
            for k in ks:
                row=rr[k];w,h=row['w'],row['h']
                o=f.objects[pid(k)];s=o.read();a=s.m_SpriteAtlas.m_PathID
                if a and a not in atlases:atlases[a]=dict(f.objects[a].read().m_RenderDataMap)
                rd=atlases[a][s.m_RenderDataKey] if a else s.m_RD
                assert not row['packing'] and rd.texture.m_PathID==pid(tid)
                u=round(rd.uvTransform.y-w*s.m_Pivot.x);v=round(rd.uvTransform.w-h*s.m_Pivot.y)
                mesh=MeshHandler(s.m_RD,o.version);mesh.process()
                verts=[(a0*s.m_PixelsToUnits+w*s.m_Pivot.x,b0*s.m_PixelsToUnits+h*s.m_Pivot.y) for a0,b0,_ in mesh.m_Vertices]
                mask=Image.new('L',(w,h));draw=ImageDraw.Draw(mask)
                for group in mesh.get_triangles():
                    for tri in group:draw.polygon([verts[j] for j in tri],fill=255)
                tile=Image.composite(img.crop((u,v,u+w,v+h)),Image.new('RGBA',(w,h)),mask).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                sha=digest(tile.tobytes());name=None
                if extra:
                    row.update(sha256=sha,bbox=tile.getbbox(),sameLocal=[j for j in row['local'] if cp.get(j,{}).get('CP')==sha],sameFrame=[j for j in row['frameCandidates'] if known[j]['sha256']==sha])
                elif row['kind']!='battle' or row['name'] in select:
                    name=seen.get(sha)
                    if not name:
                        name='img/'+k.replace(':','_')+'.png'
                        dest=review/name
                        assert not dest.is_symlink()
                        size=320 if k in ids else 224
                        thumb=tile.copy();thumb.thumbnail((size,size),Image.Resampling.LANCZOS)
                        if dest.exists():
                            with Image.open(dest) as old:assert old.size==thumb.size and old.tobytes()==thumb.tobytes(),k
                        else:thumb.save(dest)
                        seen[sha]=name
                done[k]=dict(sha256=sha,w=w,h=h,img=name,bbox=tile.getbbox())
            del img
            if not ix%20:
                persist()
                print(tag,ix,len(done),flush=True)
        persist()
        del x,f,t,o,stream,s,mesh,rd,atlases
        gc.collect()
    assert rr.keys()==done.keys()
    if extra:save('replicas',detail)
    print('complete',len(done),len(seen),flush=True)

def scenes(r,scripts):
    import functools
    for n in range(5):
        fn=f'level{n}';tag=f'L{n}'
        f=UnityPy.load(binary(game/fn)).file
        found={i:t for i,o,t in resolve(f,scripts)}
        stats=Counter(o.type.name for o in f.objects.values())
        def ptr(i,off=0):
            fn,j=struct.unpack_from('<iq',f.objects[i].get_raw_data(),off)
            return pptr(tag,f,dict(m_PathID=j,m_FileID=fn))
        @functools.cache
        def go_name(i):
            return f.objects[i].peek_name()
        @functools.cache
        def ancestry(tr):
            v=f.objects[tr].read()
            return (ancestry(v.m_Father.m_PathID)+'/' if v.m_Father.m_PathID else '')+go_name(v.m_GameObject.m_PathID)
        rows={}
        for i,t in found.items():
            if not t or not re.search(r'Portrait|Dialogue|^LocationNPC|^EventManager|EventPopup|HubsceneEvent|Recruit|Formation|^PromotionClass|^CharacterClass|^ClassOverview|ClassLearn|AdventurerOverview(UI|Classes)|PartyCreation|^CharacterCustomize|^ChangeAppearance|BattleManagerV2|^CharacterInfo|BattleCharacterInfo',t):continue
            go=ptr(i)
            if not go:continue
            obj=f.objects[int(go.split(':')[1])]
            tr=obj.read().m_Component[0].component.m_PathID
            images=[]; links=[]
            if t!='PortraitUI':
                b=f.objects[i].get_raw_data()
                for z in range(32,len(b)-11,4):
                    a,j=struct.unpack_from('<iq',b,z)
                    if a or not j:continue
                    if found.get(j)=='Image':
                        label=go_name(int(ptr(j).split(':')[1]))
                        images.append([z,f'{tag}:{j}',label,ptr(j,88)])
                    if found.get(j)=='PortraitUI':links.append([z,f'{tag}:{j}'])
            rows[f'{tag}:{i}']=dict(type=t,go=go,path=ancestry(tr),images=images,portraitCandidates=links)
        r['sceneUI'].update(rows)
        r['sceneData'][tag]=dict(file=str(game/fn),objects=len(f.objects),mono=len(found),sprite=stats['Sprite'],texture=stats['Texture2D'],external=[v.path for v in f.externals],ui=Counter(v['type'] for v in rows.values()))
        print(tag,len(f.objects),len(rows),flush=True)
        ancestry.cache_clear();go_name.cache_clear()
    assert sum(x['type']=='PortraitUI' for x in r['sceneUI'].values())==378
    r['scan']['sceneUI']='场景中按类名筛选 Portrait/Dialogue/Recruit/Formation/职业相关 UI，路径按组件 GO→Transform 父链。非 PortraitUI 的 images/portraitCandidates 是从偏移 32 起每 4 字节查本场景 Image/PortraitUI 的指针候选。images 含偏移、目标、节点名及 Image+88 候选，均不推定为实机显示。'

if __name__=='__main__':
    frozen=read(out/'baseline.json')['inputs']
    if sys.argv[1]=='metadata':metadata()
    elif sys.argv[1]=='pixels':pixels()
    elif sys.argv[1]=='replicas':pixels(extra=True)
    else:raise SystemExit('expected metadata, pixels or replicas')
