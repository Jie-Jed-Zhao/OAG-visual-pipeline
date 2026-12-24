from task050_base import *
import re
out=root/'artifacts/task054';rep=root/'reports/task054'
pkg=root/'artifacts/task052/r2/package'
bg='#495a70'
def note(msg):
 with (out/'resume.md').open('a',encoding='utf8') as f:f.write('\n'+now()+' '+msg+' Gemini $0 未决 0。\n')
def look():
 style(-1);colors.update(eye=(247,67,61,255),hair=(65,56,70,255))
def put(p,d):
 if p.exists():assert read(p)==json.loads(json.dumps(d))
 else:dump(p,d)
def plate(p,cells,w,h,n):
 if not p.exists():grid([(t,a,bg) for t,a in cells],w,h,n,p)
if __name__=='__main__':
 load(pkg);look()
 m=read('reports/task050/mapping.json')
 data={};atl={};keys=[]
 for i in [13,14,11,12]:
  k=ref('F',i);raw=o(k).get_raw_data()
  print(k,rows[k],len(raw),raw.hex() if i==13 else '',flush=True)
  if i<13:continue
  assert rows[k]['M']==rows[k]['F']==m['layers']['MF'+str(i)]
  data[k]=dict(row=rows[k],hex=raw.hex(),battle=rootid('F',i));keys+=[k,rootid('F',i)]
  for j in mapping['MF'+str(i)]:
   keys.append(j);im,s,_=get(j);a=s.m_SpriteAtlas.deref_parse_as_object();r=records[j]
   tex=o('S2:'+str(r['texture'])).read()
   data[j]=dict(record=r,pivot=[s.m_Pivot.x,s.m_Pivot.y],ppu=s.m_PixelsToUnits,hash=pixels[j],packed=bool(s.m_SpriteAtlas))
   rects=[]
   for _,rd in a.m_RenderDataMap:
    q=rd.textureRect;rects.append([q.x,q.y,q.width,q.height,rd.texture.m_PathID])
   atl[str(r['atlas'])]=dict(size=[tex.m_Width,tex.m_Height],mips=tex.m_MipCount,rects=rects,packed=[x.m_PathID for x in a.m_PackedSprites])
   print(j,r,len(rects),tex.m_Width,tex.m_Height)
 hits={}
 for a,file in files.items():
  ix=0 if a=='S2' else next((i for i,x in enumerate(file.externals,1) if x.path.lower().endswith('sharedassets2.assets')),None)
  if ix is None:continue
  lookup={struct.pack('<iq',ix,int(k[3:])):k for k in keys}
  regex=re.compile(b'|'.join(map(re.escape,lookup)))
  for pid,ob in file.objects.items():
   if ob.type.name in ('Texture2D','AudioClip','Mesh'):continue
   for match in regex.finditer(ob.get_raw_data()):
    if match.start()%4==0:hits.setdefault(lookup[match.group()],[]).append([a+':'+str(pid),ob.type.name,match.start()])
 print(hits,colors,flush=True)
 put(rep/'mapping.json',dict(objects=data,atlases=atl,hits=hits,colors=colors,heads=rows['S2:11439'],assembly={g:parts(g,23 if g=='M' else 3,13) for g in 'MF'}))
 note('mapping.json 已完成。下一步检查 scout.png 和行结构。')
 cells=[]
 for h,b in [(23,0),(2,1),(5,2),(7,3),(9,4),(29,5),(1,6),(23,7),(2,8),(5,9),(7,10),(9,11),(23,12),(23,13),(23,14)]:
  cells.append((f'H{h} B{b}',still('Shield',h,13,b).crop((315,226,901,812))))
 for h in [3,7,21,34,44]:cells.append((f'F H{h}',still('Rogue',h,14,0).crop((315,226,901,812))))
 plate(out/'scout.png',cells,186,186,5)
 note('scout.png 已生成。下一步确定装配后写 task054_study.py。')
