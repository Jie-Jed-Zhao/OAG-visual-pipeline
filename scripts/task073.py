"""Task073. Local-only, cwd repository root. Run A B C D in order."""
import json,sys,hashlib,collections,struct,shutil,zlib,subprocess,functools
from pathlib import Path
import UnityPy,etcpak,texture2ddecoder
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageStat
from UnityPy.helpers.MeshHelper import MeshHandler
if not __debug__:raise RuntimeError('assertions required')
work=Path('artifacts/task073');package=work/'package';review=work/'review';reports=Path('reports/task073')
cp=Path('artifacts/task070/package')
game=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
def j(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(n,d):
 p=reports/(n+'.json');tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8');tmp.replace(p)
def identity(d):return sha(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def inputHashes(paths):return {str(p):digest(p) for p in paths}
E=j('reports/checkpoint017/evidence.json')['verified'];F=E['fullPackage'];A=E['originalSHA256']
ids=['S1:44429','S1:44440','S1:44492'];allow=['R:2826','R:2761','R:3656'];names=['牧师','主教','圣者']
data=j('reports/task072/inventory.json')['classes'];cons=j('reports/task072/consumers.json')
rows=j('reports/task023/inventory.json')['rows']
res='resources.assets.resS'
def check():
 assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()=='4b5db0ad1220ae4af887658cdf03bdf9f61d731d'
 assert identity(F)=='1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11' and identity(A)=='829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'
 for n,h in F.items():assert digest(cp/n)==h and digest(game/n)==A[n]==digest(Path('artifacts/task069/original' if n=='resources.assets' else 'artifacts/task029/installation/original')/n)
 for path,h in j('reports/task072/resume.json')['outputs'].items():assert digest(path)==h
 assert digest('reports/task023/inventory.json')==j('reports/task072/resume.json')['inputs']['reports/task023/inventory.json']
def mark(stage,paths,nxt):
 state=j(reports/'resume.json') if (reports/'resume.json').exists() else dict(task='073',baseline='CP017',parent=identity(F),files={},externalCalls=0,USD=0)
 state['files'].update(inputHashes(paths));state.update(stage=stage,next=nxt,validation='Passed through '+stage,art='pending Human',runtime='RUNTIME_NOT_TESTED')
 put('resume',state)
def src(n):return Path('scripts/task'+n+'.py').read_text('utf-8-sig')
def load(folder):
 global files,streams,textures,records
 files={a:UnityPy.load((folder/n).read_bytes()).file for a,n in [('R','resources.assets'),('S1','sharedassets1.assets'),('S2','sharedassets2.assets')]}
 streams={a:folder/n for a,n in [('R',res),('S1','sharedassets1.assets.resS'),('S2','sharedassets2.assets.resS')]}
 textures={};records={};tile.cache_clear()
def o(k):
 a,i=k.split(':');return files[a].objects[int(i)]
q=src('024_assemble');exec(q[q.index('def sprite('):q.index('def rgb(')])
@functools.lru_cache(48)
def tile(k):
 if len(textures)>5:textures.clear()
 a,i=k.split(':');return sprite(a,int(i))[0]
def pointer(k,p):
 f,i=struct.unpack_from('<iq',o(k).get_raw_data(),p)
 if not i:return None
 return ('R' if f and o(k).assets_file.externals[f-1].path.endswith('resources.assets') else k.split(':')[0] if not f else '?')+':'+str(i)
def seq(i,h=13,face=2):
 a=rows['S2:'+str(7486+h)];H=a['F'];nf,nb=a['frontBack'][2:]
 facekeys=rows['S2:'+str(7467+face)]['F']
 main,_,base,shade=data[ids[i]]['F']
 return [(H[-1] if nb else None,'hair'),(base,'base'),(shade,'shade'),(main,None),('S1:2385','base'),('S1:2101','shade'),(H[0],'shade'),('S1:2303',None),(H[nf],'hair'),*zip(facekeys,[None,None,'eye',None,None]),(H[1],'hair'),(H[2] if nf==3 else None,None)]
def dress(i,replace=None,h=13,face=2,sk=0,hair=(119,69,57)):
 colors=dict(hair=hair,base=[(253,228,221),(141,81,61)][sk],shade=[(241,178,158),(99,48,44)][sk],eye=(70,185,195))
 im=Image.new('RGBA',(1300,1300))
 for k,t in seq(i,h,face):
  if k:
   a=replace if k==allow[i] and replace is not None else tile(k)
   if a.size!=im.size:a=a.resize(im.size,Image.Resampling.LANCZOS)
   if t:a=ImageChops.multiply(a,Image.new('RGBA',a.size,colors[t]+(255,)))
   im.alpha_composite(a)
 return im
def flat(im):
 bg=Image.new('RGB',im.size,'#495f77');bg.paste(im,mask=im.getchannel('A'));return bg
def preview():
 im=Image.new('RGB',(1560,1040))
 for i,k in enumerate(allow):
  im.paste(flat(dress(i)).resize((520,520)),(520*i,0))
  im.paste(flat(tile(k)).resize((520,520)),(520*i,520))
 im.save(work/'layout.jpg',quality=95)
def stageA():
 check();load(cp);info={}
 for i,k in enumerate(allow):
  c=ids[i];r=data[c];g=r['roots'][1];root=cons['roots'][g];p=r['offset']
  assert [pointer(c,p+12*j) for j in range(13)]==r['roots']+[None]+r['M']+r['F']+r['icons']
  assert g==['S1:11075','S1:6065','S1:9157'][i] and len(root['parts']['body'])==[40,33,47][i] and root['parts']['weapon']==['S1:1677']
  assert len(j('reports/task072/production-units.json')['clothing'][g]['poses'])==5
  assert k==r['F'][0] and not r['F'][1]
  for v in filter(None,r['F']):assert sha(tile(v).tobytes())==cons['sprites'][v]['CP']
  m=cons['sprites'][k];t=o(m['texture']).read()
  assert t.m_TextureFormat==12 and t.m_StreamData.path==res and not m['packing']
  neigh=[s for s,v in cons['sprites'].items() if v['texture']==m['texture'] and s!=k]+cons['neighbors'].get(m['texture'],[])
  direct={u:v[:2] for u,v in cons['alignedCandidates'].items() if any(y==k for x,y in v[2])}
  info[k]=dict(classID=c,slots=r['F'],root=g,body=len(root['parts']['body']),direct=direct,metadata=m,UV=records[k],neighbors=neigh,texture=[t.m_Width,t.m_Height,t.m_MipCount,t.m_StreamData.offset,t.m_StreamData.size],layers=seq(i))
  print(k,records[k],direct,len(neigh))
 put('plan',dict(commit='4b5db0ad1220ae4af887658cdf03bdf9f61d731d',parent=F,original=A,targets=info,allow=allow,rule='resources.assets.resS BC3 color halves only, mip 0-4, alpha>=128, exclude expanded neighbor meshes',inputs=inputHashes(['scripts/task024_assemble.py','scripts/task026.py','scripts/task028_design.py','scripts/task044_art.py','reports/task072/resume.json','reports/checkpoint017/evidence.json'])))
 preview();mark('A',[reports/'plan.json',work/'layout.jpg'],'B C D')
if __name__=='__main__' and sys.argv[1]=='A':
 for d in [work,reports,review]:d.mkdir(exist_ok=True)
 (work/'.gitignore').write_text('*\n');stageA()
artfiles=[work/(k.replace(':','_')+'.png') for k in allow]+[work/'Saint-A.png']
def stageB():
 from task073_art import design
 load(cp);im=Image.new('RGB',(2080,520))
 for n,path in enumerate(artfiles):
  i=min(n,2);base=tile(allow[i]);art=design(i,base,n!=3)
  assert art.getchannel('A').tobytes()==base.getchannel('A').tobytes()
  art.save(path)
  im.paste(flat(dress(i,art,face=2)).resize((520,520)),(520*n,0))
 im.save(work/'studio.jpg',quality=97)
 mark('B',artfiles+[work/'studio.jpg',Path('scripts/task073_art.py')],'C D')
if __name__=='__main__' and sys.argv[1]=='B':stageB()
def verifyFiles():
 for p,h in (j(reports/'resume.json')['files']|j(reports/'plan.json')['inputs']).items():assert digest(p)==h,p
def safe(im):return im.getchannel('A').point(lambda v:255 if v>=128 else 0)
def channel(im):return im.getchannel('A')
def diff(x,y):return ImageChops.difference(x,y).getbbox()
def codec():
 global orig,targets,out
 out=work;orig=streams
 targets={k:Image.open(p).convert('RGBA') for k,p in zip(allow,artfiles)}
 for k,im in targets.items():assert not diff(channel(im),channel(tile(k)))
 q=src('026')
 q=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
 exec(q.replace("for a in ('R','S2'):","for a in ('R',):").replace('min(t.m_MipCount,3)','min(t.m_MipCount,5)').replace("package=out/'package';package.mkdir(exist_ok=True)",""),globals())
 for at,ks in groups.items():
  assert len(ks)==1 and set(neighbours[at])==set(j(reports/'plan.json')['targets'][ks[0]]['neighbors'])
def stageC():
 verifyFiles();assert j(reports/'resume.json')['stage']=='B'
 assert all(digest(cp/n)==h for n,h in F.items())
 load(cp);codec()
 blob=bytearray((cp/res).read_bytes());patches=[]
 for (a,t),ks in groups.items():encode(a,t,ks,blob,patches)
 undo=work/'colors.undo.zlib'
 undo.write_bytes(zlib.compress(b''.join(struct.pack('<Q8s',pos,b) for pos,b,_ in patches),9))
 package.mkdir(exist_ok=True)
 for n,h in F.items():
  p=package/n
  if p.exists():
   assert digest(p)==(sha(blob) if n==res else h),p
  elif n==res:p.write_bytes(blob)
  else:shutil.copyfile(cp/n,p)
 result={n:digest(package/n) for n in F}
 assert [n for n in F if result[n]!=F[n]]==[res] and result[res]==sha(blob)
 put('build',dict(files=result,identity=identity(result),blocks=len(patches),stats=stats,undo=digest(undo)))
 mark('C',[reports/'build.json',undo,*package.iterdir()],'D')
if __name__=='__main__' and sys.argv[1]=='C':stageC()

def audit():
 verifyFiles();check()
 b=j(reports/'build.json');assert set(p.name for p in package.iterdir())==set(F)
 assert b['files']=={n:digest(package/n) for n in F}
 assert {n for n in F if F[n]!=b['files'][n]}=={res}
 plan=j(reports/'plan.json')['targets']
 protected=set(['R:3001','R:3120','R:3709','R:2870','S1:1556','S1:1751','S1:2171','S1:1677','S2:1484','S2:1774','S2:1390'])
 for r in j('reports/task072/special-characters.json')['characters'].values():
  if 'portrait' in r:protected.add(r['portrait'][0])
 for i,k in enumerate(allow):
  protected.update(plan[k]['neighbors'])
  protected.update(cons['roots'][plan[k]['root']]['parts']['body'])
  for h,face in [(13,2),(27,9),(36,7)]:
   protected.update(x for x,t in seq(i,h,face) if x and x!=k)
 def fps(folder):
  load(folder);d={}
  for k in sorted(protected|set(allow),key=lambda s:str(cons['sprites'].get(s,{}).get('texture',s))):
   im=tile(k);d[k]=[sha(im.tobytes()),sha(channel(im).tobytes())]
  return d
 before=fps(cp);after=fps(package)
 actual=sorted(k for k in before if before[k]!=after[k])
 assert actual==sorted(allow) and all(before[k][1]==after[k][1] for k in before)
 for k in actual:
  assert before[k][0]==plan[k]['metadata']['CP']
  assert json.loads(json.dumps(records[k]))==plan[k]['UV']
 # Rebuild the permitted footprints from meshes. Prove every changed block lies
 # in the target footprint and no foreign mesh touches it at its mip scale.
 codec();info={};bounds=[]
 for (a,tid),ks in groups.items():
  k=ks[0];t=o('R:'+str(tid)).read();size=(t.m_Width,t.m_Height)
  active=Image.new('L',size);active.paste(safe(tile(k)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),records[k]['translation'])
  foreign=Image.new('L',size)
  for v in neighbours[a,tid]:foreign=ImageChops.lighter(foreign,meshmask(v,size))
  pos=t.m_StreamData.offset;info[k]=[]
  with (cp/res).open('rb') as old,(package/res).open('rb') as new:
   old.seek(pos);new.seek(pos)
   for m in range(5):
    w,h=[x>>m for x in size];n=w*h;ra=old.read(n);rb=new.read(n)
    def decode(raw):return Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(raw,w,h),'raw','BGRA')
    x,y=decode(ra),decode(rb);assert not diff(channel(x),channel(y))
    guard=foreign.resize((w,h),Image.Resampling.BOX).filter(ImageFilter.MaxFilter(3))
    delta=ImageChops.difference(x.convert('RGB'),y.convert('RGB'))
    assert not Image.composite(delta,Image.new('RGB',(w,h)),guard.point(lambda v:255 if v else 0)).getbbox()
    info[k].append(dict(level=m,changedBlocks=0,alphaEqual=True,neighborChanged=False,bbox=delta.getbbox()))
    bounds.append((pos,pos+n,k,m,w,active,foreign));pos+=n
 buf=bytearray((package/res).read_bytes());old=zlib.decompress((work/'colors.undo.zlib').read_bytes());seen=set()
 assert len(old)==16*b['blocks']
 for pos,prior in struct.iter_unpack('<Q8s',old):
  assert pos not in seen and buf[pos:pos+8]!=prior
  seen.add(pos)
  first,last,k,m,w,active,foreign=next(r for r in bounds if r[0]<=pos<r[1])
  index,off=divmod(pos-first,16);assert off==8
  y,x=divmod(index,w//4);s=4<<m
  box=(x*s,y*s,(x+1)*s,(y+1)*s)
  assert active.crop(box).getbbox() and not foreign.crop(box).getbbox(),(k,m,x,y)
  info[k][m]['changedBlocks']+=1;buf[pos:pos+8]=prior
 assert sha(buf)==F[res]
 for k,v in info.items():assert [m['changedBlocks'] for m in v]==[m['blocks'] for m in b['stats'][plan[k]['metadata']['texture']]['mips']]
 put('audit',dict(status='OFFLINE_VERIFIED',candidate=b['identity'],actual=actual,unexpected=[],protected=len(protected),beforeRGBA_alpha=before,afterRGBA_alpha=after,mips=info,blocks=len(seen),restored=sha(buf),untouchedFiles=sorted(set(F)-{res}),baselineRechecked=True))
 print('OFFLINE_VERIFIED',len(protected),len(seen),flush=True)
if __name__=='__main__' and sys.argv[1]=='audit':audit()
def plate(file,title,note,cells,cols,w,h):
 pad=22;gap=12;rows0=(len(cells)+cols-1)//cols
 width=2*pad+cols*(w+gap)-gap
 page=Image.new('RGB',(width,106+rows0*(h+44)),'#121f32');d=ImageDraw.Draw(page)
 def text(x,y,s,size,color='#faf0dd'):
  font=ImageFont.truetype('msyh.ttc',size)
  assert d.textlength(s,font=font)+x<width
  d.text((x,y),s,color,font)
 text(pad,14,title,25);text(pad,53,note,15,'#afc4da')
 for i,(label,img) in enumerate(cells):
  x=pad+(i%cols)*(w+gap);y=90+i//cols*(h+44)
  text(x,y,label,16,'#e5c393')
  page.paste(flat(img).resize((w,h),Image.Resampling.LANCZOS),(x,y+26))
 page.save(review/(file+'.png'))
def plates():
 import random
 checkbuild=j(reports/'build.json')
 assert j(reports/'audit.json')['candidate']==checkbuild['identity']
 assert all(digest(package/n)==h for n,h in checkbuild['files'].items())
 load(cp);old=[dress(i) for i in range(3)]
 load(package);new=[dress(i) for i in range(3)]
 alt=dress(2,Image.open(artfiles[3]))
 # A stable, separate key survives interrupted review builds.
 if (reports/'blind-key.json').exists():order=j(reports/'blind-key.json')['order']
 else:
  order=random.SystemRandom().choice([[1,0,2],[1,2,0],[2,0,1],[0,2,1],[2,1,0]])
  put('blind-key',dict(order=order,answer={x:names[i] for x,i in zip('ABC',order)}))
 def crop(img):return img.crop((20,40,1280,1300))
 def ui(img):return img.crop((182,80,1012,1290))
 plate('01-blind','盲评    /    服装层级','请按你感受到的职业位阶从低到高排列，记录第一眼依据。',[(x,crop(new[i])) for x,i in zip('ABC',order)],3,480,480)
 common='FH13   ·   F02   ·   同一肤色与发色   /   仅服装主图不同'
 plate('02-study','三阶对照    /    原版与候选',common,[(names[i]+'   /   '+label,crop(a)) for label,ims in [('CP017',old),('候选回读',new)] for i,a in enumerate(ims)],3,490,490)
 plate('03-saint','圣者    /    装饰密度','左侧为本地试稿合成，右侧为推荐方案的实际包内回读。',[(label,img.crop((45,375,970,1300))) for label,img in [('A   典雅',alt),('B   盛典',new[2])]],2,615,615)
 plate('04-ui','界面近似    /    候选回读','沿用 044 的裁框，337 × 491。界面可能裁去部分杖头，须另看全图。',[(names[i],ui(a)) for i,a in enumerate(new)],3,337,491)
 plate('05-small','缩小观察','原生像素查看，每格 169 × 246。',[(names[i],ui(a)) for i,a in enumerate(new)],3,169,246)
 cells=[]
 for h,face,sk,col in [(13,2,0,(119,69,57)),(27,9,1,(223,217,245)),(36,7,0,(71,54,91))]:
  for i in range(3):
   im=dress(i,h=h,face=face,sk=sk,hair=col)
   cells.append((f'FH{h}   F{face:02}   /   '+names[i],im.crop((140,201,1020,1081))))
 plate('06-fit','接合观察    /    候选回读','短发、深肤色蓬发、深色长辫。检查下颌、衣领、远肩、手指和发尾遮挡。',cells,3,371,371)
 boxes=[(521,99,1191,769),(279,607,949,1277),(118,617,788,1287)]
 cells=[(names[i]+'   /   '+label,a.crop(boxes[i])) for label,ims in [('CP017',old),('候选回读',new)] for i,a in enumerate(ims)]
 plate('07-detail','局部    /    统一倍率','牧师杖首与握点、主教肩片与链扣、圣者领饰与袖口。',cells,3,521,521)
 put('review',dict(appearance=seq(0),primary='FH13 F02',art='PENDING_HUMAN',runtime='RUNTIME_NOT_TESTED',offline='OFFLINE_VERIFIED',localDesigns=4,reworkPasses=1,Gemini=0,USD=0,files=inputHashes(review.glob('*.png'))))
 mark('D',[reports/x for x in ['audit.json','review.json','blind-key.json']]+list(review.glob('*.png'))+[Path('scripts/task073.py')],'Human blind review; no deployment')
if __name__=='__main__':
 if sys.argv[1]=='D':audit();plates()
 if sys.argv[1]=='plates':plates()
