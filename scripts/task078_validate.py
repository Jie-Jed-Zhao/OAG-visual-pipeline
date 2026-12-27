"""Check local evidence and review. 'check' never writes. 'finish' records the check and the manifest."""
from task078_inventory import *
from html.parser import HTMLParser
from PIL import Image

class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.pics=[];self.key=None;self.stack=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:
            assert d['id'] not in self.ids
            self.ids.add(d['id'])
        if tag in ('article','details','div','figure','section','main','table','dialog'):self.stack.append(tag)
        if tag=='figure':self.key=d['data-key']
        if tag=='a':self.links.append(d['href'])
        if tag=='img':
            assert d['alt'].strip()
            if d.get('src'):
                if self.key:assert self.key in d['alt']
                self.pics.append((self.key,d['src']))
    def handle_endtag(self,tag):
        if tag in ('article','details','div','figure','section','main','table','dialog'):assert self.stack.pop()==tag
        if tag=='figure':self.key=None

def validate(finish):
    base=report('baseline');c,i,u,v,p,idn,d,b,r,a=[report(k) for k in ('components','inventory','containers','variants','production','identities','display','bundles','replicas','assembly')]
    m=report('coverage')['sprites'];x=b['sprites'];reviewpath=review/'index.html'
    assert git('rev-parse','HEAD','HEAD^').split()==base['headParent']
    assert git('-c','core.quotePath=false','status','--short','--untracked-files=no').splitlines()==base['tracked']
    inputs={}
    for dep in [base,c,u,b,r,a,{'inputs':d['inputsSHA256']},i['scope']]:
        for path,h in dep['inputs'].items():
            key=str(Path(path));assert inputs.setdefault(key,h)==h,(path,h)
    for path,h in inputs.items():
        assert sha(path)==h,(path,h)
    print(len(inputs),'input hashes OK',flush=True)
    inputs={k:h for k,h in inputs.items() if not k.startswith(str(out)+'\\')}
    assert len(i['characters'])==15 and len(i['templates'])==23 and len(i['npc'])==59 and len(i['battle'])==190
    assert not i['scope']['failedTypeTree'] and not u['exceptions'] and not r['exceptions']
    assert u['completeRead']['DialogueScene']==661 and sum(s['lines'] for s in u['speakers'].values())==6110
    assert len(d['matrix'])==11 and d['UIUnion']['total']==386
    ev=d['observations']['H78b']
    assert set(ev['identities'])=={'Daryl','Alissa'} and all(ev[k] is None for k in ('installation','advancedClasses','componentRetention'))
    assert len(c['special'])==6 and len(c['specialSprites'])==14 and len(c['mounts'])==54
    assert {row[0] for row in c['treeLinks']['S2:1139']}=={'S2:7467','S2:7466'}
    assert {z['renderer'] for z in c['spriteRenderers']['S2:1139']}=={'S2:5955','S2:6092'}
    assert not any(m[k]['changed'] for k in c['specialSprites'])
    assert all(not z['changed'] for k,z in m.items() if k in i['art'])
    assert m['R:3001']['changed'] and not m['R:3001']['sameObject']
    assert i['replacements']['S2:10282']['target']=='S2:10727' and i['portraits']['S2:10727']['sprite']=='S2:1776'
    assert len(i['portraits'])==6 and sum(z['custom'] for z in i['templates'].values())==5
    expected={'S2:10937':('Daryl','S2:10725','S2:1631','S2:9064','S2:1175',2,8),
              'S2:9040':('Alissa','S2:10724','S2:1562','R:19888','R:3124',3,12),
              'S2:9089':('Misasa','S2:10728','S2:1598','R:19915','R:3662',1,4),
              'S2:9131':('Selene','S2:9134','S2:2291','S1:45712','S1:2063',3,10),
              'S2:10944':('Elan','S2:10726','S2:2313','S2:9065','S2:2192',4,16)}
    html=reviewpath.read_text('utf8')
    for k,(name,ptr0,sp,npc,std,slots,nframes) in expected.items():
        ch=i['characters'][k];f=c['fixed'][k];z=idn['npc'][npc]
        assert ch['english']==name and ch['portrait'][1:]==[ptr0,sp] and ch['npc']==npc
        assert i['portraits'][ptr0]['sprite']==sp and m[sp]['wh']==[1024,1024]
        assert z['standard']==std and z['slots']==slots and len(z['frames'])==nframes
        assert u['characterFields'][k]['CustomPortrait']==ptr0 and u['labels'][k]==u['labels'][npc]
        assert z['character']==k and z['lines']>0 and any(row[0]==k for row in i['portraits'][ptr0]['consumers'])
        assert any(row[0]==npc for row in i['art'][std]['candidates'])
        assert m[f[f['sex']]['static'][0]]['changed']
        main=html.split('<article id="'+name+'">')[1].split('</article>')[0]
        assert all(val in main for val in [k,sp,std,ptr0,npc,f['classID'],f['hair'],f['face'],*z['frames'],*v['five'][k]['specialParts']])
        asm=a['examples'][k]
        assert asm['character']==k and asm['hair']==f['hair'] and asm['face']==f['face'] and asm['root']==f[f['sex']]['root']
        assert sha(asm['image'])==asm['sha256']
        with Image.open(asm['image']) as im:
            left,top,right,bottom=im.getbbox()
            assert min(left,top,im.width-right,im.height-bottom)>0
    assert set(v['five'])==expected.keys()==set(a['examples'])
    assert len(u['emotions'])==42 and len(v['groups'])==34
    frames0={s for z in u['emotions'].values() for slot in z['slots'] for s in frames(slot)}
    assert len(frames0)==534 and all(s in html for s in frames0)
    assert sum(len(z['slots']) for z in u['emotions'].values())==163 and len(v['multiSlot'])==13
    assert len(idn['battleOwners'])==120 and 'S2:8096' in idn['battleOwners']['AA:1917003224324467032']
    assert all(z['local'] for ff in ('bundleNPC','bundleCharacter','bundleBase') for z in u[ff].values())
    assert len(m)==810 and sum(d['changed'] for d in m.values())==225
    assert len(x)==665 and len(r['sprites'])==199 and all(v0['sameLocal'] for v0 in r['sprites'].values())
    assert len(m.keys()|x.keys()|r['sprites'].keys())==p['summary']['ids']==1674
    assert len({z['CP'] for z in m.values()}|{z['sha256'] for z in x.values()}|{z['sha256'] for z in r['sprites'].values()})==1274
    for name0,t in p['tiers'].items():
        ns=[idn['npc'][k] for k in t['npc']]
        assert sum(len(u['emotions'][e]['slots']) for e in {q['emotion'] for q in ns})==t['slots']
        assert len({s for q in ns for s in q['frames']})==t['frames']
        assert sum(t['locations'].values())==t['linkedSpriteIDs']
    page=Page();page.feed(html);page.close();assert not page.stack
    files={p.relative_to(review).as_posix() for p in review.rglob('*.png')}
    assert files=={n for k,n in page.pics}|{n for n in page.links if n.endswith('.png')}
    for k,n in page.pics:
        if k in expected:assert n=='img/pose_'+k.split(':')[1]+'.png'
        elif k:assert n in [(m.get(k) or x[k]).get(field) for field in ('img','imgA')]
    def checklink(folder,n):
        if n.startswith('#'):assert n[1:] in page.ids;return
        assert ':' not in n and not n.startswith(('/','\\'))
        target=(folder/n).resolve()
        assert target.is_relative_to(Path.cwd()) and (target.is_file() or finish and target==(out/'validation.json').resolve()),n
    for n in page.links:checklink(review,n)
    for link in re.findall(r'\]\(([^)]+)\)',Path('docs/task078.md').read_text('utf8')):checklink(Path('docs'),link)
    for n in sorted(files):
        with Image.open(review/n) as im:
            im.load();assert im.format=='PNG'
            if n.startswith('img/'):
                assert im.mode=='RGBA'
                assert bool(im.getbbox())==(n!='img/AA_8832311925059657566.png'),n
    for k,z in {**m,**x}.items():
        if not z.get('img'):continue
        w,h=z.get('wh') or [z['w'],z['h']]
        with Image.open(review/z['img']) as im:
            assert abs(im.width*h-im.height*w)<=max(w,h),k
    print(len(files),'PNG,',len(page.links),'links,',len(page.pics),'images OK',flush=True)
    counts=dict(PNG=len(files),links=len(page.links),imgTags=len(page.pics),protectedHashes=len(inputs),characters=15,npc=59,templates=23,battle=190,slots=163,frames=534,combatSpecial=14,shared='S2:1139',ui=386,IDs=1674,rgba=1274)
    if not finish:
        state=report('resume')
        assert state['completed'][-1]=='validation' and not state['remaining'] and state['inputs']==inputs
        for path,h in state['outputs'].items():assert sha(path)==h,path
        print('Read-only check PASS',len(state['outputs']));return
    save('validation',dict(status='PASS',counts=counts,checks=['HEAD、父提交、工作树已跟踪差异、完整输入 SHA-256、保护源与 6+6+6 文件复核','五人角色键、模板、专像及 NPC 双向、14 件与雀斑双渲染器、职业主图、场景、显示矩阵与人工边界','身份、帧、重复哈希、关联位置、所有图链、PNG 解码、透明度、比例、装配边界、人物卡和审图标签'],limits=['HTML 采用结构和本地链接检查，未测浏览器排版。接触表与装配另作目视检查。','未运行游戏。未核动态载入优先级、转职后状态、所有屏幕、动画、材质或低 mip。','仅抽查 17 张战斗肖像缩图，122 张有像素记录。2 个零尺寸对象共享空字节哈希，另有透明占位。','对齐指针和名字不单独证明消费者。仅区分可复核记录，未把候选当作全剧情人数。'],questions=['同 ID 的角色是否由不同 UI 使用不同容器','原生、用户图、专像实际开关及 Misasa 替换作用域','缺表情键时的实际回退','两名预览样本的具体职业、安装与特殊部件显隐','奥拉的独立身份']),True)
    mark(['baseline','A','B','C','D','validation'],'PASS')
    state=report('resume');prefix=r'.\.venv\Scripts\python.exe -B -X utf8 scripts\task078_'
    state.update(inputs=inputs,next=prefix+'validate.py check',root=str(Path.cwd()),reusable='已完成全部阶段。优先使用现有报告和图录。check 只读重验，无需重新分析。输出哈希不含 resume 自身。',recovery='仅在证据缺失时按依赖从缺失步骤续作，先核验输入和已有哈希。路径受限须保留严格解析。出现身份不符或同名非任务文件即停相应写入。命令顺序为基线、容器元数据、部件、核心与引用补读、身份、矩阵、像素与复本、估算、装配与图录、验证。docs/task078.md 为人工编排说明，非自动覆盖。',commands=[prefix+n for n in ['inventory.py baseline','containers.py metadata','components.py','inventory.py core','inventory.py pictures','inventory.py A','display.py','containers.py pixels','coverage.py pixels','containers.py replicas','coverage.py compare','review.py sheets','coverage.py plan','assembly.py --write','review.py page','validate.py finish','validate.py check']])
    save('resume',state,True)
if __name__=='__main__':
    assert sys.argv[1:] in (['finish'],['check'])
    validate(sys.argv[1]=='finish')
