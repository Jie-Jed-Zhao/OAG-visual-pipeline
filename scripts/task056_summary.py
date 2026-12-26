from task056_study import *
assert check()==read(rep/'baseline.json')
exp=read(rep/'experiment.json')
assert exp['对照']==D
plate=Image.open(prior/'review/01.png')
for n,j in zip(names,[0,1,3,6,8,10]):
 x=28+j%4*336;y=113+j//4*366
 ref=plate.crop((x,y,x+324,y+324))
 a=Image.open(sample(n+'-A-W')).crop((226,106,936,816)).resize((324,324),Image.Resampling.LANCZOS)
 test=Image.new('RGB',a.size,'#405670');test.paste(a,mask=a)
 assert test.tobytes()==ref.tobytes(),n
for v in exp['样本'].values():assert digest(root/v['path'])==v['sha256']
for k,h in exp['图层'].items():assert digest(out/'layers'/k)==h
files0=[*rep.glob('*.json'),*root.glob('scripts/task056*.py'),out/'controls.json',out/'pilot.png',*(out/'review').glob('*.png')]
longs=[n for n,r in exp['余量筛查'].items() if r['底边']>=750]
print(longs)
bind(rep/'summary.json',{'状态':'待人工选择工艺','对照':D,'复核':'前后 055、CP016、原版安装五件各一致。六款 A 白色同框复现 055 总览逐像素一致。','条件':dict(A='055 序列化',B='只留主线',C='新增明暗差保留40%',D='保留暗笔，主线宽亮带',E='主次分组，后层减笔'),'矩阵':'6 × 5 × 3，90 张已回读。B–E 仅内存替换。','内部建议':'路线 2。长垂发 E，密集尖束 C，满意的复杂款保留 A。','优先筛查':longs,'限制':'底边仅用于筛查。未重编码或实机验证。未获人工验收。','Gemini':{'请求':0,'美元':0,'未决':0},'人工阻塞':0,'SHA256':{p.relative_to(root).as_posix():digest(p) for p in files0 if p.name!='summary.json'}})
log('前后复核及 055 审阅图复现通过。summary.json 已绑定。下一步中文文档与人工选择。')
