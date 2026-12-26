from task058_base import *
moves={'S2:1364':(4,576),'S2:1306':(720,464),'S2:1486':(672,864)}
def scan(used):
 result={k:{} for k in used}
 for idx in ['S1','S2']:
  atlas={}
  for pid,obj in files[idx].objects.items():
   if obj.type.name!='SpriteAtlas':continue
   entries0=dict(obj.read().m_RenderDataMap);atlas[pid]=entries0
   for key,rd in entries0.items():
    t=idx+':'+str(rd.texture.m_PathID)
    if t in used and not rd.texture.m_FileID:result[t][str(key)]=dict(atlas=pid,rect=rr(rd.textureRect),users=[])
  for pid,obj in files[idx].objects.items():
   if obj.type.name!='Sprite':continue
   s=obj.read();rd=s.m_RD
   if s.m_SpriteAtlas:
    if s.m_SpriteAtlas.m_FileID:continue
    rd=atlas[s.m_SpriteAtlas.m_PathID][s.m_RenderDataKey]
   t=idx+':'+str(rd.texture.m_PathID)
   if t not in used or rd.texture.m_FileID:continue
   k=idx+':'+str(pid)
   info=result[t].setdefault(str(s.m_RenderDataKey) if s.m_SpriteAtlas else k,dict(atlas=0,rect=rr(rd.textureRect),users=[]))
   assert info['rect']==rr(rd.textureRect)
   info['users'].append(k)
 return {t:list(data.values()) for t,data in result.items()}
def art(k):return Image.open(out/idfile(k)).convert('RGBA')
def overlap(a,b,p=0):
 return a[0]<b[2]+p and b[0]<a[2]+p and b[1]<a[3]+p and a[1]<b[3]+p
if __name__=='__main__':
 base=read(rep/'baseline.json')
 prior055=read(prior/'allow.json')
 # Reconstruct uncompressed 055 guide result before applying the selected factor once.
 targets={};rgb=[];mapping={}
 init(cp)
 for n,c in choice.items():
  ks,paths=spec(n)
  for j,k in enumerate(filter(None,ks)):
   if n=='MH04' or n=='MH03' and j>=2:
    srcfile=study57/'layers'/f'{n}-{c}-{j}.png'
    assert digest(srcfile)==base['approved'][srcfile.relative_to(root).as_posix()]
    im=Image.open(srcfile).resize((1024,1024),Image.Resampling.LANCZOS)
   elif j in (1,3):
    back=int(j==3);source=get(k)[0]
    a=draw(source,paths[back],back,'A',[])
    assert digest(prior/idfile(k))==prior055['design'][k] and Image.open(prior/idfile(k)).tobytes()==a.tobytes()
    im=Image.blend(draw(source,[],back,'A',[]),a,.4)
    if k=='S1:2287':im=ImageChops.offset(im,0,-8)
    rgb.append(k)
   else:continue
   targets[k]=im;mapping[k]=n
   storepng(out/idfile(k),im)
  log(n+' PRODUCED 原生画稿。')
 init()
 before={k:geo(k) for k in targets}
 for k in rgb:assert alpha(targets[k]).tobytes()==alpha(get(k)[0]).tobytes()
 groups=collections.defaultdict(list)
 for k,g in before.items():groups[k[:3]+str(g['texture'])].append(k)
 entries0=scan(groups);slots={}
 for t,items in entries0.items():
  print(t,len(items),[(x['users'],x['rect']) for x in items])
  for k in groups[t]:
   assert sum(x['users']==[k] for x in items)==1
   if k not in moves:continue
   x,y=moves[k];l,u,r,b=targets[k].getbbox()
   w=(r-l+19)//4*4;h=(b-u+19)//4*4
   rect0=[x,y,x+w,y+h]
   assert x+w<=1024 and y+h<=1024
   for item in items:
    if not set(item['users'])&moves.keys():assert not overlap(rect0,item['rect'],14),(k,item)
   assert all(not overlap(rect0,v['rect'],32) for v in slots.values())
   slots[k]=dict(rect=rect0,origin=[l-8,1024-b-8])
 inv55=read('reports/task055/map.json')['inventory']
 for k,n in mapping.items():assert [s for s,v in inv55.items() if k in v['static']]==[n[:2]+str(int(n[2:]))]
 bind(out/'allow.json',dict(parent=D,source=digest(rep/'baseline.json'),mapping=mapping,design={k:digest(out/idfile(k)) for k in targets},rgb=rgb,groups=groups,before=before,entries=entries0,slots=slots,meta=[*moves,'S2:7042'],levels=[0,1,2,3,4]))
 print(slots);log('白名单 allow.json 已核，下一步 build。')

