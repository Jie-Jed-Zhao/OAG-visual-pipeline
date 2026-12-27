"""Focused sprite-level comparison. Pixel convention follows Task072; no encoding of production data."""
from task078_inventory import *
from PIL import Image, ImageDraw, ImageChops
from UnityPy.helpers.MeshHelper import MeshHandler
import texture2ddecoder as decoder

def targets(i,c):
    tags=defaultdict(list)
    for k,v in i['art'].items():
        if v['category']=='sceneLead' and re.match('HubBase|MainMenu|Loading|EventWindow|LetterBackgroundIntro|MoonOreEventTile',v['name']):continue
        tags[k].append(v['category'])
    for key0 in c['special']+c['extra']+['S1:44226','S2:7526']:
        rec=c['records'][key0]
        for a in ['M','F','battle']:
            for s in rec[a]:
                if s:tags[s].append(key0+'/'+a)
    for k,f in c['fixed'].items():
        sex=f['sex']
        for a in ['static','body','head']:
            for s in f[sex][a]:
                if s:tags[s].append(k+'/'+a)
        for a in [sex,'battle']:
            for s in c['records'][f['face']][a]:
                if s:tags[s].append(k+'/face/'+a)
    return tags

def pixels():
    assert (out/'display.json').is_file()
    i,c=report('inventory'),report('components')
    tags=targets(i,c)
    load(game);old=objs.copy()
    objs.clear();groups.clear();load(cp)
    ids=report('baseline')['inputs']
    assert sha(cp/'resources.assets')==ids[str(cp/'resources.assets')]
    # Only read streams explicitly in the same package. Inline data stays in its own serialized file.
    atlases={};textures={};meta={};byTex=defaultdict(list)
    def info(k,src):
        s=src[k].read();a=ref(k,s.m_SpriteAtlas)
        if a:
            idx=(id(src),a)
            if idx not in atlases:atlases[idx]=dict(src[a].read().m_RenderDataMap)
            rd=atlases[idx][s.m_RenderDataKey]
        else:rd=s.m_RD
        tid=ref(a or k,rd.texture)
        return s,a,rd,tid
    for k in sorted(tags):
        assert typ[k]=='Sprite' and k.split(':')[0] in ('R','S1','S2'),k
        s,a,rd,tid=info(k,objs);w,h=round(s.m_Rect.width),round(s.m_Rect.height)
        assert not (rd.settingsRaw>>2)&15,(k,rd.settingsRaw)
        assert info(k,old)[3]==tid
        byTex[tid].append(k);r=rd.textureRect
        meta[k]=dict(name=name(k),tags=tags[k],wh=[w,h],atlas=a,texture=tid,pack=rd.settingsRaw,rect=[r.x,r.y,r.width,r.height],pivot=[s.m_Pivot.x,s.m_Pivot.y],sameObject=raw(k)==old[k].get_raw_data())
    print('compare',len(tags),len(byTex),flush=True)
    def render(k,src,img):
        s,a,rd,tid=info(k,src);w,h=meta[k]['wh']
        assert (w,h)==(round(s.m_Rect.width),round(s.m_Rect.height)) and (rd.settingsRaw>>2)&15==0
        x=round(rd.uvTransform.y-w*s.m_Pivot.x);y=round(rd.uvTransform.w-h*s.m_Pivot.y)
        mesh=MeshHandler(s.m_RD,src[k].version);mesh.process()
        vertices=[(vx*s.m_PixelsToUnits+w*s.m_Pivot.x,vy*s.m_PixelsToUnits+h*s.m_Pivot.y) for vx,vy,_ in mesh.m_Vertices]
        mask=Image.new('L',(w,h));draw=ImageDraw.Draw(mask)
        for group in mesh.get_triangles():
            for tri in group:draw.polygon([vertices[j] for j in tri],fill=255)
        tile=Image.composite(img.crop((x,y,x+w,y+h)),Image.new('RGBA',(w,h)),mask).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return tile, [x,y,len(vertices),tile.getbbox()]
    def gettex(tid,src,folder):
        t=src[tid].read();st=t.m_StreamData;n=st.path
        if n:
            assert n in ('resources.assets.resS','sharedassets1.assets.resS','sharedassets2.assets.resS') and str(folder/n) in ids
            with (folder/n).open('rb') as f:
                f.seek(st.offset);raw0=f.read(st.size)
            assert len(raw0)==st.size
        else:raw0=bytes(t.image_data)
        return raw0,[t.m_Width,t.m_Height,t.m_TextureFormat,n,st.offset,st.size,digest(raw0)]
    def decode(b,m):
        w,h,fmt=m[:3]
        if fmt in (10,12):
            raw0=(decoder.decode_bc1 if fmt==10 else decoder.decode_bc3)(b,w,h)
            return Image.frombytes('RGBA',(w,h),raw0,'raw','BGRA')
        assert fmt in (3,4),m
        return Image.frombytes('RGB' if fmt==3 else 'RGBA',(w,h),b).convert('RGBA')
    dest=review/'img'
    assert dest.resolve().is_relative_to(Path.cwd()) and not any(d.is_symlink() or d.is_junction() for d in [dest,*dest.parents])
    dest.mkdir(parents=True,exist_ok=True)
    available={z['sha256']:z['img'] for z in report('bundles')['sprites'].values() if z['img']}
    def thumbnail(k,tile,field):
        r=meta[k];ident=r[field]
        if ident in available:return available[ident]
        n='img/'+k.replace(':','_')+('_A' if field=='A' else '')+'.png'
        maxdim={'portrait':480,'standard':320,'dialogueCandidate':240,'scene':174,'sceneLead':256,'other':210}.get(tags[k][0],225)
        if any(s.endswith('/static') for s in tags[k]):maxdim=300
        tile.thumbnail((maxdim,maxdim),Image.Resampling.LANCZOS)
        tile.save(review/n)
        available[ident]=n
        return n
    for j,(tid,ks) in enumerate(byTex.items()):
        ba,ma=gettex(tid,old,game);bc,mc=gettex(tid,objs,cp)
        textures[tid]=dict(A=ma,CP=mc,users=ks)
        img=decode(bc,mc);ia=img if ma==mc else decode(ba,ma)
        for k in ks:
            m=meta[k];tile,m['geometry']=render(k,objs,img)
            m['CP']=digest(tile.tobytes())
            sameGeometry=m['sameObject'] and (not m['atlas'] or raw(m['atlas'])==old[m['atlas']].get_raw_data())
            if ma==mc and sameGeometry:m['A']=m['CP'];m['proof']='identical sprite + atlas + texture bytes'
            else:
                ta,m['geometryA']=render(k,old,ia)
                m['A']=digest(ta.tobytes());m['proof']='independent masked RGBA'
            m['changed']=m['A']!=m['CP']
            # No review export of whole combat body libraries. Keep only targeted examples.
            show=k in i['art'] or k in c['specialSprites'] or any(x.endswith('/static') for x in tags[k]) or any(x.startswith(('S1:44226/','S2:7466/')) for x in tags[k])
            if show and m['geometry'][3]:
                m['img']=thumbnail(k,tile,'CP')
                if m['changed']:m['imgA']=thumbnail(k,ta,'A')
        if j%90==0:print(j,tid,flush=True)
    leads=read('reports/task072/consumers.json')['sprites']
    verified=[x['portrait'][-1] for x in i['characters'].values() if x['db']]+['S2:1175','R:3124']
    for k in verified:assert meta[k]['A']==meta[k]['CP']==leads[k]['A']==leads[k]['CP'],k
    save('coverage',dict(sprites=meta,textures=textures,verified072=verified,geometryFields=['x','y','meshVertices','visibleBBox'],textureFields=['w','h','format','stream','offset','bytes','sha256'],method='Task072 mip0 mesh-masked RGBA。相同序列化对象、图集、纹理字节时只解一次。变更纹理上的各图按各自几何独立裁切。空 stream 为内嵌数据。图范围只列本次核对，非整图集排他证明。'))
    print('changed',sum(m['changed'] for m in meta.values()),'special',[(k,meta[k]['changed']) for k in c['specialSprites']])
if __name__=='__main__' and sys.argv[1]=='pixels':pixels()

def compare():
    from functools import lru_cache
    u,i,c,idn,b=map(report,['containers','inventory','components','identities','bundles'])
    m=report('coverage')['sprites'];x=b['sprites']
    assert x.keys()==u['sprites'].keys()
    copies=defaultdict(list)
    for k,z in {**m,**x}.items():
        copies[z.get('CP') or z['sha256']].append(k)
    @lru_cache(maxsize=80)
    def small(k):
        img=Image.open(review/(m.get(k) or x[k])['img']).convert('RGBA').resize((192,192),Image.Resampling.LANCZOS)
        return Image.alpha_composite(Image.new('RGBA',img.size,(108,108,108,255)),img).convert('RGB'),img.getchannel('A')
    def diff(a,b):
        ia,aa=small(a);ib,ab=small(b)
        d=ImageChops.difference(ia,ib);r,g,b0=d.split()
        change=ImageChops.lighter(ImageChops.lighter(r,g),b0).point(lambda n:255 if n>24 else 0)
        mask=ImageChops.lighter(aa,ab).point(lambda n:255 if n>30 else 0)
        ratio=lambda d:round(100*d.histogram()[255]/max(1,mask.histogram()[255]),3)
        return [ratio(ImageChops.multiply(change,mask)),ratio(ImageChops.difference(aa,ab).point(lambda n:255 if n>48 else 0)),change.getbbox()]
    variants={};units={};sharedFrames=defaultdict(list)
    for k,d in u['emotions'].items():
        if not d['slots']:continue
        anchor=frames(d['slots'][0])[0];std=idn['npc'][d['npc'][0]]['standard']
        bySlot=[];allframes=set()
        for index,slot in enumerate(d['slots']):
            fs=frames(slot);allframes.update(fs)
            for f in fs:sharedFrames[f].append([k,index])
            bySlot.append(dict(index=index,key=slot['emotion'],ids=fs,vsFirst=[diff(anchor,f) for f in fs]))
        variants[k]=dict(npc=d['npc'],anchor=anchor,standard=std,vsStandard=diff(anchor,std),slots=bySlot,nFrames=len(allframes),maxDelta=max(r[0] for slot in bySlot for r in slot['vsFirst']),standardMatches=[s for s in sorted(allframes) if x[s]['sha256']==m[std]['CP']])
    assert len(sharedFrames)==len([z for z in u['sprites'].values() if z['kind']=='dialogue'])
    for k,f in c['fixed'].items():
        ch=i['characters'][k];row=idn['npc'][ch['npc']];p=ch['portrait'][-1];e=variants[row['emotion']]
        def hits(tag):
            ids=[s for s,r in m.items() if k+'/'+tag in r['tags']]
            return dict(ids=ids,changed=sum(m[s]['changed'] for s in ids))
        assert not m[p]['changed'] and not m[row['standard']]['changed']
        units[k]=dict(name=ch['english'],portrait=p,npc=ch['npc'],standard=row['standard'],emotion=row['emotion'],nFrames=len(row['frames']),nSlots=row['slots'],compareSquareVsDialogue=diff(p,e['anchor']),cp={tag:hits(tag) for tag in ['static','body','head','face/'+f['sex'],'face/battle']},specialParts=sorted({s for a in (f['hair'],f['face']) if a in c['special'] for s in c['records'][a]['battle']}))
    assert len(units)==5 and not any(m[s]['changed'] for s in c['specialSprites'])
    main={s for k,z in m.items() if 'portrait' in z['tags'] for s in [k]}
    base={r['standard'] for r in idn['npc'].values()}-{None}
    focus=main|base|sharedFrames.keys()
    stats=dict(core=len(m),coreChanged=sum(v['changed'] for v in m.values()),bundle=len(x),coreBundleSame=sum(any(k in x for k in copies[z['CP']]) for z in m.values()),distinctRGBA=len(copies),dialogueGroups=len(variants),slots=sum(len(r['slots']) for r in variants.values()),slotDistinctSum=sum(len(z['ids']) for g in variants.values() for z in g['slots']),frames=len(sharedFrames),multiSlotFrames=sum(len(a)>1 for a in sharedFrames.values()),focusIDs=len(focus),focusHashes=len({(m.get(s) or x[s]).get('CP') or x[s]['sha256'] for s in focus}),stdOnFrame=sum(any(s in sharedFrames for s in copies[m[k]['CP']]) for k in base))
    save('variants',dict(stats=stats,groups=variants,multiSlot={k:v for k,v in sharedFrames.items() if len(v)>1},equalHashes={k:v for k,v in copies.items() if len(v)>1},five=units,misasaPair=diff('S2:1598','S2:1776'),method='焦点集为6专像、41标准图（含 Invisible）、534 表情帧。相同像素仍保留独立 ID。统计仅 coverage + bundles，不含 replicas。差异度用审图缩图归一到192方格，灰底最大通道差>24占可见并集百分比、alpha差>48比、差异框。标准图和首帧及同组各帧对齐原逻辑画布，未人工对脸配准。只作复用线索，不推定源图层或工时。'))
    print(stats)
    print([(v['name'],v['compareSquareVsDialogue']) for v in units.values()])
    print(sorted([(d['maxDelta'],d['vsStandard'][0],u['emotions'][k]['name'].split('_')[0]) for k,d in variants.items()],reverse=True))
if __name__=='__main__' and sys.argv[1]=='compare':compare()


def plan():
    u,i,c,idn,parts,variants,rep=map(report,['containers','inventory','components','identities','coverage','variants','replicas'])
    m=parts['sprites'];x=report('bundles')['sprites'];g=variants['groups']
    # Visual review of poses1/2. First letter denotes StandardSprite, then one per serialized emotion.
    assignments={
        'NinjaTrainer':'AABAAAA','DemonWitchAlternate':'AABAAAAA','TrainerArcaneKnight':'ABBBCB','Alissa':'AABC',
        'Priestess':'AAABAAAA','TrainerBard':'ABBCAB','Merchant':'ABB','Hopi':'AAAB','TrainerMage':'ABB CBBB',
        'DivineMessenger':'AABCCAAAAAA','Alchemist':'ABCD BBB B','Gilbert':'AAABAAA A','TrainerArcher':'AAABA',
        'TrainerPaladin':'AABAA','Falken':'ABBCBBBBBBBB','Tavernowner':'ABB CBBCCBBB','Blacksmith':'ABBB',
        'Fran':'AAABAA','TrainerMonk':'AABCC','Priest1':'ABBBBCC','NobleLady':'ABBCCDDB','Fiola':'ABCBDBBBBB','TrainerRogue':'ABBBC'}
    families={}
    for k,d in g.items():
        a=d['npc'][0];nm=idn['npc'][a]['name'];n=len(d['slots'])+1
        seq=assignments.get(nm,'A'*n).replace(' ','')
        assert len(seq)==n,(nm,n,seq)
        families[k]=dict(npc=d['npc'],poses=seq,units=len(set(seq)),name=nm,slots=len(d['slots']),frames=d['nFrames'])
    inputs={};copies=defaultdict(list)
    assert not x.keys()&rep['sprites'].keys()
    for k,r in {**m,**x,**rep['sprites']}.items():
        copies[r.get('CP') or r['sha256']].append(k)
    for k,r in rep['sprites'].items():
        assert all(m[v]['CP']==r['sha256'] for v in r['sameLocal'])
    shared={h:keys for h,keys in copies.items() if len(keys)>1}
    default=['S2:9064','R:19888','R:19915','S1:45712','S2:9065']
    expanded=default+['S1:45600','S1:45750','S1:45686','R:19901']
    def tier(npcs):
        chars=[idn['npc'][k]['character'] for k in npcs if idn['npc'][k]['character']]
        portraits={i['characters'][k]['portrait'][-1] for k in chars}
        if 'S2:9089' in chars:portraits.add('S2:1776')
        standards={idn['npc'][k]['standard'] for k in npcs}
        es={idn['npc'][k]['emotion'] for k in npcs}
        images={s for k in npcs for s in idn['npc'][k]['frames']}
        focus=portraits|standards|images
        hashes={(m[k]['CP'] if k in m else x[k]['sha256']) for k in focus}
        keys={k for h in hashes for k in copies[h]}
        return dict(npc=npcs,characters=chars,portraitOutputs=len(portraits),standardOutputs=len(standards),groups=len(es),poseBases=sum(families[k]['units'] for k in es),slots=sum(families[k]['slots'] for k in es),frames=len(images),focusIDs=len(focus),rgba=len(hashes),locations=Counter(k.split(':')[0] for k in keys),linkedSpriteIDs=len(keys),reviewOnlySpecial=len({s for k in chars for s in variants['five'][k]['specialParts']}))
    tiers=dict(minimum=tier(default[:1]),five=tier(default),M3=tier(expanded),allNonempty=tier([a for r in g.values() for a in r['npc']]))
    for t,v in tiers.items():print(t,{a:b for a,b in v.items() if a not in ('npc','characters')})
    technical={}; art=i['art']
    for k,z in i['characters'].items():
        if not z['db']:continue
        row=idn['npc'][z['npc']];p=z['portrait'][-1]
        focus=[p,row['standard'],*row['frames']]
        if k=='S2:9089':focus.append('S2:1776')
        technical[k]=dict(related={s:sorted(copies[m[s]['CP'] if s in m else x[s]['sha256']]) for s in focus},
            cp=variants['five'][k]['cp'],special=variants['five'][k]['specialParts'],
            artCandidates=[s for s,z1 in art.items() if z['english'].lower() in z1['name'].lower() and z1['category'] in ('scene','other','sceneLead')])
    summary=dict(core=len(m),bundle=len(x),additional=len(rep['sprites']),ids=sum(map(len,copies.values())),distinctRGBA=len(copies),distinctDimensionsAndRGBA=len({(tuple(d['wh']) if k in m else (d['w'],d['h']),d.get('CP') or d['sha256']) for k,d in {**m,**x,**rep['sprites']}.items()}),artBuckets=Counter(art[k]['category'] for k in m if k in art),verifiedPictures=sum(bool(d['typed']) for d in art.values()),tables=Counter(d['kind'] for d in rep['sprites'].values()))
    print(summary)
    cpdetail={}
    for k in c['extra']+c['special']+['S1:44226','S2:7526']:
        d=c['records'][k];s=sorted(set(d['M']+d['F']+d['battle'])-{None})
        cpdetail[k]=dict(name=d['name'],sprites=s,changed=[a for a in s if m[a]['changed']])
    save('production',dict(summary=summary,tiers=tiers,poseFamilies=families,technical=technical,sharedRGBA=shared,componentCoverage=cpdetail,
      model=['姿态分组取 poses1/2 接触表，首字母为标准图，随后按配置顺序各槽首帧。同一组内相同字母可共用主构图，面部、手、光效、配件和细微角度分层另审。跨组字母无关联。服装变化、手臂重排及视角变化可能改变估量。','专像按同姿态高分辨率母稿二次构图，Misasa 有印记开关。若画面细节或透视不够，每人另备一幅胸像。无原始分层工程可验证。创作姿态、输出槽、图像哈希及容器落点各自计算。','linkedSpriteIDs 包括范围内当前同哈希候选，不代表都需编辑。技术工作另按每个容器、包装器、图集、遮罩、替换、帧次、挂点和回归组计。AA、DLC 为现装只读证据，不属于 CP018。','最低价值为 Daryl 一组完整静态闭环，若只限六件则先做单张专像意向评估，不能验收对话或覆盖所有副本。M3 为五名队员及 Fiola、Falken、Eden、圣谕者四个高引用组。可选覆盖其余有槽组、4 条仅标准图记录、2 通用图、事件和战斗精选。四档嵌套，不累加。','优先序 Daryl → Alissa → Misasa → Selene → Elan，再集中审样四个常用 NPC。固定五组各检查特件，14 张不预设全需重画。保留独立武器、原 Q 版，暂不改通用占位及既有 P0/P1。'],
      coverage=['测量范围以 coverage.sprites 为准。inventory.art 的最终 typed 字段优先；SereneCrying 和四张 WizardKingStory 从初筛 sceneLead 补证为 scene。','职业主图、通用脸和四组职业附件为既有生产。各分支实际选中时固定人物间接受益，静态专像、标准图和特殊发脸未变，整人覆盖为部分且显示条件未知。'])
    )
    mark(['baseline','A','B','C'])
if __name__=='__main__' and sys.argv[1]=='plan':plan()

