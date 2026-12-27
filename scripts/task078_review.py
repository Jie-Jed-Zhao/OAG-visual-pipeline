"""Small local contact sheets and a self-contained static review page. No network."""
from task078_inventory import *
from PIL import Image,ImageDraw,ImageFont
from html import escape
u,i,c,idn,b,m,v=map(report,['containers','inventory','components','identities','bundles','coverage','variants'])
m=m['sprites'];x=b['sprites']; groups0=v['groups'];npc=idn['npc']
order=['S2:10937','S2:9040','S2:9089','S2:9131','S2:10944']
def asset(k):return m.get(k) or x[k]
def en(k):return (npc[k]['label'] or ['','',None,None,npc[k]['name']])[4].strip()
def sheet(name,rows,cols,w,h):
    image=Image.new('RGB',(cols*w,((len(rows)+cols-1)//cols)*(h+26)),(27,33,44));draw=ImageDraw.Draw(image)
    font=ImageFont.load_default(size=13)
    for index,(label,keys) in enumerate(rows):
        y=index//cols*(h+26);start=index%cols*w;cell=w//len(keys)
        draw.rectangle((start+2,y+2,start+w-2,y+h),fill=(94,100,113))
        for j,k in enumerate(keys):
            if not k:continue
            path=asset(k)['img'] if not k.startswith('img/') else k
            tile=Image.open(review/path).convert('RGBA');tile.thumbnail((cell-2,h-2),Image.Resampling.LANCZOS)
            image.paste(tile,(start+j*cell+(cell-tile.width)//2,y+h-tile.height),tile)
        if draw.textlength(label,font=font)>w-12:
            while draw.textlength(label+'...',font=font)>w-12:label=label[:-1]
            label+='...'
        draw.text((start+7,y+h+3),label,font=font,fill=(236,232,224))
    image.save(review/(name+'.png'))
def samples():
    rows=[]
    for k,g in groups0.items():
        vals=[(d[0],s) for t in g['slots'] for s,d in zip(t['ids'],t['vsFirst'])]
        rows.append((en(g['npc'][0])+'   /   '+str(len(g['slots']))+'   /   '+str(g['nFrames']),[g['standard'],g['anchor'],max(vals)[1]]))
    sheet('expressions',rows,4,344,106)
    for page in range(2):
        sheet('poses'+str(page+1),[(en(g['npc'][0])+'   /   '+str(g['npc'][0]),[g['standard']]+[t['ids'][0] for t in g['slots']]+[None]*(11-len(g['slots']))) for g in list(groups0.values())[page*17:page*17+17]],1,1200,90)
    rows=[]
    for k in order:
        f=v['five'][k];g=groups0[f['emotion']]
        rows.append((f['name']+'   /   '+k+'   /   '+f['portrait']+'   /   '+f['standard'],[f['portrait'],'S2:1776' if k=='S2:9089' else None,g['standard']]+[s['ids'][0] for s in g['slots']]+[None]*(4-len(g['slots']))))
    sheet('fixed',rows,1,1190,165)
    rows=[(k+' '+r['name'],[k]) for k,r in m.items() if i['art'].get(k,{}).get('category') in ('scene','sceneLead','other') and 'img' in r]
    sheet('narrative',rows,9,175,97)
if __name__=='__main__' and sys.argv[1]=='sheets':samples()

def page():
    plan=report('production');disp=report('display')
    outHTML=[];put=outHTML.append
    def pic(k,label='',path=None,small=False):
        if path is None:path=asset(k).get('img')
        if not path:return '<p>空图 / '+escape(k)+'</p>'
        title=(m.get(k) or u['sprites'].get(k) or {}).get('name','离线示意')
        caption=label or title
        return (f'<figure data-key="{k}"><a href="{path}" title="{escape(title)} · {k}"><img alt="{escape(caption)} {k}" src="{path}" loading="lazy"></a>'
          f'<figcaption>{escape(caption)}<code>{k}</code></figcaption></figure>')
    def zh(k):
        return npc[k]['label'][3] if npc[k]['label'] else '中文名未绑定'
    def title(k):return escape(zh(k)+' · '+en(k))
    def strip(keys,cl='grid'):return f'<div class="{cl}">'+''.join(pic(k) for k in keys)+'</div>'
    def details(k):
        row=npc[k];e=row['emotion'];g=u['emotions'][e];parts=[]
        if not row['slots']:return '<p>配置没有表情槽。标准图、占位和运行时回退须分开判断。</p>'
        for j,z in enumerate(g['slots']):
            pics=[]
            for a in frames(z):
                roles=[]
                for field,lab in [('base','基准'),('closed','闭口'),('open','开口')]:
                    arr=[z[field]] if field=='base' else z[field]
                    roles.extend(lab+(' '+str(n+1) if field!='base' else '') for n,r in enumerate(arr) if r==a)
                pics.append(pic(a,' / '.join(roles)+' · '+u['sprites'][a]['name']))
            parts.append(f'<div class="slot"><b>槽 {j+1}　情绪值 {z["emotion"]}</b><div class="frames">{"".join(pics)}</div></div>')
        gaps=disp['dialogueJoin']['speakers'].get(k,{}).get('unmatched',{})
        return (f'<p><code>{e}</code> · {escape(g["name"])}　{len(row["frames"])} 张独立帧。按配置列图，未推定帧时序。'
         +(' 未命中情绪值 '+escape(str(gaps))+'，实际回退未知。' if gaps else '')+'</p>'+''.join(parts))
    put("""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Task078 · 人物与叙事美术图录</title><style>
:root{--ink:#edf0f5;--muted:#b3bfd0;--bg:#101721;--panel:#1b2533;--line:#39485a;--accent:#f4cb88;--canvas:#616a78}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.62 "Microsoft YaHei UI",sans-serif}
main,nav{margin:auto;max-width:1490px;padding:0 3vw}nav{display:flex;align-items:center;flex-wrap:wrap;gap:6px 20px;padding-block:11px}header{border-bottom:1px solid var(--line);background:#141e2ceb;position:sticky;top:0;z-index:5;backdrop-filter:blur(16px)}
a{color:#a9e4dc;text-decoration:none}nav a:hover,summary:hover,a:hover{color:white;text-decoration:underline}nav strong{margin-right:auto;letter-spacing:.13em;color:var(--accent);font:600 13px Consolas,monospace}button,input{border-radius:5px;padding:8px 12px;background:var(--panel);border:1px solid #597087;color:inherit;font:inherit}button,summary{cursor:pointer}input{width:min(100%,390px)}
h1,h2,h3,h4{line-height:1.32;margin:0 0 10px}h1{font-size:clamp(27px,3.4vw,46px);font-weight:600}h2{font-size:25px;margin-top:42px}h3{font-size:20px}h4{margin-top:14px}p{color:var(--muted);margin:7px 0 14px}b,summary{color:var(--accent)}code,small{color:var(--muted);font:13px/1.55 Consolas,monospace;overflow-wrap:anywhere}section,article,details,h2{scroll-margin-top:90px}
.kicker{color:var(--accent);letter-spacing:.16em;font-size:12px;margin:27px 0 7px}.lead{max-width:90ch;font-size:16px}.shelf,.grid,.frames,.duo,.parts{display:grid;gap:12px}
.shelf{grid-template-columns:repeat(5,minmax(0,1fr))}.tile,article,.slot,details{border:1px solid var(--line);border-radius:9px;background:var(--panel);padding:14px;min-width:0}
.tile{display:block;color:var(--ink);padding:9px}.tile img{width:100%;display:block;background:var(--canvas);aspect-ratio:1/1;object-fit:contain;border-radius:5px}.tile h3{font-size:17px;margin:10px 0 4px}.tile span{display:block;font-size:13px;color:var(--muted)}
article{margin:16px 0;padding:20px}details{margin:10px 0}details>summary{font-weight:600}details[open]>summary{margin-bottom:10px}.slot{margin:10px 0;background:#151f2a}
.duo{grid-template-columns:repeat(3,minmax(0,1fr))}.grid{grid-template-columns:repeat(auto-fill,minmax(153px,1fr))}.frames{grid-template-columns:repeat(auto-fill,minmax(195px,1fr))}.parts{grid-template-columns:repeat(auto-fill,minmax(142px,1fr))}
figure{margin:0;min-width:0}figure img{width:100%;display:block;object-fit:contain;background:var(--canvas);border-radius:5px;height:170px}.duo img{height:clamp(185px,22vw,320px)}.parts img{height:134px}.frames img{height:216px}
figcaption{font-size:13px;overflow-wrap:anywhere;margin:6px 0;text-align:center}figcaption code{display:block;font-size:12px}figure img:hover{outline:2px solid var(--accent)}
.badge{padding:3px 9px;background:#3a342b;border:1px solid #69523b;color:var(--accent);font-size:13px;border-radius:4px;display:inline-block;margin-right:10px}
.row{display:flex;gap:14px;align-items:center;flex-wrap:wrap}.note{border-left:3px solid #d8a969;padding:8px 16px;margin:18px 0;background:#292b32;color:#f5dcb3}.index a{display:inline-block;margin:5px 17px 5px 0}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid var(--line);text-align:left;padding:9px 7px;vertical-align:top;overflow-wrap:anywhere}th{color:var(--accent)}.scroll{overflow:auto}footer{padding:28px 0 55px}
dialog{background:var(--panel);border:1px solid var(--line);max-width:94vw;color:inherit;border-radius:10px}dialog::backdrop{background:#04080ddb}dialog img{display:block;width:min(75vw,650px);height:70vh;object-fit:contain;background:var(--canvas);margin-top:8px}dialog button{float:right}
@media(max-width:900px){.shelf{grid-template-columns:repeat(2,minmax(0,1fr))}header{position:static}.duo{grid-template-columns:repeat(2,minmax(0,1fr))}.frames,.grid,.parts{grid-template-columns:repeat(2,minmax(0,1fr))}article{padding:12px}.slot{padding:7px}nav{font-size:13px}.frames img{height:155px}}
</style><header><nav><strong>TASK 078　/　M3·5</strong><a href="#top">总览</a><a href="#fixed">五人详图</a><a href="#npc">对话与表情</a><a href="#scene">叙事图</a><a href="#battle">战斗</a><a href="#gaps">例外</a><a href="#matrix">路径与证据</a><button id="bg">切换底色</button></nav></header>
<main id="top"><div class="kicker">OUR ADVENTURER GUILD　 /　 CP018　 /　 私人离线审阅</div><h1>固定角色与叙事美术图录</h1>
<p class="lead">先看五人的身份、服装和神态。点击角色查看专像、对话图和默认职业战斗示意。图像相同的原版 A 与 CP018 共用一张缩图。所有战斗合成都来自离线资源。</p><div class="shelf">""")
    notes=[
      '建议首样。蓝发分束、挑眉、腰侧手势与肩甲留白固定，先建立胸像与对话构图的复用方法。AA 另有角色和专像，须双路径核对。',
      '第二样。保留发带、辫子、手套与局促感。由抚胸到抱臂再到侧脸落泪，需单独处理手、视角和情绪强度。另次主教观察不能填入预览职业。',
      '同人双版。检查面颊印记和眼神，事件结果的无印记引用已确认，触发条件与持久性未知。两版均有独立 AA 对象。',
      '共享件压力样本。保留交臂、阴影和锐利眼神。CustomFace01 与 Freckles 都挂 S2:1139，修改时必须双向检查。',
      '复用样本。正视站姿、厚肩甲和颈部负空间稳定，检查四种情绪的细节与开闭口。ELAN_01 经本地化键对应 ELAN。']
    for j,k in enumerate(order):
        d=v['five'][k];a=d['npc'];p=d['portrait']
        put(f'<a class="tile" href="#{d["name"]}"><img src="{m[p]["img"]}" alt="{d["name"]} {p}"><h3>{title(a)}</h3><span>0{j+1}　{d["nSlots"]} 槽　{d["nFrames"]} 帧　{p}</span></a>')
    put("""</div><div class="note">人工确认 Daryl 和 Alissa 可预览进阶职业战斗外观。安装身份、具体职业及部件保留未知。此观察不验证 CP018、实际战斗、转职后的专像或其他人物。</div>
<div class="index"><a href="fixed.png">五人静态横排 ↗</a><a href="expressions.png">34 组表情速览 ↗</a><a href="poses1.png">姿态表 1 ↗</a><a href="poses2.png">姿态表 2 ↗</a><a href="narrative.png">事件与技能树接触表 ↗</a></div>
<h2 id="fixed">01　五名固定队员</h2><p>五张默认专像与弥砂莎的无印记版均未变。各自标准图、表情资源与职业根分开核对。专像不要求随职业重绘。缩图可点开，Esc 关闭。</p>""")
    for j,k in enumerate(order):
        d=v['five'][k];row=i['characters'][k];a=d['npc'];f=c['fixed'][k];sex=f['sex'];p=d['portrait'];std=d['standard']
        cp0=d['cp'];s=f[sex]['static'][0];name=d['name']
        put(f'<article id="{name}"><h3><span class="badge">0{j+1}</span>{title(a)}</h3><code>{k} → {row["portrait"][1]} → {p}　 /　 NPC {a} → {std}</code><p>{notes[j]}</p>')
        put('<div class="duo">'+pic(p,'专像 · A 与 CP018 一致')+pic(std,'标准对话图 · A 与 CP018 一致')+pic(k,'CP018 离线示意 · 默认 '+f['className'],'img/pose_'+k.split(':')[1]+'.png')+'</div>')
        if j==2:put('<div class="row">'+pic('S2:1776','无印记专像 · S2:10727')+'<span>事件结果 S2:10282 +852　→　S2:10727 +92　→　S2:1776</span></div>')
        put(f'<p>默认 {f["className"]}　{f["classID"]}　/　{f[sex]["root"]}　·　{c["records"][f["hair"]]["name"]} {f["hair"]}　·　{c["records"][f["face"]]["name"]} {f["face"]}<br>职业主图已变，默认根躯干 {cp0["body"]["changed"]}/{len(cp0["body"]["ids"])} 图变化。特殊件均未变。'
          +(f'通用脸静态 {cp0["face/"+sex]["changed"]}/{len(cp0["face/"+sex]["ids"])}、战斗 {cp0["face/battle"]["changed"]}/{len(cp0["face/battle"]["ids"])} 图变化。' if j!=3 else '专用脸没有静态槽。')
          +('余下两件 R:1931 和 R:4121 无可见像素。' if j==0 else '')+'改动数仅表示 mip0 差异，未变项不自动列为待绘。</p>')
        put(f'<details><summary>表情细看　{d["nSlots"]} 槽 · {d["nFrames"]} 帧</summary>'+details(a)+'</details>')
        put('<details><summary>特殊战斗件、职业主图与肤色层</summary>'+strip(d['specialParts'],'parts')+'<div class="duo">'+pic(s,'职业主图 · 原版 A',m[s]['imgA'])+pic(s,'职业主图 · CP018')+'</div>'+strip([z for z in f[sex]['static'][1:] if z],'parts')+'</details></article>')
    put("""<h2 id="npc">02　NPC 与对话表情</h2><p>59 条 NPC 记录，42 份表情配置。34 份非空，共 163 槽、534 个独立帧。此处按表情配置分组，共享者并列。姿态表每行先列标准图，随后为各槽第一帧。速览三列为标准图、第一帧、与第一帧差异最大的样本。</p>
<div class="row"><input type="search" id="q" placeholder="按中英文名、记录 ID 或别名筛选" aria-label="筛选 NPC"><span id="count"></span></div>""")
    for group in sorted(groups0,key=lambda g:-sum(u['speakers'].get(k,{}).get('lines',0) for k in groups0[g]['npc'])):
        z=groups0[group];keys=z['npc'];a=keys[0];row=npc[a];other=row['other']
        label=' ／ '.join(title(k) for k in keys)+('　别名 '+escape(other[3]+' · '+other[4]) if other else '')
        hits=sum(u['speakers'].get(k,{}).get('lines',0) for k in keys)
        rank='固定' if row['character'] else 'M3' if a in plan['tiers']['M3']['npc'] else '扩展'
        meta=' '.join(keys+[group]+[npc[k]['name'] for k in keys])
        put(f'<details data-search="{escape(meta)}"><summary>{label}　<small>{rank}　·　{len(z["slots"])} 槽 / {z["nFrames"]} 帧　·　{hits} 行引用　·　{" / ".join(keys)}</small></summary>')
        put('<p>'+row['identityScope']+'。配置来源在六件外。标准图未变。姿态估计 '+str(plan['poseFamilies'][group]['units'])+' 组。对话引用含隐藏行，次数仅供排查。'+('　共用配置和标准图，改动影响两条记录。' if len(keys)>1 else '')+'</p>')
        put('<div class="frames">'+pic(z['standard'],'StandardSprite')+''.join(pic(t['ids'][0],'情绪值 '+str(t['key'])) for t in z['slots'])+'</div>')
        put('<details><summary>全帧与开闭口引用</summary>'+details(a)+'</details></details>')
    put('<h3 style="margin-top:24px">仅标准图、共享通用与无图记录</h3><p>空白占位示例见 <a href="img/AA_8832311925059657566.png">AA:8832311925059657566 · 全透明</a>。图像无可见内容，保留原状。</p>')
    for s in dict.fromkeys(d['standard'] for d in npc.values() if not d['frames']):
        keys=[k for k,r in npc.items() if r['standard']==s and not r['frames']]
        labels=' ／ '.join(title(k)+' '+k+(' · '+npc[k]['other'][3]+' '+npc[k]['other'][4] if npc[k]['other'] else '') for k in keys)
        put(f'<details data-search="{escape(labels)}"><summary>{npc[keys[0]]["kind"]}　{labels}</summary><p>空表情配置。各条 ID 独立，未据图像合并身份。'+('透明占位。' if s=='S1:1892' else '')+'</p>'+('<div class="frames">'+pic(s)+'</div>' if s and s!='S1:1892' else '')+'</details>')
    put("""<h2 id="scene">03　叙事画面与关联图</h2><p>按字段核实的 145 张包括事件、对话背景和过场画面。其余列作候选。画面上的人物归属与运行时可见性另核。部分条目可能涉及剧情。</p>""")
    for heading,choose in [('五人关联线索',lambda k:k in {s for t in plan['technical'].values() for s in t['artCandidates']}),('事件与对白 · 已核字段',lambda k:i['art'][k]['typed']),('事件和群像 · 其他候选',lambda k:i['art'][k]['category'] in ['scene','sceneLead'] and not i['art'][k]['typed']),('技能树、职业插画、回退与未分配图',lambda k:i['art'][k]['category']=='other')]:
        ks=[k for k in m if k in i['art'] and choose(k)]
        put(f'<details><summary>{heading}　{len(ks)}</summary>'+strip(ks)+'</details>')
    put("""<h2 id="battle">04　战斗与共用风险</h2><p>离线示意按 CP018 默认职业、静止姿态和预制武器装配。染色、实际武器、遮发、动作和挂点可随状态变化。角色预览没有在本任务运行。</p>
<h3>特殊件与替换线索</h3><p>S2:1139 在 Selene 的 CustomFace01 和 Freckles 两个预制层级中共用。龙怒脸存在，谁在何时赋予临时脸仍未知。保留四组职业附件，独立武器不计入制作。</p>""")
    put(strip(sorted({k for a in ['S1:44226','S2:7466'] for k in plan['componentCoverage'][a]['sprites']}),'parts'))
    put('<h3 style="margin-top:25px">NPC 战斗肖像抽样</h3><p>190 条战斗记录中 138 条经 GUID 与子对象接到 120 图，52 条肖像 GUID 为空。包外共核对 122 图，另两张未由此数组绑定。下列只展示 17 个代表样本。点击可看缩图，完整映射见 identities.json。</p><div class="grid">')
    for k,d in x.items():
        if d['img'] and u['sprites'][k]['kind']=='battle':
            owners=idn['battleOwners'].get(k,[])
            put(pic(k,u['sprites'][k]['name']+' · '+(' / '.join(owners) or '未绑定')))
    put('</div>')
    put("""<h2 id="gaps">05　身份未决、包外来源与例外</h2>
<article><h3>奥拉　/　身份未知</h3><p>人工见过女性主教“奥拉”。已查本地表没有独立命中，“莱奥拉”只构成子串。未指派英文名、头像或生成机制。艾莉莎的默认法师与曾见主教可并存。</p>
<h3>同名、同图与别名</h3><p>魔巫女两条同键记录有不同外形，其中一条与神秘的女人共图。圣谕者与莉莉、铁壁护卫与泰德里克各为同记录备用名。通用冒险者、旁观者、信件和声音不按逻辑条目新增独立绘制。配置还含剑与宝珠。</p>
<h3>AA 与 DLC 是独立容器</h3><p>534 表情、122 战斗肖像、9 个标准图对象和另外 199 个复本按容器与 PathID 独立编号。AA 有达瑞尔与弥砂莎角色副本、三份专像和无印记事件路径。相同 RGBA 不说明谁先加载。修改包外资源需另行授权，先明确依赖、目录关联、独立备份与回退方法。当前 CP018 始终为六件。</p>
<p>未由本次战斗数据库绑定的 BanditKingUltimate 和 Unknown 已列在战斗抽样中。R:3273 是全局 Unknown 候选。未证其与无图 NPC 的实际回退关系。</p></article>
<h2 id="matrix">06　显示路径与证据</h2><p>展开查看依据和最小区分方法。H77 是历史验收，H78 系列是本次人工陈述。候选指针、静态方法和实机观察分列。</p>""")
    for r in disp['matrix']:
        put('<details><summary>'+r['context']+'</summary>'+''.join('<p><b>'+lab+'</b>　'+escape(str(r[key]))+'</p>' for key,lab in [('serialized','序列化'),('inference','推断'),('unknown','待证'),('future','未来可选核验')])+'<code>'+escape(' / '.join(r['methods']+r['human']))+'</code></details>')
    put('<footer><div class="index"><a href="../../../docs/task078.md">调查说明</a>'+''.join(f'<a href="../../../reports/task078/{key}.json">{key}</a>' for key in ['baseline','inventory','identities','containers','components','display','coverage','variants','bundles','replicas','production','assembly','validation','resume'])+'</div><p>本地调查图录 · 仅供个人审阅 · 未制作、未部署、未启动游戏</p></footer></main>')
    put("""<dialog><button>关闭</button><span></span><img alt="审阅放大图"></dialog><script>
const $=s=>document.querySelector(s), modal=$('dialog'), rows=[...document.querySelectorAll('[data-search]')];
function filter(){const q=$('#q').value.trim().toLowerCase();let count=0;rows.forEach(d=>{d.hidden=!(d.dataset.search+' '+d.querySelector('summary').textContent).toLowerCase().includes(q);if(!d.hidden)count++});$('#count').textContent=count+' 个分组'}
$('#q').oninput=filter;filter();let bg=0;$('#bg').onclick=()=>document.documentElement.style.setProperty('--canvas',['#616a78','#f3ebda','#29303e'][++bg%3]);
document.querySelectorAll('figure a').forEach(a=>a.onclick=e=>{if(!modal.showModal||e.ctrlKey||e.metaKey)return;e.preventDefault();$('dialog img').src=a.href;$('dialog span').textContent=a.title;modal.showModal()});
$('dialog button').onclick=()=>modal.close();modal.onclick=e=>{if(e.target===modal)modal.close()}
</script></html>""")
    (review/'index.html').write_text('\n'.join(outHTML),'utf8')
    mark(['baseline','A','B','C','D'])
if __name__=='__main__' and sys.argv[1]=='page':page()

