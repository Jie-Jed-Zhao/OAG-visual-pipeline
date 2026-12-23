from pathlib import Path
from functools import lru_cache
s=Path('scripts/task047_base.py').read_text('utf-8-sig')
exec(s[:s.index("if __name__=='__main__'")].replace('artifacts/task047','artifacts/task048').replace('reports/task047','reports/task048'))
rep.mkdir(exist_ok=True)
v=out.parent/'task047/v2';parent=v/'package'
old=read('reports/task047/summary.json');P=old['candidate']
roles=read(v/'allow.json')['roles']
def dynamic(t,i):return trees[rootid(t,i)]['renderers']
q=src('047_render');exec(q[q.index("q=src('043_render')"):q.index("if __name__")])
names=['MF04','MF07','MF09','FF04','FF07','MB07','MB08']
mapping={n:list(filter(None,ids(*n[:2],int(n[2:])))) for n in names}
allowed=set(sum(mapping.values(),[]))
def load(p):
 switch(p);cached.cache_clear()
def resume(phase,done,nxt):
 with (out/'resume.md').open('a',encoding='utf8') as f:
  f.write(f'\n## {now()} · {phase}\n{done}\nGemini 0 USD，未决 0。下一步 {nxt}\n')
def history():
 head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
 assert head=='d4f1e1cb1da41654f8229f5dd9f4bde62f3751f4'
 h=baseline();verify(parent,P)
 assert P['sharedassets2.assets']=='6e3774dbbd5ae0b1a41c521dc51081a2ff48bc12a31c90d1a8c0f34b2114a99e'
 for n,d in old['bound'].items():assert digest(root/n)==d,n
 plates=read(v/'plates.json')
 for n,d in plates['inputs'].items():assert digest(v/n)==d
 for n,d in plates['images'].items():assert digest(v/'review'/n)==d
 a=read(v/'audit.json');b=read(v/'build.json')
 assert P==plates['candidate']==a['candidate']=={n:x['candidate'] for n,x in b['files'].items()}
 assert a['build']==digest(v/'build.json') and b['allow']==digest(v/'allow.json') and a['restored']==C
 for p in [v,v.parent]:
  verify(p/'package',{n:x['candidate'] for n,x in read(p/'build.json')['files'].items()})
  for path in [*p.glob('*.undo'),*p.glob('*.json'),*p.glob('review/*.png'),root/'reports/task047/summary.json',root/'AGENTS.md']:
   h[str(path.relative_to(root))]=digest(path)
 return dict(head=head,history=h,installed=proof['originalSHA256'],parent=P,checkpoint=C)
if __name__=='__main__':
 start=now()
 if not (out/'baseline.json').exists():
  resume('核验中','七项均未制作。禁止使用旧版或写入历史目录。','重启时运行 scripts/task048_base.py')
  dump(out/'baseline.json',dict(start=start,status=subprocess.check_output(['git','status','--short']).decode(),verified=history()))
  resume('基线通过','CP014、安装 A、047 v2 五文件和证据链见 baseline.json。','核对七项映射')
 cov=read('reports/task047/coverage.json')['inventory']
 assert len(allowed)==26
 for n,ks in mapping.items():assert cov[n[:2]+str(int(n[2:]))]['static']==ks
 load(parent)
 for k in sorted(allowed):
  get(k);r=records[k];at=o(k[:3]+str(r['atlas'])).read();tex=o(k[:3]+str(r['texture'])).read()
  if k in ('S2:1279','S2:1900'):print(k,r,len(at.m_RenderDataMap),tex.m_Width,tex.m_Height)
 if not (rep/'mapping.json').exists():dump(rep/'mapping.json',dict(parent=P,mapping=mapping,records=records))
 resume('映射通过','五脸 24 层、两须 2 层，全部待画。见 reports/task048/mapping.json。','检查须口和 F07 首件')

study=out
if '--r2' in sys.argv:
 out=study/'r2'
 out.mkdir(exist_ok=True)
