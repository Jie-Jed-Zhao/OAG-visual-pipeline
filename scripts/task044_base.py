"""Task044 Mage, private offline package, CP013 parent."""
from pathlib import Path
import re,sys
from task043_base import src
def start():
 q=src('032_base').split("if __name__==")[0].replace('artifacts/task032','artifacts/task044')
 exec(q.split('def femaleBattle')[0],globals())
 cb=src('035_base');exec(cb[cb.index('def ref('):cb.index("if __name__",cb.index('def ref('))],globals())
 global cp,proof,archer,archsig,mage,tree,mgr,samples,poses,roles,paint,protected,ward
 cp=root/'artifacts/task040/package';proof=read('reports/checkpoint013/evidence.json')
 archer=root/'artifacts/task043/r1/v2';archsig=read('reports/task043/summary.json')
 mage=rows['S1:44428'];tree=trees[mage['roots'][1]];mgr=inv['managers'][mage['roots'][1]]
 samples=[v for _,v in roster(files,'autosave') if v['recruited'] and v['CharacterClass']=='S1:44428']
 samples.sort(key=lambda v:v['Hair'],reverse=True)
 assert [(s['Hair'],s['Face'],s['Gender'],s['weapon']) for s in samples]==[(ref('H',34),ref('F',6),0,None),(ref('H',4),ref('F',10),0,None)]
 assert not any(v['FaceExtras'] or v['CustomPortraitID'] or v['UserPortraitFilePath'] for v in samples)
 poses={'Idle':'Idle','Casting1':'Chanting','HostileCasting':'Chanting','Strike':'Attack','Hit':'Hit'}
 roles=read('artifacts/task035/roles.json')
 protected={tree['renderers'][u] for u in mgr['base']+mgr['shade']+mgr['weapons']}
 paint=sorted(set(tree['parts']['body'])-protected)
 ward=set(archsig['changed'])
 # Cache the historical native atlas reader by file and atlas ID.
 reader=code[code.index('def sprite('):code.index('def rgb(')]
 exec(reader.replace('atlas = s.m_SpriteAtlas.deref_parse_as_object()',"""atkey=(index,s.m_SpriteAtlas.m_PathID)
        if atkey not in atlas_cache:atlas_cache[atkey]=s.m_SpriteAtlas.deref_parse_as_object()
        atlas=atlas_cache[atkey]"""),globals())
 switch(game)
def switch(p):
 global atlas_cache
 atlas_cache={};use(p)
def dump(p,d):
 with p.open('x',encoding='utf8') as h:json.dump(d,h,indent=1,ensure_ascii=False)
def check():
 verify(game,proof['originalSHA256']);verify(cp,proof['jointSHA256']);verify(archer/'package',archsig['candidate'])
 for n,h in archsig['images'].items():assert digest(archer/n)==h
 for n in ('build.json','audit.json','plates.json','sample.json'):assert digest(archer/n)==archsig['proof'][n]
 return {k:digest(folder/(k+'.save')) for k in ('111','autosave')}
def probe():
 evidence=dict(samples=samples,slots=mage,manager=mgr,paint=paint,protected=sorted(protected),poses={},mapping={})
 for slot in ('111','autosave'):
  xx=[v for _,v in roster(files,slot) if v['recruited'] and v['CharacterClass']=='S1:44428']
  evidence[slot]=[all(any(all(v[k]==w[k] for k in ('Hair','Face','HairColor','SkinColor','EyeColor','weapon')) for w in xx) for v in samples),len(xx)]
 print(evidence['111'],len(paint),mage)
 for t,i in [('H',34),('H',4),('F',6),('F',10)]:
  g=rootid(t,i)
  print(t,i,rows[ref(t,i)]['name'],[(u,v,o(u).read().m_GameObject.deref_parse_as_object().m_Name,roles.get(u)) for u,v in trees[g]['renderers'].items()][:7])
  evidence['mapping'][t+str(i)]=rows[ref(t,i)]
 for p in poses:
  items=[]
  for u,v in tree['renderers'].items():
   if '/Armor_03_'+p+'/' in tree['paths'][u]:
    items.append([u,v,o(u).read().m_SortingOrder,tree['paths'][u],u in tree['skinned']])
  evidence['poses'][p]=items
  print(p,[(x[0],x[1],x[3]) for x in items if x[0] in mgr['weapons']])
 switch(cp)
 ks=paint+list(mage['F'][2:]);sheet=Image.new('RGB',(1200,((len(ks)+6)//7)*162),'#455472')
 for j,k in enumerate(ks):
  im=get(k)[0];pic=im.crop(im.getbbox());pic.thumbnail((168,135));x=j%7*170;y=j//7*162
  sheet.paste(pic,(x,y+21),pic);ImageDraw.Draw(sheet).text((x,y),k+' '+str(im.size))
 sheet.save(out/'map.png')
 get(mage['F'][0])[0].save(out/'base.png')
 evidence['records']=records
 dump(out/'survey.json',evidence)
 dump(out/'start.json',check())
if __name__=='__main__':
 start();probe()
