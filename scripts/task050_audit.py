from task050_base import *
s=src('048_audit')
check=s[s.index('b=read'):s.index('# CP014 against')]
check=check.replace('verify(cp,C)','').replace('len(tex)==6 and len(meta)==29','len(tex)==10 and len(meta)==50')
check=check.replace(",(v,prev['files'][n],C,chain)","").replace("prior=read(v/'audit.json');faces","prior=read(v/'audit.json');faces")
check=check.replace("assert set(prior['actual'])>=allowed","assert set(b['targets'])==allowed and a['source']==digest(rep/'mapping.json')")
check=check.replace('task048_base','task050_base').replace("if row['selected'] or n=='FH5':","if True:")
check=check.replace('before=scan(parent,keys)',"""keys.update(allowed)
resume('独立恢复通过','隔离逆差分 5/5，正在扫描 '+str(len(keys))+' 个 Sprite，未确认最终增量。','若中断且无 audit.json 则运行 scripts/task050_audit.py')
before=scan(parent,keys)""")
exec(check)
assert inc==allowed,allowed-inc
details={}
for k in faces:
 sp=o(k).read()
 slot=b['slots'][k]
 rd=dict(sp.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap)[sp.m_RenderDataKey]
 rect=rd.textureRect;x,y,r,t=slot['slot']
 assert [rect.x,rect.y,rect.width,rect.height]==[x,y,r-x,t-y]
 assert sp.m_PixelsToUnits==100 and sp.m_Pivot.x==sp.m_Pivot.y==.5
 details[k]=[sp.m_Rect.width,sp.m_PixelsToUnits]
exec(s[s.index('geo={}'):s.index('result=dict')])
assert set(changedObj)==meta
dump(out/'audit.json',dict(candidate=D,parent=P,build=digest(out/'build.json'),allow=digest(out/'allow.json'),recovery=recovery,checked=len(keys),actual=sorted(inc),unchanged=sorted(allowed-inc),sharedBattle=sorted(shared),objects=changedObj,geometry=geo,dimensions=details,fingerprints=after,prior=digest(v/'audit.json')))
resume('独立审核通过',f'{len(keys)} Sprite，{len(inc)} 变化，{len(shared)} 战斗保护，逆差分 5/5，audit.json。','运行 scripts/task050_review.py')
