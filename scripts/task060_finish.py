from task060_plates import *
def finish():
 verify60()
 for line in (rep/'resume.jsonl').read_text().splitlines():verify(root,json.loads(line)['files'])
 db=read(rep/'highlights.json')['inventory']
 groups=collections.defaultdict(list)
 for n,v in db.items():
  k=v['independent']
  cat='noSlot' if not k else ('accessory' if k['name'].endswith('Misc') else 'weakGlow' if k['alphaMax']<100 else 'glow')
  if k:assert k['consumers']==[n]
  groups[cat].append(n)
 assert len(db)==56 and len(groups['weakGlow']+groups['glow'])==45
 diagnostics={}
 for n in A:
  d0=layers(n);before=alpha(d0['F'][1]);head=alpha(d0['S1:2385' if n[0]=='F' else 'S1:1796'][1])
  for st in 'ABC':
   d=shape(n,st)
   def a0(s):return alpha(d.get(s,d0[s][1]))
   support=ImageChops.lighter(a0('F'),a0('R')).filter(ImageFilter.MaxFilter(5))
   free=ImageChops.multiply(a0('H'),ImageOps.invert(support))
   skin0=ImageChops.multiply(head,ImageChops.subtract(before,a0('F')))
   diagnostics[n+st]=dict(glowOutside2px=sum(free.histogram()[32:]),skinGain128=area0(skin0),skinGain224=sum(skin0.histogram()[224:]))
 print(diagnostics)
 observations={'MH06':['high','high','ear background triangle and right temple stripe'],'MH39':['medium','high','small exposed slit above ear'],'FH08':['high','high','external scalp crescent'],'FH13':['high','high','temple crescent'],'FH41':['high','high','upper opening; lower separation retained'],'MH37':['low','high','control dot'],'MH46':['low','high','control narrow opening'],'FH06':['medium','high','ear triangle, purpose uncertain'],'MH19':['low','medium','thin temple rim, could be intended']}
 results={n:dict(significance=v[0],confidence=v[1],finding=v[2],prototype=n in B) for n in sorted(db) for v in [observations.get(n,['none flagged','medium','no conspicuous new defect at review scale'])]}
 put(rep/'screening.json',dict(source=F,face='07',size=204,hair=[dark,silver],skin=[[253,228,221],[141,81,61]],results=results))
 put(rep/'parameters.json',dict(frame=box,halfSize=True,patches=patches,fields=fields,breaks=breaks,structure=diagnostics))
 views=sorted(review.glob('*.png'));assert len(views)==9
 paths=[*views,*work60.glob('*.png'),*cache.iterdir(),*here.glob('task060_*.py'),*[p for p in rep.glob('*.json') if p.name!='summary.json']]
 put(rep/'summary.json',dict(source=F,official='CP016 54/98',acceptedOffline='Task058 r3 65/98',task059='engineering accepted only; 91/98 candidate',status='Task060 offline experimental previews only. Awaiting human selection',human=dict(mass=A,scalp=B[:4],evaluate=['FH41'],glow=['FH13','FH17']),structure=recommend,attachment=B,controls=['MH37','MH46'],suspects=['FH06','MH19'],glowGroups=groups,design=C0,light='E for long arcs; C for MH14; exclude weak, accessory and absent slots',combined='FH13 07E',screened=56,order=['07','02','01','03','03b','05','06','04a','04b'],remaining=['human selection','native atlas fitting, alpha and mip checks','runtime rendering'],packageBuilt=False,externalCostUSD=0,SHA256={p.relative_to(root).as_posix():digest(p) for p in paths}))
 record('completed previews; pending Human selection, no package',[rep/'summary.json'],'task060_source.py check; review docs/task060.md; do not start production')
if __name__=='__main__':finish()
