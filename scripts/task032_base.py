"""Task032 - offline assembly. Roster only read during the explicit probe."""
from pathlib import Path
import sys,collections,zlib,shutil,etcpak,UnityPy
from PIL import ImageStat,ImageFilter,ImageOps
here=Path(__file__).resolve().parent
code=(here/'task024_assemble.py').read_text('utf-8-sig').split('results={};panels={}')[0]
code=code.replace('artifacts/task024\'','artifacts/task032\'').replace("save=folder/'111.save';before=digest(save)","")
code=code.replace("d=dict(roster(files))[636]","d=read('artifacts/task024/evidence.json')['appearance']")
exec(code)
if not (out/'.gitignore').exists():(out/'.gitignore').write_text('*\n')
cp=root/'artifacts/task030/package';parent=read('reports/checkpoint011/evidence.json')
orig=streams.copy()
def use(folder):
 for a,path in orig.items():
  streams[a]=folder/path.name
  if a!='R':files[a]=UnityPy.load((folder/path.with_suffix('').name).read_bytes()).file
 textures.clear();pixels.clear()
def verify(folder,table):
 for n,h in table.items():assert digest(folder/n)==h,n
def alpha(im):return im.getchannel('A')
channel=alpha
def flat(im):
 q=Image.new('RGB',im.size,'#384860');q.paste(im,mask=alpha(im));return q
def idfile(k):return k.replace(':','_')+'.png'
def mask(k):
 im,s,m=get(k);pts=[uv(s,complex(x,y)) for x,y,z in m.m_Vertices]
 dst=Image.new('L',im.size)
 for group in m.get_triangles():
  for tri in group:ImageDraw.Draw(dst).polygon([(pts[i].real,pts[i].imag) for i in tri],255)
 return dst
fbody=trees['S1:8059'];manager=inv['managers']['S1:8059']
def female(h='S2:7489',face='S2:7468'):
 h=rows[h]['F'];c=rows['S1:44431']['F'];head=rows['S2:11439']['F'];eyes=rows[face]['F']
 return [(h[-1],'hair'),(c[2],'base'),(c[3],'shade'),(c[0],None),(head[0],'base'),(head[1],'shade'),(h[0],'shade'),(head[2],None),*zip(eyes[1:],[None,'eye',None,None]),(h[1],'hair'),(h[2],None)]
def static(layers,images=None):
 im=Image.new('RGBA',(1300,1300))
 for k,c in layers:
  if not k:continue
  tile=images[k] if images and k in images else get(k)[0]
  im.alpha_composite(tint(tile,c).resize(im.size,Image.Resampling.LANCZOS))
 return im
def fmount():
 a,b=[world(tr(o(manager[x]).read())) for x in ('hair','face')]
 assert a==b
 return a
def projected(t):
 # Columns of the local XY basis. Offhand slots can be mirrored by a 180 degree 3D rotation.
 if not t.m_Father.m_PathID:return 1,1j,0
 u,v,z=projected(t.m_Father.deref_parse_as_object())
 q=t.m_LocalRotation;s=t.m_LocalScale;p=t.m_LocalPosition
 x,y,r,w=q.x,q.y,q.z,q.w
 assert abs(x*r-w*y)+abs(y*r+w*x)<1e-4
 return ((u*(1-2*(y*y+r*r))+v*2*(x*y+w*r))*s.x,(u*2*(x*y-w*r)+v*(1-2*(x*x+r*r)))*s.y,z+u*p.x+v*p.y)
def femaleBattle(pose='Idle',state='Idle',h='S2:7489',daggers=True):
 mount=fmount();items=[]
 for k,v in fbody['renderers'].items():
  path=fbody['paths'][k]
  if v and ('/Armor_04_'+pose+'/' in path or '/Head_Template/' in path) and (daggers or k not in manager['weapons']):items.append((k,v))
 if h:items.extend(trees[rows[h]['roots'][0]]['renderers'].items())
 items.extend(('S2:'+str(x['renderer']),'S2:'+str(x['sprite'])) for x in read('reports/task021/mapping.json')['states'][state])
 items.sort(key=lambda e:o(e[0]).read().m_SortingOrder)
 panel=Image.new('RGBA',(720*S,600*S));log=[]
 for k,v in items:
  r=o(k).read();go=r.m_GameObject.deref_parse_as_object();a,j,b=projected(tr(go))
  if k.startswith('S2'):a,b=combine(mount,(a,b));j*=mount[0]
  color='base' if k in manager['base'] else 'shade' if k in manager['shade'] else {'S2:2364':'eye','S2:968':'eye','S2:1007':'shade','S2:2344':'hair','S2:2406':'hair','S2:1098':'hair','S2:2505':'shade'}.get(v)
  im,s,m=get(v);im=tint(im,color)
  verts=[complex(x,y) for x,y,_ in m.m_Vertices]
  src=[uv(s,p) for p in verts]
  dst=skin(k,go,s,m) if k in fbody['skinned'] else [screen(a*(-p.real if r.m_FlipX else p.real)+j*(-p.imag if r.m_FlipY else p.imag)+b) for p in verts]
  assert all(0<p.real<panel.width and 0<p.imag<panel.height for p in dst)
  raster(panel,im,src,dst,[tri for group in m.get_triangles() for tri in group])
  log.append([k,v,r.m_SortingOrder,color])
 return panel,log
def palette():colors.update(hair=(255,255,255,255),eye=(0,255,255,255))
if __name__=='__main__':
 save=folder/'111.save';before=digest(save)
 q=dict(roster(files))[638]
 assert q['recruited'] and not any(q[k] for k in ['Gender','FaceExtras','CustomPortraitID','UserPortraitFilePath','weapon'])
 assert [q[k] for k in ['Hair','Face','CharacterClass','SkinColor']]==['S2:7489','S2:7468','S1:44431','PALE']
 palette();assert colors['eye']==rgb(q['EyeColor']) and colors['hair']==rgb(q['HairColor'])
 assert digest(save)==before
 verify(game,parent['originalSHA256']);verify(cp,parent['jointSHA256'])
 raw=o('S2:11343').get_raw_data()
 assert [struct.unpack_from('<iq',raw,i) for i in range(36,len(raw),12)]==[(0,6252),(0,6179),(0,6126),(0,0)]
 layers=female()
 for k,c in layers:
  im,s,m=get(k);rr=records[k];t=o(k.split(':')[0]+':'+str(rr['texture'])).read()
  print(k,im.size,im.getbbox(),rr['atlas'],rr['texture'],t.m_Width,t.m_Height)
  im.save(out/idfile(k))
 static(layers).save(out/'vanilla.png')
 im,log=femaleBattle();im.save(out/'vanilla-battle.png')
 print('mount',fmount(),im.getbbox())
 print([x for x in log if x[0].startswith('S2')])
 use(cp)
 assert not diff(static(layers),Image.open(out/'vanilla.png'))
 im,log=femaleBattle();im.save(out/'inherited.png')
 for k in fbody['parts']['body']+list(trees['S2:2593']['renderers'].values()):get(k)[0].save(out/idfile(k))
 (out/'probe.json').write_text(json.dumps(dict(layers=layers,colors=colors,records=records,log=log),indent=2))
