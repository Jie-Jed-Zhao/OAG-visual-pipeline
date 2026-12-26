from task055_classify import *
shifts={k:(0,-8) for k in ids('M','H',3)[:2]}
old=read(cp.parent/'audit.json')['fingerprints']
shared=set(read('artifacts/task050/audit.json')['sharedBattle'])
locks={k:old[k][0] for k in shared}
cl=read(out/'classification.json')
s=src('047_audit').split('\n',1)[1].replace("'S2:'+str(o(k)","'S1:'+str(o(k)")
s=s[:s.index('locks=read')]+"""assert a['battle']==sorted(cl['eligible']) and set(a['static'])=={k for tag,i,ks in entries() for k in ks[1::3] if k}|set(shifts)
assert b['classification']==digest(out/'classification.json')
log('内存逆差分 CP016 五项通过，回读像素中。')
"""+s[s.index('keys=set(old)'):]
s=s[:s.index('assert expected &')]+"""keys.update(cl['static']+cl['other']+cl['prior'])
assert not expected & (set(cl['prior'])|set(cl['other']))
"""+s[s.index('def scan'):]
exec(s.replace('cp014Regression','cp016Regression').replace('max(error.values())','error').replace('priorControlsNowTargets=', 'battleOverlap=sorted(expected&shared),priorControlsNowTargets='))
assert json.loads(json.dumps(classify()))==cl
log('全部目标 VERIFIED 解码、逆差分和共享关系。见 audit.json。下一步 review。')
