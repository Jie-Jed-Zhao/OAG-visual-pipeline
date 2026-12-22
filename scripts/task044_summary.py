"""Read back selected evidence and write a compact report once."""
import task044_base as a
if __name__=='__main__':
 a.start()
 from task044_base import *
 d=out/'v1';survey=read(out/'survey.json');audit=read(d/'audit.json');build=read(d/'build.json');plates=read(d/'review.json');fit=read(d/'fit.json');neck=read(d/'neck.json')
 sig=audit['candidate']
 assert sig==plates['candidate']==neck['candidate']==fit['candidate']=={k:v['candidate'] for k,v in build['files'].items()}
 assert audit['build']==digest(d/'build.json')==plates['build']
 verify(d/'package',sig)
 assert read(out/'start.json')==check()
 images={**plates['images'],'10-neck.png':neck['image']}
 assert set(images)=={p.name for p in (d/'plates').glob('*.png')}
 for n,h in images.items():
  p=d/'plates'/n
  assert digest(p)==h
  with Image.open(p) as im:im.verify()
 matrix={}
 for pose,ls in survey['poses'].items():
  matrix[pose]=dict(body=sum(v in tree['parts']['body'] for u,v,*_ in ls),painted=[v for u,v,*_ in ls if v in audit['changed']],staff=[u for u,v,*_ in ls if u in mgr['weapons']],tinted=[v for u,v,*_ in ls if u in mgr['base']+mgr['shade']])
 assert sum(len(x['painted']) for x in matrix.values())==39
 print(len(images),[(p,v['body'],len(v['painted']),len(v['tinted'])) for p,v in matrix.items()])
 cases=[{k:v[k] for k in ('Hair','Face','HairColor','EyeColor','SkinColor','weapon')} for v in plates['cases']]
 evidence=[out/n for n in ['survey.json','pairs.json']]+[d/n for n in ['build.json','audit.json','review.json','fit.json','neck.json']]
 result=dict(task='044',parent='CP013 3abb11f',status='Offline candidate, Human and Mira review pending',run='artifacts/task044/v1',slots=mage['F'],cases=dict(autosave=cases[:2],slot111=cases[2:]),matrix=matrix,comparisons=fit['results'],bound={p.name:digest(p) for p in evidence},images=images,gemini=dict(limitUSD=1.0,usd=0,requests=0,records=[]))
 result.update({k:audit[k] for k in ('candidate','restored','changed','checked','protected','merge','savesUnchanged')})
 report=root/'reports/task044';report.mkdir();dump(report/'summary.json',result)
