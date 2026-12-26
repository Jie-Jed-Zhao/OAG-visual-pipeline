from task057_base import *
from task057_verify import visible,inspect_shape,area
study57=out
out=root/'artifacts/task058';rep=root/'reports/task058'
work=out
if '--r2' in sys.argv:out=work/'r2'
if '--r3' in sys.argv:out=work/'r3'
dest=out/'package'
choice={'MH03':'C','MH04':'E','MH08':'C','FH05':'C','FH08':'C'}
def log(msg):
 with (work/'resume.md').open('a',encoding='utf8') as f:print('\n',now(),msg,file=f)
def verify58():
 b=baseline()
 verify(root/'artifacts/task029/installation/original',proof['originalSHA256'])
 assert read('reports/task057/baseline.json')==b
 r=read('reports/task057/summary.json')
 assert all(digest(root/p)==h for p,h in r['SHA256'].items())
 h57=read('reports/task057/experiment.json')['数据']
 paths={}
 for n,c in choice.items():
  if n in ns:
   for p,h in h57[n+'-'+c]['files'].items():paths[study57/p]=h
  else:
   for j,k in enumerate(spec(n)[0][1::3]):
    if k:
     p=layerpath(n,c,j);paths[p]=exp['图层'][p.name]
   for t in tints:
    v=exp['样本'][n+'-'+c+'-'+t];paths[root/v['path']]=v['sha256']
 assert all(digest(p)==h for p,h in paths.items())
 return dict(parent=D,CP016=C,backup=proof['originalSHA256'],history=b,approved={p.relative_to(root).as_posix():h for p,h in paths.items()})
def rr(r):return [round(r.x),round(r.y),round(r.x+r.width),round(r.y+r.height)]
def geo(k):
 im,s,m=get(k);r=records[k];rd=s.m_RD
 if r['atlas']:rd=dict(s.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap)[s.m_RenderDataKey]
 return dict(**r,rect=rr(rd.textureRect),uv=str(rd.uvTransform),pivot=[s.m_Pivot.x,s.m_Pivot.y],ppu=s.m_PixelsToUnits,vertices=m.m_Vertices)
if __name__=='__main__':
 bind(rep/'baseline.json',verify58());log('055 CP016 A 备份及 056/057 选稿核验通过。下一步调查图集。')
 init()
 for n,c in choice.items():
  ks=spec(n)[0]
  for j,k in enumerate(filter(None,ks)):
   if n not in ns and j not in (1,3):continue
   r=geo(k);s=o(k).read();print(n,k,r['rect'],r['translation'],r['bbox'],len(r['vertices']),r['ppu'],flush=True)
   if n in ns:
    im=Image.open(study57/'layers'/f'{n}-{c}-{j}.png').resize((1024,1024),Image.Resampling.LANCZOS)
    print('desired',im.getbbox(),flush=True)
   if r['atlas'] and j in ([0] if n in ns else [1]):
    at=s.m_SpriteAtlas.deref_parse_as_object();tex=o(k[:3]+str(r['texture'])).read()
    print(r['atlas'],tex.m_Width,tex.m_Height,[(rr(v.textureRect),v.settingsRaw) for _,v in at.m_RenderDataMap],flush=True)


