from task055_classify import *
import task030_paint as small
def bind(p,d):
 if p.exists():assert read(p)==json.loads(json.dumps(d))
 else:dump(p,d)
a=read(out/'audit.json');b=read(out/'build.json');cl=read(out/'classification.json')
allow=read(out/'allow.json');m=read(rep/'map.json')
D=a['candidate'];verify(out/'package',D);verify(cp,C);verify(game,proof['originalSHA256'])
assert C==a['restored'] and D==read(out/'geometry.json')['candidate']
assert a['build']==digest(out/'build.json') and b['allow']==digest(out/'allow.json')
assert set(a['actual'])==set(allow['static']+allow['battle'])
assert len(set(cl['eligible']+cl['prior']+cl['other']))==27
assert not set(a['actual'])&set(cl['prior']+cl['other'])
switch(cp)
for k in cl['eligible']:
 assert Image.open(out/idfile(k)).tobytes()==small.hairpaint(get(k)[0]).tobytes()
battle=read(out/'battle.json')
assert battle['candidate']==D and len(battle['results'])==44
for k,v in battle['results'].items():assert v['changed']==(int(k[0])<6 and not k.startswith('10'))
for k,h in battle['frames'].items():assert digest(out/'battle'/k)==h
assert len(list((out/'review').glob('*.png')))==8
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
assert head=='fddfb318183a0ac4dcbad9d7975c30fa378f8c66'
rows55={};remaining={}
for tag,nums in batch.items():
 assert set(m['counts'][tag]['produced'])==set(proof['coverage'][tag]['ids'])
 remaining[tag]=sorted(set(proof['coverage'][tag]['todo'])-{tag+str(i) for i in nums})
 for i in nums:
  v=m['inventory'][tag+str(i)];assert not v['staticChanged']
  changed=sorted(set(v['static'])&set(a['actual']));assert changed
  rows55[tag+('%02d'%i)]={**v,'静态变化':changed,'共享战斗变化':sorted(set(v['battle'])&set(a['actual'])),'状态':'离线已核，待人工，未实机，未冻结'}
assert sum(map(len,remaining.values()))==26
bind(rep/'coverage.json',{'正式基线':proof['coverage'],'本批':rows55,'候选累计':{'MH':13,'FH':17,'发型':'30/56','通用':'65/98'},'剩余发型':remaining})
bind(rep/'recovery.json',dict(candidate=D,parent=C,restored=a['restored'],undo={n:v['undo'] for n,v in b['files'].items() if 'undo' in v},audit=digest(out/'audit.json'),installationA=proof['originalSHA256']))
paths=[*out.glob('*.json'),*out.glob('*.undo'),*rep.glob('*.txt'),rep/'tests.log',rep/'coverage.json',rep/'map.json',rep/'recovery.json',root/'reports/checkpoint016/evidence.json',*out.glob('review/*.png'),*root.glob('scripts/task055_*.py'),out/'first.png',out/'draft.png',out/'guide.png',out/'trial.png',out/'seam.png',root/'artifacts/task047/v2/review/03.png']
for p in [rep/'before.txt',rep/'after.txt']:assert 'CP016 verified' in p.read_text('utf-16')
assert 'OK' in (rep/'tests.log').read_text('utf-8-sig')
bind(rep/'summary.json',{'任务':'055','状态':'待人工美术审阅','HEAD':head,'父包':C,'选定首包':'artifacts/task055/package','candidate':D,'静态引用':41,'静态改变':allow['static'],'共享战斗':cl['links'],'既有保留':cl['prior'],'首次调色':cl['eligible'],'非发色保留':cl['other'],'差分核验':2612,'历史一致':2587,'人工阻塞':0,'Gemini美元':0,'待支付':0,'首件':['MH06','FH06','MH09','FH09'],'调整':'MH03 填色和阴影上移 8，首个完整包保留','回归':'18 项通过，44 姿态中 24 调色、20 原样，历史立绘 6 组一致','限制':'MH09 保留遮眼。FH08 静态和战斗轮廓不同。未验证 UI、实机或远距过滤。','SHA256':{p.relative_to(root).as_posix():digest(p) for p in paths}})
log('01–08 已目检，安装与 CP016 再核通过。'+', '.join(rows55)+' VERIFIED。选定 package，见 reports/task055/summary.json。Gemini 0 无待付。下一步人工审阅，禁止重复构建和重染。')
