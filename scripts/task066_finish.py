from task066_base import *
from collections import Counter
issues=[]
def entry(level,name,cases,observation,impact,action):
 issues.append(dict(level=level,subject=name,cases=cases.split(),observation=observation,scopeImpactConfidence=impact,followUp=action))
entry('P1','FH06','04F1-06 06F1-06 07F1-06 09C-10','近耳上缘封闭三角露背景，原尺寸框 [450,476,462,493)，alpha <128 共106像素。','4/4，跨肤色、职业和发色。344画幅约5×7，正常蓝灰底较隐蔽，高反差明显。透明事实高置信，意图未知。','后续获授权时优先核对 FH06 局部接合，预计小。')
entry('P2','MH06','07M1-06 09B-02','耳上旧修正仍有极细线，07M1-06 框 [461,493,465,496) 的封闭区6像素。','高反差单例，放大可见，正常尺寸影响小。','局部复核即可，预计小。')
entry('P2','FH36','12-01 12-02 12-03 12-04 10A-04','远侧前束与面颊距离在冷白更明显，肩线改变参照。双辫连接、下颌负形仍可读。','两职业两配色，前倾观感轻微，主观。','人工完整审图后依既有提示参考064 B，保留近侧、辫根、颌下及上下厚度。预计中等。')
entry('OBSERVATION','MB01 / MB03 / MB04 / MB13','07B-02 07B-04 07B-05 07B-14 09B-08','胡茬在小图接近无须，原尺寸可辨。浓髭压唇和窄齿列仍可辨认。','原图与常规尺寸，未见须根漂浮。','保留差异，人工看口型，不建议统一密度。')
entry('OBSERVATION','MH04 / mip','12-07 12-08','本轮是 mip0 装配。MH04 远距以及 065 胡须受保护块旧采样未排除。','实机频率和影响未知。','后续实机多尺度验证。')
entry('OBSERVATION','Mage B','10A-04 10A-08 10B-06 11A-11 11A-12 11B-08 11B-09','立绘完整杖球与肩线可辨，历史孤立图形观察保留。战斗离线杖呈直杆。','两组战斗、两姿态。动态装备替换与实际 UI 未验证。','分开复核 UI 裁切及战斗装备，不重开肩部选型。')
entry('OBSERVATION','Shared','01-13 01-14 02B-13 02B-14 09B-07','F13、14 各自男女共用。MB10 另有 TestShield / Bernard 记录。','静态引用明确，特殊角色实际启用未知。','保留共用决定。后续若改图须回查两性及间接消费者。')
manifest=read(report/'review-manifest.json');cv=read(report/'coverage.json')
assert all(k in manifest['cases'] for z in issues for k in z['cases'])
put(report/'findings.json',dict(identity=identity,counts=Counter(z['level'] for z in issues),findings=issues,diagnostics='artifacts/task066/diagnostics',historical=summary['FH36']))
progress=read(report/'resume.json');assert not progress['remaining'] and len(progress['covered'])==98
g=check66();assert g==read(report/'before.json')
put(report/'after.json',g)
progress.update(findings='reports/task066/findings.json',next='Review clean/index.html independently. Verification only: .venv/Scripts/python.exe -B scripts/task066_verify.py')
put(report/'resume.json',progress)
paths=[*here.glob('task066_*.py'),*report.glob('*.json'),*diag.glob('*.png'),*clean.glob('*.png'),clean/'index.html']
h=hashes([p for p in paths if p.name!='summary.json']);verify(root,h)
put(report/'summary.json',dict(identitySHA256=identity,fullPackage=g['fullPackage'],source='artifacts/task065/package',official='CP016',review='artifacts/task066/clean/index.html',manifest='reports/task066/review-manifest.json',findings='reports/task066/findings.json',pages=len(manifest['pages']),frames=cv['frames'],uniqueStatic=cv['uniqueStatic'],battle=cv['poseCount'],coverage='98/98',prePostMatch=True,productionChange=False,humanAccepted=False,gameVerified=False,deployed=False,externalCostUSD=0,time=now(),SHA256=h))
print(len(h),now())
