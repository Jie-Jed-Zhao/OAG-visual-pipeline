from task061_draw import *
init(src59)
items={k:geo(k) for n in N for k in keys(n).values() if k}
groups={k[:3]+str(v['texture']) for k,v in items.items()}
entries=scan(groups)
for k,g in items.items():
 t=k[:3]+str(g['texture']);tex=o(t).read()
 g.update(dim=[tex.m_Width,tex.m_Height],mips=tex.m_MipCount,consumers=[n for n in inventory if k in keys(n).values()],near=[e for e in entries[t] if overlap(g['rect'],e['rect'],9)])
 print(k,g['size'],g['rect'],g['translation'],g['consumers'])
put(R/'atlas.json',items)
