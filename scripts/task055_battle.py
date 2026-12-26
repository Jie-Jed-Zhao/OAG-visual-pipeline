from task055_classify import *
exec(src('047_render').split('\n',1)[1].split('cases=')[0])
for t,i in [('F',7),('B',7),('B',8)]:
 for u,k in dynamic(t,i).items():roles[u]=role(t,i,o(u).read().m_SortingOrder,k)
cases=[(job,h,7,b) for h in [6,8,9,1,3,4,5,29] for job,b in ([('Shield',7),('Mage',0)] if h in (6,9) else [('Archer',8),('Rogue',0)] if h==8 else [('Shield',0)] if h in (3,4) else [('Rogue',0)])]
if __name__=='__main__':
 frames=out/'battle';frames.mkdir(exist_ok=True)
 results={}
 for stage,path in [('P',cp),('N',pkg)]:
  switch(path);cached.cache_clear()
  for j,c in enumerate(cases):
   style(3)
   for p in ['Idle','Strike' if c[0]=='Mage' else 'Attack','Hit','Casting1']:
    name=str(j)+p
    im,items=unit(*c,p)
    fp=hashlib.sha256(im.tobytes()).hexdigest()
    if stage=='P':results[name]=dict(items=items,parent=fp)
    else:
     row=results[name];assert row['items']==items
     row.update(candidate=fp,changed=fp!=row['parent'])
     if c[1] not in (6,8,9):assert not row['changed']
     im=im.crop(im.getbbox());im.thumbnail((540,540))
     im.save(frames/(name+'.png'))
   textures.clear();print(stage,c,flush=True)
 dump(out/'battle.json',dict(candidate=D,cases=cases,results=results,frames={p.name:digest(p) for p in frames.glob('*.png')}))
 log('战斗装配完成 battle.json。下一步汇总审图。')
