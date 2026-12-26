from task066_review import *
from collections import Counter
load();progress()
pages=sorted([*plan(),'11A','11B'])
assert not read(report/'resume.json')['remaining']
allcases={};pageinfo={};primary=[];counts=Counter()
groups=['10','01','02','03','04','05','08','06','07','09','11','12']
html=['''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>066 · 通用外观</title><style>body{margin:auto;background:#101929;color:#e8f2fa;font:16px "Microsoft Yahei",sans-serif;max-width:1420px;padding:0 2% 100px}nav{position:sticky;top:0;background:#101929;padding:14px 0;z-index:1}a{color:#bce5ef;text-decoration:none;display:inline-block;padding:5px 9px}a:hover{background:#395770}h1,h2{color:#ffdfac;font-weight:500}section{scroll-margin-top:80px}img{width:100%;display:block}section>a{padding:0}details{margin:10px 0 42px}summary{cursor:pointer}span{color:#aac4d6}</style><h1>通用外观 · 离线审图</h1><span>Task065　｜　点击图版查看原图，展开下方编号查看单人原尺寸图。战斗为离线姿态。</span><nav>''']
titles=['人物','男脸','女脸','男发','女发','胡须','跨批次','冷白','接合','组合','战斗','同姿态']
html.extend(f'<a href="#g{n}">{n} {t}</a>' for n,t in zip(groups,titles));html.append('</nav>')
for group,title in zip(groups,titles):
 html.append(f'<section id="g{group}"><h2>{group}　{title}</h2>')
 for n in pages:
  if not n.startswith(group):continue
  assert existing(n)
  r=read(report/(n+'.json'));plate=Image.open(clean/(n+'.png'))
  pageinfo[n]=dict(hash=r['pageHash'],size=plate.size,count=len(r['cases']))
  links=[];seen=set()
  for j,v in enumerate(r['cases']):
   c=tuple(v['parameters']);code=v['id'];assert code==f'{n}-{j+1:02d}' and code not in allcases
   z=json.loads(json.dumps(layers(c)))
   assert z['slots']==v['slots'] and z['tints']==v['tints'] and z['layers']==v.get('staticReference',v.get('layers'))
   assert v['sha256'] not in seen;seen.add(v['sha256'])
   if n in plan():
    _,cs,crop,cols,w,bg=plan()[n];assert c==cs[j] and tuple(v['crop'])==crop and v['location'][2:]==[w,w]
   else:assert v['pose']==['Portrait','Idle','Strike' if c[-1]=='Mage' else 'Attack'][j%3]
   if n in ('01','02','05') or group in ['03','04']:
    key={'01':'MF','02':'FF','03':'MH','04':'FH','05':'MB'}[group]
    if n!='05' or j:primary.extend(s for s in v['slots'] if s.startswith(key))
   allcases[code]=v;counts.update(v['slots'].keys())
   x,y,w,h=v['location']
   with Image.open(clean/v['full']) as full:
    assert full.size==((2160,1800) if 'battleLayers' in v else (1300,1300))
    tile=full.crop(v['crop']);bg=Image.new('RGB',tile.size,v['background']);bg.paste(tile,mask=alpha(tile))
    assert plate.crop((x,y,x+w,y+h)).tobytes()==bg.resize((w,h),Image.Resampling.LANCZOS).tobytes()
   links.append(f'<a href="{v["full"]}" target="_blank">{code}　{label(c)}　{c[-1]} {v.get("pose","")}</a>')
  html.append(f'<a href="{n}.png" target="_blank"><img loading="lazy" src="{n}.png" alt="{n}"></a><details><summary>{n}　单人原图</summary>'+''.join(links)+'</details>')
 html.append('</section>')
 print(group,flush=True)
assert len(primary)==len(set(primary))==98 and set(primary)==set(sum(slots.values(),[]))==set(counts)
assert set(p.name for p in rawdir.iterdir())=={n+'.png' for n in allcases}
(clean/'index.html').write_text(''.join(html)+'</html>',encoding='utf8')
put(report/'review-manifest.json',dict(identity=identity,fullPackage=summary['fullPackage'],root='artifacts/task066/clean',conditions='RGB multiplier, 1300 RGBA static or 2160x1800 pose. Crop LTRB, location XYWH, Lanczos. 11 serialized offline, no experiments.',pages=pageinfo,cases=allcases))
cv=dict(identity=identity,primary=primary,inventory=slots,primaryCount=len(primary),missing=[],primaryDuplicates=[],counts=counts,frames=len(allcases),uniqueStatic=len({tuple(v['parameters']) for v in allcases.values() if 'battleLayers' not in v}),poseCount=sum('battleLayers' in v for v in allcases.values()),jobs={})
for group in ['09','10','11']:
 vs=[v for k,v in allcases.items() if k.startswith(group) and 'battleLayers' not in v]
 cv['jobs'][group]=dict(jobs=Counter(v['equipment'] for v in vs),colors=Counter(v['parameters'][4] for v in vs),skin=Counter(v['parameters'][5] for v in vs),slots=sorted(set(s for v in vs for s in v['slots'])))
put(report/'coverage.json',cv)
print(len(pages),cv['frames'],cv['uniqueStatic'],cv['poseCount'])
