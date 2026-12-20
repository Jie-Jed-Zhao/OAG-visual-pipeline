from task032_base import *
bundle=out/'package'
build=read(out/'build.json')
verify(game,parent['originalSHA256']);verify(cp,parent['jointSHA256'])
verify(bundle,{k:v['candidate'] for k,v in build['files'].items()})
poses0={'Idle':'Idle','Attack':'Attack','Hit':'Hit','Casting1':'Chanting','Hostile_Casting':'Chanting'}
maleColors=colors.copy();palette()
originalLogs={}
for pose,state in poses0.items():
 origPic,originalLogs[pose]=femaleBattle(pose,state)
 origPic.save(out/('original-'+pose+'.png'))
 if pose=='Idle':origPic.save(out/'vanilla-battle.png')
colors.update(maleColors)
use(bundle)
hair=d['Hair']
assert not diff(portrait(hair)[0],Image.open(out.parent/'task029/final/portrait.png'))
states=['Idle','Attack','Hit','Chanting']
fn=code[code.index('def battle('):code.index('# Verify the hair')].replace("assert state=='Idle'","assert state in states")
q=(here/'task030_poses.py').read_text('utf-8-sig')
exec(q[q.index('for key,slot'):q.index('ev={}')])
for pose,state in poses.items():
 assert not diff(trial(hair,state)[0],Image.open(cp.parent/('pose-'+pose+'.png'))),pose
print('male matched',flush=True)
skinlog.clear()
palette()
base=static(female());base.save(out/'final.png')
evidence=dict(malePixelMatch=['portrait',*poses],layers=female(),pose={},skin=skinlog,slotReload={},tint={},costUSD={})
for k,v in build['slots'].items():
 im=get(k)[0];reference=Image.open(out/('fit-'+idfile(k)))
 print(k,im.getbbox(),reference.getbbox())
 evidence['slotReload'][k]=[im.getbbox(),reference.getbbox()]
for pose,state in poses.items():
 im,log=femaleBattle(pose,state)
 assert log==originalLogs[pose]
 im.save(out/(pose+'.png'));evidence['pose'][pose]=log
 print(pose,im.getbbox(),len(log),flush=True)
 assert any(k in manager['weapons'] for k,v,*_ in log)
idle=femaleBattle()[0]
for st in states:femaleBattle('Idle',st)[0].save(out/('face-'+st+'.png'))
static(female('S2:7487')).save(out/'hair01.png')
static(female(face='S2:7469')).save(out/'face02.png')
femaleBattle(h='S2:7487')[0].save(out/'short.png')
femaleBattle(daggers=False)[0].save(out/'empty.png')
normal=colors.copy()
for name,change in [('hair',dict(hair=(129,70,62,255))),('eye',dict(eye=(252,165,41,255))),('skin',dict(base=(216,157,120,255),shade=(171,113,91,255)))]:
 colors.update(normal);colors.update(change)
 a=static(female());b=femaleBattle()[0]
 evidence['tint'][name]=[diff(base,a),diff(idle,b)]
 assert all(evidence['tint'][name])
 a.save(out/(name+'-test.png'));b.save(out/(name+'-q.png'))
colors.update(normal)
for label in ('iris','silver'):
 m=read(out/(label+'.json'));u=m['usage']
 evidence['costUSD'][label]=m['estimated_cost_usd']['amount']+(u['candidates_token_count']-sum(t['token_count'] for t in u['candidates_tokens_details']))*1.5e-6
assert not diff(base,static(female())) and not diff(idle,femaleBattle()[0])
assert set(fbody['parts']['body'])<=set(item[1] for log in originalLogs.values() for item in log)
assert not set(fbody['parts']['body']).intersection(trees['S1:12114']['parts']['body'])
evidence['originalOrderMatched']=list(originalLogs)
evidence['sharedRoots']={k:[t for t,node in trees.items() if k in node['renderers'].values()] for k in set(build['targets'])|set(fbody['parts']['head'])|{'S2:2364'}}
before=pixels.copy()
use(cp)
femaleBattle()[0].save(out/'inherited.png')
changed=[]
for k in build['targets']+list(build['slots']):
 get(k)
 if pixels[k]!=before[k]:changed.append(k)
assert len(changed)==len(build['targets'])+len(build['slots'])
evidence['changed']=changed
print('changed',len(changed),'unchanged',set(build['targets'])-set(changed),'skin',len(skinlog),evidence['costUSD'])
(out/'check.json').write_text(json.dumps(evidence,indent=2))
