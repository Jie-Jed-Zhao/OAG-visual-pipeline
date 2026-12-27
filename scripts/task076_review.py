"""Collate the inspected, independently decoded plates. No candidate writes."""
from task076 import *
import re,html
decisions={
 '04':['B','深边斜披、受力折褶与短横缚','交叠窄领、三重束腰与结带','自由活动的上肢仍是重点，橙黑色块比细缝更能保留专业感','缩图男款仍素，女款腰褶较硬','橙布与深色交边。保留护腕和肢体'],
 '05':['A','弧面中脊、下缘青钢护条与铆钉','收腰短胸甲改叠层与下护缘','保留紫布与轻量感，介于 07 的革片和 08 的高反差板甲之间','胸前小钉在缩图弱，长枪依赖前景排序','原战斗胸甲已有钢板分界、紫布和深色下缘，静态增量只涉及局部做工，保留'],
 '08':['B','收起近侧毛领下沿，改银蓝咬合胸板及纵向折脊','上胸与腰侧分片、蓝钢托架和侧扣','去掉大部分毛领面积后胸甲仍有银蓝折面，缩图强于 05、09','男毛领转折硬，女侧板偏图形化，战斗男款胸前被毛领遮挡较多','钴蓝甲片和胸前浅色折面，保留毛领外缘与持枪点'],
 '16':['B','铜盔式肩壳与菱脊腹甲，深棕反射','同材质肩壳与分段收腰护腹','绿领与暖铜分开，较 13 有厚度，和 19 的礼金可分','亮肩与金甲的距离仍须人眼判断','铜面亮带和肩边，保留绿披与裙摆'],
 '17':['主图与 Front 联动','立领内衬、星盘披肩、斜裁胸襟并避让握杖线','立领包边、星盘与短斗篷，保留底影两槽','紫色高领在 169 宽可读，较 10 有仪式感，和 27 横向披肩区分','女 10 原本已精致，女 17 装饰等级仍待审。长辫与前领可交叠','紫披风、短领与胸扣，保留手套和杖挂点'],
 '18':['B','冷蓝钢面、侧向反射与重新定形的朱红围巾','校正偏灰紫钢色，保留短胸甲和皮腰封','男女肩部与胸缘受光统一，保留两种剪裁和腕甲','皮带深浅、反光面积与剑柄本身仍不同','075 战斗已是同组钢色、红巾和相近剪裁，保留'],
 '19':['B','护肩竖棱、暗铜折返和叠片护腹','缩小肩壳并重做短胸甲和礼装扣','红色衬层与金色错开，暗面改善平滑胶感','曲面高光仍强，红宝石与金属的对比待人审','金属分段映射、肩甲受光和红扣，保留红布'],
 '21':['B','层叠暖皮、牙饰、肩扣、带扣和护臂','短猎装、斜挎猎具和不等长兽牙','近侧暖毛与冷绿皮具可分，和 08 有别。较 20 有专属战利品','远肩保留旧毛束，缩图兽牙与护臂做工较弱','调整皮革与躯干牙饰，小尺寸变化克制'],
 '23':['B','紫黑新月肋甲、披领与外臂甲','收身暗甲、偏斜月牙和护臂','亮冷核心与暗布分开，缩图仍明显区别于 14','女版下腹反射与披风深影易压暗','暗紫甲料与青色核心，保留撕裂披风及双手槽'],
 '25':['B','双层交领、翻袖与圆玉结','偏襟内外袍、袖缘、扁带与腰玉','与 04 相比，冷白交领和长线条在缩图仍可区分','女款肩量小，宗师感与原 075 男款的差距需人审','青白交襟与暗带，保留全套身法和剑挂点'],
 '26':['B','翼片肩壳、深蓝银板接缝和胸脊','缩窄翼片并适应胸腰转折','比 13、16 更高耸，蓝影压住白色高光，区别于 22 红甲','肩片仍偏规整。长发或须强制套盔会外露','冷色板甲层次与胸脊，保留共享盔与红披风'],
 '27':['B','厚绒披肩、倒折缎边、月牙链与石榴红垂饰','开领处偏斜披肩与斜裁缎带，保留下腰坠','横向酒红披肩和弯月在无帽时仍不同于 17，配帽气势更强','男帽檐压眼，肩面偏平面化。女长辫可遮饰物','酒红披风、绘制月牙，保留共用帽及杖槽']}
exceptions=[
 ['美术待审','优先看 04 与 25 的克制程度、08 毛领与胸前折面、19 的金属感、21 缩图牙饰、26 肩甲和 27 披肩。男女发须有意固定。'],
 ['压缩与轮廓','内部结构重画。沿用全部 Alpha、网格与 UV，没有扩大肩部的外部边界。远 mip 和原有细线仍可弱化。'],
 ['遮挡与动作','强制搭配 26 盔可露长发和胡须，27 帽檐压发。05 枪与 17 领片按静态层次合成。离线头身可错开，例见 05 攻击、17F 受击、25 跳跃、26 攻击、22 龙怒。'],
 ['蒙皮','05M、21F、27F 待机的 3 个既有渲染器合计 45 个权重和为零的顶点按节点投影，均未改对应 Sprite。'],
 ['换装','仅将现有装备件按同手、同序数组代入。09 的 AttackAlt 缺数组，末行仅是假设。25 只有主剑槽。JotunGreatsword 是 1+1 布局。无实机选择或稀有度结论。'],
 ['间接引用','17F 主图与前景、27 帽各有 8 个 Image 预置命中，S3 沿用 072。事件、物品条件与字体中的对齐数值不能确认是 Sprite 消费者。']]
def finish():
 build=a.candidate();L=j(R/'ledger.json');poses=j(R/'poses.json');study=j(R/'weapons.json');rows0=j(R/'comparison.json')['rows']
 assert study['candidate']==build['identity']==j(R/'comparison.json')['candidate']==j(R/'audit.json')['candidate']
 assert len(rows0)==24 and sum(bool(v['heuristic']) for v in rows0.values())==1
 assert len(L)==24 and sum(len(row) for row in poses.values())==128 and sum(s['change'] for row in poses.values() for s in row.values())==108
 assert len(j(R/'controls.json')['P0'])==98
 block=[];links=set()
 def link(name,label):
  name+='.png';assert (V/name).is_file(),name;links.add(name)
  return '<a href="'+name+'">'+html.escape(label)+'</a>'
 for i,u in L.items():
  method,m,f,note,uncertain,reason=decisions[i[:2]]
  assert u['integration']==build['identity'] and u['verification']=='OFFLINE_VERIFIED'
  u.update(method=method,correction=m if i[-1]=='M' else f,battleDecision=reason,assessment=note,uncertainty=uncertain,review='INTERNAL_ART_REVIEWED',runtime='RUNTIME_NOT_TESTED',views=[i+'.png','pair-'+i+'.png','pose-'+i+'.png'],checkedPoses=len(poses[i]),changedPoses=sum(e['change'] for e in poses[i].values()))
  block.append('<tr><td>'+i+' '+u['zh']+'</td><td>'+u['correction']+'</td><td>'+('同步 '+str(len(u['battle']))+' 件' if u['battle'] else '保留')+'</td><td>'+link(i,'立绘')+' '+link('pair-'+i,'前后')+' '+link('pose-'+i,'动作')+'</td></tr>')
 put('ledger',L);put('exceptions',dict(reasons=exceptions,failed=[],isolated=[],byUnit={i:u['uncertainty'] for i,u in L.items()}))
 html0="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>076 · 职业衣装复核</title>
<style>
*{box-sizing:border-box}body{background:#0c1624;color:#edf0f7;font:16px/1.6 'Microsoft YaHei',sans-serif;margin:auto;max-width:1440px;padding:3vw}
h1,h2,summary{color:#ffdfa8}h1{font-size:clamp(24px,3vw,44px);margin:4px 0}h2{font-size:22px}p,li{color:#becde1}a{color:#98e1df;text-decoration:none;display:inline-block;padding:.18em .36em}a:hover,a:focus{text-decoration:underline;background:#263f59}small{color:#8eb4c8;letter-spacing:2px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}.grid a{background:#162638;padding:10px;border:1px solid #29425b;border-radius:6px}.grid img{display:block;width:100%;margin-top:10px}
details{padding:10px 14px;background:#152439;margin:14px 0;overflow:auto}summary{cursor:pointer;font-size:18px}td,th{text-align:left;padding:9px;border-bottom:1px solid #29405c}table{border-collapse:collapse;width:100%;min-width:730px}td:nth-child(2){color:#beccdc}b{color:#f4d399}section{margin-top:36px}nav{margin-bottom:22px}
@media(max-width:860px){.grid{grid-template-columns:1fr}} </style>
<small>OAG　 /　 M3-4　 /　 TASK 076</small><h1>职业衣装与战斗武器</h1>
<p>离线候选已复核　·　待人工审美确认　·　未部署，未采样实机动画</p>
<nav><a href="#art">立绘</a>　<a href="#gear">武器</a>　<a href="#inspect">逐套对照</a>　<a href="#notes">例外</a></nav>
<section id="art"><h2>01　先看男女同框</h2><p>点击图片可看原尺寸。重点看 08 的胸甲、18 的钢色、19 的金属感，以及 04 与 25 在小尺寸能否拉开差距。</p>"""
 def gallery(entries):
  return '<div class="grid">'+''.join(link(key,label+' ↗').replace('</a>','<img alt="'+label+'" src="'+key+'.png"></a>') for key,label in entries)+'</div>'
 def menu(title,seq):
  return '<details><summary>'+title+'</summary><p>'+'　'.join(link(key,label) for key,label in seq)+'</p></details>'
 html0+=gallery([('overview1','04・05・08・16・17・18'),('overview2','19・21・23・25・26・27')])
 batches=['04 / 05 / 08','16 / 17 / 18','19 / 21 / 23','25 / 26 / 27']
 html0+=menu('同框前后　每对左 075、右 076',[('changes'+str(n+1),v) for n,v in enumerate(batches)])
 html0+=menu('位阶与材质　仅美术对照',[('tiersM','男缩图'),('tiersF','女缩图'),('martial','拳士与剑术高手'),('knight','骑士男女'),('armor','六职甲面'),('magic','法系与帽'),('spear','枪系与弓手')])
 html0+=menu('正常尺度、前景与头饰',[('ui1','04 至 16'),('ui2','17 至 21'),('ui3','23 至 27'),('grip','持枪与法杖'),('fit','强制叠发与去发'),('alt','深肤与发须')])
 html0+=menu('战斗衣装　每对左 075、右 076',[('battle'+str(n+1),v) for n,v in enumerate(batches)]+[('states'+str(n),'姿态 '+str(n)) for n in (1,2,3)])
 html0+='</section><section id="gear"><h2>02　再看同一角色换装</h2><p>左为序列化默认件，中、右为真实装备的离线重建。每行锁定角色、姿态与镜头。无法由此确认游戏选择、出现频率或品质。</p>'
 html0+=gallery([('weapons1','枪・双匕・剑盾'),('weapons2','双手剑・杖・弓')])
 html0+=menu('六族、不同姿态与分件定位',[('weapons-'+tag,title) for tag,title in zip('ABCDEF',['长枪','双匕','剑盾','双手剑','法杖','弓'])]+[('weapons-alt','施法、龙怒、射击与假设'),('segments','分件着色诊断')])
 html0+=menu('原尺寸三联图　末行 AttackAlt 仅是假设',[(d['raw'][:-4],d['raw'][4:-4]+(' 假设' if d['heuristic'] else '')) for d in rows0.values()])
 html0+='</section><section id="inspect"><h2>03　按编号复核</h2><p>前后图左为 075、右为 076。只需反馈编号与部位，有动作问题再加姿态序号。</p><details><summary>展开 24 套原图、前后与全部动作</summary><table><tr><th>编号</th><th>本次立绘</th><th>战斗</th><th>实包回读</th></tr>'+''.join(block)+'</table></details></section>'
 html0+='<section id="notes"><h2>04　例外与待判断项</h2>'+''.join('<p><b>'+label+'</b>　'+note+'</p>' for label,note in exceptions)+'</section></html>'
 assert links=={p.name for p in V.glob('*.png')} and set(re.findall(r'href="([^"]+\.png)"',html0))==links
 for name in sorted(links):
  with Image.open(V/name) as img:img.verify()
 (V/'index.html').write_text(html0,'utf8')
 put('review',dict(identity=build['identity'],files=inputHashes(sorted(V.iterdir())),images=len(links),comparisonRows=len(rows0),diagnosticOnly=['weapons*','kit-*','segments.png'],art='PENDING_HUMAN',runtime='RUNTIME_NOT_TESTED'))
 evidence=inputHashes([p for p in sorted(R.glob('*.json')) if p.name not in ('resume.json','replay.json')]+sorted(Path('scripts').glob('task076*.py'))+[Path('scripts/task075.py'),Path('scripts/task073.py'),Path('scripts/task026.py'),Path('scripts/task024_assemble.py'),Path('scripts/task032_base.py')])
 mark('indexed '+str(len(links))+' review images',None,status='COMPLETE',work=dict(static='24',battle='20 changed + 4 retained',weapon='24 rows incl 1 hypothetical',integration=build['identity'],verification='OFFLINE_VERIFIED',review='INTERNAL_ART_REVIEWED'),incomplete=[],evidence=evidence,recheck=r'.venv\Scripts\python.exe -B -X utf8 scripts\task076_replay.py',recovery='Reuse art + patch and ledger. Only if output lost, run task076.py integrate, verify, views, poses, weapons, controls, index separately. Select Task075 six files to roll back offline.')
if __name__=='__main__':finish()
