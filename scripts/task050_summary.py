from task050_base import *
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
assert head=='c72c136809cefcd3947ee0e6ba6d3e817eba803f'
a,b,t,z=[read(out/(x+'.json')) for x in ['audit','build','static','battle']]
D=a['candidate'];verify(out/'package',D)
assert D==t['candidate']==z['candidate']=={n:x['candidate'] for n,x in b['files'].items()}
assert a['parent']==P==a['recovery']['parent'] and a['build']==digest(out/'build.json')
assert b['allow']==a['allow']==digest(out/'allow.json') and set(a['actual'])==allowed
assert z['poses']==digest(out/'poses.json')
images=dict(t['images'],**{'C.png':z['image']})
for n,h in images.items():assert digest(out/'review'/n)==h
assert 'CP015 verified' in (out/'final-check.log').read_text('utf16')
assert 'Ran 18 tests' in (out/'tests.log').read_text('utf-8-sig')
counts={}
for g,x in freeze['coverage'].items():
 new=[n[:2]+str(int(n[2:])) for n in faces if n[:2]==g]
 assert set(new)<=set(x['todo'])
 counts[g]=dict(total=x['total'],cp015=x['ids'],added=new,produced=len(x['ids'])+len(new),remaining=sorted(set(x['todo'])-set(new)))
assert sum(x['produced'] for x in counts.values())==54
coverage=dict(counts=counts,total=98,produced=54,remaining=44,correction=['MB09'],pending=names,acceptedNew=[],checkpointAdded=[],deferred=[])
if not (rep/'coverage.json').exists():dump(rep/'coverage.json',coverage)
assert read(rep/'coverage.json')==coverage
load(parent)
hits=read(out/'refs.json')
record={}
for i in [3,5,8,10,11,12,13,14]:
 k=ref('F',i);record[k]=dict(row=rows[k],possibleConsumers=[[u,o(u).read(check_read=False).m_Name,off] for u,typ,off in hits[k] if typ=='MonoBehaviour'])
for k in allowed:
 assert {typ for u,typ,off in hits[k]}=={'MonoBehaviour','SpriteAtlas'}
 assert {u for u,typ,off in hits[k] if typ=='MonoBehaviour'}=={ref(n[1],int(n[2:])) for n,ks in mapping.items() if k in ks}
battle={n:sorted(set(cov[n]['battle'])&set(cov['FF3']['battle'])) for n in ['MF2','FF2','MF3']}
# Verify non-target entries and every BC3 block touching their rectangles in both mixed atlases.
checks={}
for aid in [7038,7039]:
 load(parent)
 atlas=o('S2:'+str(aid)).read()
 keys=[o(k).read().m_RenderDataKey for k in mapping['MF'+str(aid-7025)]]
 others=[(key,rd) for key,rd in atlas.m_RenderDataMap if key not in keys]
 tex=o('S2:'+str(b['atlas'][str(aid)]['texture'])).read();st=tex.m_StreamData
 def blocks(folder):
  with (folder/st.path).open('rb') as f:f.seek(st.offset);return f.read(st.size)
 x,y=blocks(parent),blocks(out/'package')
 load(out/'package');new=dict(o('S2:'+str(aid)).read().m_RenderDataMap)
 pos=0;checks[aid]=[]
 for level in range(tex.m_MipCount):
  scale=2**level;w=max(1,tex.m_Width//(4*scale));h=max(1,tex.m_Height//(4*scale))
  locked=set()
  for key,rd in others:
   q=rd.textureRect
   assert q==new[key].textureRect and rd.uvTransform==new[key].uvTransform
   for j in range(int(q.y/(4*scale)),math.ceil((q.y+q.height)/(4*scale))):
    for i in range(int(q.x/(4*scale)),math.ceil((q.x+q.width)/(4*scale))):locked.add(j*w+i)
  changed={i for i in range(w*h) if x[pos+i*16:pos+i*16+16]!=y[pos+i*16:pos+i*16+16]}
  assert not locked&changed and (level<5 or not changed)
  checks[aid].append([len(locked),len(changed)]);pos+=w*h*16
 assert pos==st.size
bound={p.relative_to(root).as_posix():digest(p) for p in [*out.glob('*.json'),*out.glob('*.undo'),*out.glob('*.log'),*out.glob('*.png'),*rep.glob('*.json'),*root.glob('scripts/task050_*.py'),root/'reports/checkpoint015/evidence.json'] if p.name!='summary.json'}
dump(rep/'summary.json',dict(task='050',status='READY FOR HUMAN ART REVIEW',selected='r1',head=head,package=str(out/'package'),parent=P,candidate=D,original=freeze['originalSHA256'],beforeAfter='checkpoint015_verify PASS twice',expected=sorted(allowed),actual=a['actual'],mapping=mapping,records=record,FF03BattleOverlap=battle,checked=a['checked'],battleProtected=len(a['sharedBattle']),mixedAtlasLockedChanged=checks,restored=a['recovery']['parent'],images=images,bound=bound,internalRetention=[13,13],newFaces=12,uniqueFaceSprites=41,corrected=['MB09'],gemini=dict(requests=0,usd=0,pending=0,budget=1.5),human=dict(steering=1,requiredIntervention=0,artReview='pending'),firstObserved='2026-12-24T03:36:55+13:00',indexed=now()))
print(battle,checks,now())
resume('证据绑定完成','r1 全部 13 项通过内部离线核验，无延期，summary.json 和 coverage.json 已写入 reports/task050，安装及备份复核通过。','完成 docs/task050.md 和任务运行结果.md，核验报告绑定，不部署')
