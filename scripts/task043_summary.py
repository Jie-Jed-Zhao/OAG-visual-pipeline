"""Bind the selected local plates and audit to a minimal report."""
import hashlib,json
from pathlib import Path
from PIL import Image
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if __name__=='__main__':
 base=Path('artifacts/task043/r1');d=base/'v2'
 audit,review,sample,build=[load(d/(n+'.json')) for n in ['audit','plates','sample','build']]
 assert audit['build']==review['build']==sha(d/'build.json')
 assert audit['candidate']==review['candidate']==sample['candidate']=={k:v['candidate'] for k,v in build['files'].items()}
 assert audit['restored']==load(Path('reports/checkpoint013/evidence.json'))['jointSHA256']
 assert set(audit['changed'])==set(build['targets'])
 for n,h in audit['candidate'].items():assert sha(d/'package'/n)==h
 images={'plates/'+k:v for k,v in review['images'].items()};images['review/07-ui.png']=sample['ui']
 for n,h in images.items():
  assert sha(d/n)==h
  with Image.open(d/n) as im:im.verify()
 inventory=load(base/'inventory.json');req=load(base/'requirements.json');links=load(base/'routes.json')
 coverage={}
 for k,v in inventory.items():
  item=dict(helmet=bool(v['helmet']),requirements=[s[2:4] for _,l in req[k] for s in l],trainers=[t for c,t,rr in links['inbound'].values() if c=='Trainer' and any(n==k for _,n in rr)])
  for g in 'MF':
   x=v[g];item[g]=dict(slots=[j for j,w in enumerate(x['slots']) if w],body=x['body'],skinned=len(x['skin']),groups={a:len(b) for a,b in x['groups'].items()})
  coverage[k]=item
 reuse=load(base/'reuse.json')
 result=dict(task='043',status='Offline / awaiting Human and Mira',baseline='CP013 3abb11f',selected='Archer M r1/v2',classes=len(inventory),uniqueVisible=len(reuse['nonempty']),empty=len(reuse['empty']),duplicateGroups=len(reuse['matches']),poses=list(review['poses']),combinations=review['combos'],gemini=dict(requests=0,usd=0,limitUSD=1,externalInputs=[],records=[]),images=images,proof={p.name:sha(p) for p in [d/'audit.json',d/'build.json',d/'plates.json',d/'sample.json',base/'reuse.json',base/'routes.json',base/'requirements.json',base/'inventory.json']})
 result.update({k:audit[k] for k in ['checked','protected','changed','blocks','candidate','restored','saveUnchanged']})
 dest=Path('reports/task043');dest.mkdir()
 for name,data in [('summary',result),('coverage',coverage)]:
  with (dest/(name+'.json')).open('x',encoding='utf8') as f:json.dump(data,f,indent=2)
 print('OK',len(images),len(coverage),sum(bool(v['requirements']) for v in coverage.values()))
