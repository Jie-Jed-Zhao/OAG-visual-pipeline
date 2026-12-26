from task058_audit import *
assert out==work/'r3'
assert verify58()==read(rep/'baseline.json')
verify(dest,F)
before55=read('reports/task055/coverage.json')
audit=read(out/'audit.json');mip=read(out/'mips.json');v=read(out/'visual.json')
assert F==audit['candidate']==mip['candidate']==v['candidate']
for p,h in v['frames'].items():assert digest(out/'frames'/p)==h
init(pkg)
atlas0=dict(o('S2:7042').read().m_RenderDataMap)
init(dest)
atlas1=dict(o('S2:7042').read().m_RenderDataMap)
keys={o(k).read().m_RenderDataKey for k in moves}
assert set(atlas0)==set(atlas1) and {k for k in atlas0 if str(atlas0[k])!=str(atlas1[k])}==keys
for k,slot in a['slots'].items():
 s=o(k).read();rd=s.m_RD;at=atlas1[s.m_RenderDataKey]
 x,y,X,Y=slot['rect'];l,bottom=slot['origin']
 assert rr(rd.textureRect)==[l,bottom,l+X-x,bottom+Y-y]
 assert [at.atlasRectOffset.x,at.atlasRectOffset.y]==[x-l,y-bottom]
 assert [at.textureRectOffset.x,at.textureRectOffset.y]==[l,bottom]
 assert (at.uvTransform.y,at.uvTransform.w)==(512+x-l,512+y-bottom)
 im,s,m=get(k)
 assert len(m.m_Vertices)>=4
 for (px,py,z),(u,w) in zip(m.m_Vertices,[(l,bottom),(l,bottom+Y-y),(l+X-x,bottom+Y-y),(l+X-x,bottom)]):
  assert abs(px*s.m_PixelsToUnits+512-u)<.001 and abs(py*s.m_PixelsToUnits+512-w)<.001
for name,record in before55['本批'].items():
 record['本轮变化']=sorted(set(record['static'])&set(audit['actual']))
 assert bool(record['本轮变化'])==(name in choice)
 record['状态']='离线修订，待审' if name in choice else '保留 055'
assert 'OK' in (rep/'tests.log').read_text('utf-8-sig')
bind(rep/'coverage.json',before55)
paths=[*out.glob('*.json'),*out.glob('*.undo'),*out.glob('review/*.png'),*root.glob('scripts/task058*.py'),rep/'tests.log',rep/'coverage.json',rep/'baseline.json',work/'build.json',work/'r2/build.json',work/'r2/reject.json',work/'r2/geometry.json']
assert len(list(out.glob('review/*.png')))==6
bind(rep/'summary.json',{'状态':'完成离线回读，待人工美术审阅','选定':'artifacts/task058/r3/package','candidate':F,'parent':D,'CP016':C,'设计':choice,'材质':'056 C 一次 40%','对055':audit['actual'],'对CP016':audit['cumulative'],'战斗保持':audit['battle'],'核验':audit['checked'],'回归':'18/18','恢复':'r3 → 055 → CP016 各五项通过，安装 A 和备份前后相符','返工':['首包投影边缘采到旧像素','r2 修复边距，r3 优化 BC3 颜色'],'图集':'7042 三个目标项改变，另五项一致，枢轴与 PPU 不变。四角位置及 UV 回读一致。','限制':'仅离线，mip 5 及以后保持父包，需实机检查细梢与远距。','Gemini美元':0,'人工阻塞':0,'SHA256':{p.relative_to(root).as_posix():digest(p) for p in paths}})
log('MH03 C、MH04 E、MH08 FH05 FH08 056C VERIFIED。r3 选定。独立回读、恢复链、安装、目检和 18 回归通过。见 reports/task058/summary.json。下一步中文交接和人工审阅。')
