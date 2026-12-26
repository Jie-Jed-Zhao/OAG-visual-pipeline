from task057_base import *
assert baseline()==read(rep/'baseline.json')
e=read(rep/'experiment.json')['数据']
files0={}
for key,row0 in e.items():
 for p,h in row0['files'].items():
  assert digest(out/p)==h
  files0[p]=h
 assert row0['头顶露肤']==0 and not any(row0['虹膜重叠'].values())
assert len(files0)==88 and len(e)==10
refs=Image.new('RGB',(900,500),'#405670')
for j,(task,i) in enumerate([(55,1),(55,2),(55,5),(56,1),(56,2),(56,6)]):
 im=Image.open(root/f'artifacts/task0{task}/review/0{i}.png')
 im.thumbnail((300,250));refs.paste(im,(300*(j%3),250*(j//3)))
storepng(out/'source-check.png',refs)
paths=[*root.glob('scripts/task057_*.py'),rep/'experiment.json',rep/'baseline.json',*out.glob('review/*.png'),*out.glob('masks/*.png'),*out.glob('draft*'),out/'diagnosis.png',out/'grid.png']
bind(rep/'summary.json',{'状态':'待人工选择结构','正式基线':'CP016','对照':D,'人工材质决定':'Task056 C，保留新增 RGB 差值的 40%','条件':dict(A='055 序列化',B='056 C 原轮廓',C='保守重画后发',D='连续发顶与收肩',E='独立分缝及侧束重绘'),'内部建议':dict(MH03='D',MH04='E'),'验证':'30 核心，18 混搭，40 图层。两组对照逐像素匹配 056 A/C。原包、安装和历史摘要前后通过。','限制':'D/E 的前发、投影及反光需适配静态网格。无重编码与实机结论。','Gemini美元':0,'待付':0,'人工阻塞':0,'SHA256':{p.relative_to(root).as_posix():digest(p) for p in paths}})
log('全部 WKG VERIFIED，6 图已目检，历史与安装再核通过。已绑定 summary.json，下一步中文交接。')
