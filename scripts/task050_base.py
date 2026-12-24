from pathlib import Path
assert __debug__
s=Path('scripts/task048_base.py').read_text('utf-8-sig')
exec(s[:s.index('def history')].replace('artifacts/task048','artifacts/task050').replace('reports/task048','reports/task050'))
exec(src('048_study').split('def grid')[1].split("if __name__")[0].join(['def grid','']))
study=out
v=out.parent/'task048/r2';parent=v/'package'
freeze=read('reports/checkpoint015/evidence.json');P=freeze['task048r2SHA256']
faces='MF08 MF10 MF11 MF12 MF13 MF14 FF03 FF05 FF11 FF12 FF13 FF14'.split()
names=faces+['MB09']
layers={n:ids(*n[:2],int(n[2:])) for n in names}
mapping={n:list(filter(None,a)) for n,a in layers.items()}
allowed=set(sum(mapping.values(),[]))
cov=read('reports/task047/coverage.json')['inventory']
def sample(n):return ('Shield',23,int(n[2:]),0) if n[0]=='M' else ('Rogue',3,int(n[2:]),0)
if __name__=='__main__':
 assert len(allowed)==42 and sum(map(len,mapping.values()))==48
 for n,a in mapping.items():
  assert a==cov[n[:2]+str(int(n[2:]))]['static']
  print(n,layers[n])
 print(inv.keys(),rows[ref('F',13)],flush=True)
 load(parent);style(-1)
 for k in sorted(allowed):
  img=get(k)[0];r=records[k];print(k,r['name'],r['atlas'],r['texture'],img.size,img.getbbox())
  if len(textures)>4:textures.clear()
 data=dict(parent=P,original=freeze['originalSHA256'],layers=layers,records=records,consumers={k:[n for n,row in rows.items() if k in row.get('M',[])+row.get('F',[])] for k in allowed},battle={n:[j for j,row in cov.items() if j!=n and set(row['battle'])&set(cov[n]['battle'])] for n in cov if n.startswith(('FF','MF'))},branches={})
 for i in range(1,15):
  t=trees[rootid('F',i)]
  data['branches'][i]={tr(o(u).read().m_GameObject.deref_parse_as_object()).m_Father.deref_parse_as_object().m_GameObject.deref_parse_as_object().m_Name+'/'+u:k for u,k in dynamic('F',i).items() if k}
 if not (rep/'mapping.json').exists():dump(rep/'mapping.json',data)
 print(data['battle']['FF3'],data['branches'][13],flush=True)
 cells=[]
 for path,ns in [(game,faces),(parent,['MF04','MF07','MF09','FF07'])]:
  load(path)
  for n in ns:cells.append((n,still(*sample(n)).crop((430,380,760,710)),'#465364'))
 grid(cells,265,265,4,out/'refs.png')
 resume('映射','48 引用 42 Sprite，reports/task050/mapping.json，原版与校准 refs.png。全部未画。','读取映射和 refs.png，核对特殊用途和 MB09')
