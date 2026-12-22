"""Inspect the original and new neck joins at the same serialized transforms."""
import task044_render as r
if __name__=='__main__':
 r.init()
 from task044_render import *
 q=src('043_review');exec(q[q.index('def text('):q.index('def plates(')].replace('043      +      ARCHER','044      +      MAGE'))
 dest=out/'v1';review=dest/'plates'
 sig=read(dest/'audit.json')['candidate'];verify(dest/'package',sig)
 im=page('10    CONTACT','头颈衔接    姿态诊断','每行取相同位置，离线变换未应用动画曲线。请在游戏中核对头部是否跟随上身倾斜。',1456,1390)
 crops={};alphaHashes={}
 for i,foldername in enumerate([game,cp,dest/'package']):
  switch(foldername)
  for j,s in enumerate(samples):
   for t,p in enumerate(['HostileCasting','Hit']):
    tile,_=unit(s,p)
    key=str(j)+p
    alphaHashes.setdefault(key,[]).append(hashlib.sha256(alpha(tile).tobytes()).hexdigest())
    pic=tile.crop((875,457,1345,747))
    card(im,16+i*476,345*(j*2+t),470,335,'AB'[j]+'    /    '+['敌对施法','受击'][t]+'    /    '+['原版','CP013','Task044'][i],pic,False,i)
 assert all(v[1]==v[2] for v in alphaHashes.values())
 save(im,'10-neck')
 dump(dest/'neck.json',dict(candidate=sig,alpha=alphaHashes,image=digest(review/'10-neck.png')))
