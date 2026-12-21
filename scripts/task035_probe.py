from task035_base import *
use(cp)
probe={}
for tag,i,ks in entries():
 info=[]
 for k in ks:
  if not k:continue
  im,s,m=get(k);rr=records[k];im.save(out/idfile(k))
  tex=o(k[:3]+str(rr['texture'])).read()
  info.append((k[3:],im.width,im.getbbox(),rr['texture'],tex.m_Width,tex.m_Height,len(s.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap)))
 print(tag,i,info)
 for rk,v in trees[rootid(tag[1],i)]['renderers'].items():
  if not v:continue
  im,s,m=get(v);im.save(out/idfile(v))
  probe[rk]=[v,s.m_Name,o(rk).read().m_SortingOrder,o(rk).read().m_GameObject.deref_parse_as_object().m_Name]
(out/'records.json').write_text(json.dumps(records))
(out/'probe.json').write_text(json.dumps(probe))
