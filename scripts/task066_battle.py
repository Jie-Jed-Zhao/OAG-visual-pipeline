from task066_review import *
q=src('047_render');exec(q[q.index("q=src('043_render')"):q.index('@lru_cache')])
def run():
 load()
 roles.update(read('artifacts/task047/v2/allow.json')['roles'])
 for n,cs in [('11A',mixed('S 23 7 11 G 0,A 19 13 12 W 1,R 21 4 0 N 2,M 36 7 0 S 0')),('11B',mixed('A 2 7 9 N 2,S 39 7 8 W 1,M 32 1 0 B 1,R 13 14 0 R 0'))]:
  if existing(n) and all(any(r[3]=='eye' for r in v['battleLayers']) for v in read(report/(n+'.json'))['cases'] if 'battleLayers' in v):continue
  cells=[]
  for j,c in enumerate(cs):
   g,h,f,b,col,sk,job=c
   for u,row in inventory[g+'H%02d'%h]['battle'].items():roles[u]=row['tint']
   if b:
    for u in dynamic('B',b):roles[u]='hair'
   for u,k in dynamic('F',f).items():
    if k and 'eyecolo' in o(k).read().m_Name.lower():roles[u]='eye'
   for pose in ['Portrait','Idle','Strike' if job=='Mage' else 'Attack']:
    code=n+'-%02d'%(len(cells)+1)
    if pose=='Portrait':im,v=portrait66(c);crop=frames['body']
    else:
     v=layers(c);v['staticReference']=v.pop('layers')
     im,log=unit(job,h,f,b,pose)
     v['battleLayers']=log
     for u,k,z,t in log:
      if k in fp:assert pixels[k]==fp[k][0]
     for u,r in inventory[g+'H%02d'%h]['battle'].items():
      assert [u,r['sprite'],r['order'],r['tint']] in log
     if b:assert any(u in dynamic('B',b) and t=='hair' for u,k,z,t in log)
     x,y,X,Y=im.getbbox();cx=(x+X)//2;cy=(y+Y)//2
     assert any(r[3]=='eye' for r in log)
     crop=(cx-720,cy-720,cx+720,cy+720)
     assert crop[0]<=x<X<=crop[2] and crop[1]<=y<Y<=crop[3]
    path=rawdir/(code+'.png');im.save(path,compress_level=2)
    v.update(id=code,pose=pose,full='full/'+path.name,sha256=digest(path),crop=crop)
    cells.append((code+'   '+(label(c) if pose=='Portrait' else job+' / '+pose),im.crop(crop),v))
    textures.clear()
   print(n,j,flush=True)
  savepage(n,'立绘与战斗  /  离线姿态',cells,3,365,neutral)
if __name__=='__main__':run()
