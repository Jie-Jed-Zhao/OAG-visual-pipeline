from task054_base import *
load(pkg);m=read(rep/'mapping.json')
res={};capacity={}
for i in range(1,15):
 k=ref('F',i);raw=o(k).get_raw_data()
 p=28
 for _ in range(3):p+=4+(struct.unpack_from('<i',raw,p)[0]+3)//4*4
 a=p+16;fields={}
 for g in 'MF':
  size=struct.unpack_from('<i',raw,a)[0];assert size==5
  a+=4;v=[struct.unpack_from('<iq',raw,a+12*j) for j in range(size)]
  def prefix(idx):return "S2" if idx==0 else {"sharedassets1.assets":"S1","resources.assets":"R"}[Path(files["S2"].externals[idx-1].path).name]
  assert [f'{prefix(idx)}:{pid}' if pid else None for idx,pid in v]==rows[k][g]
  fields[g]=dict(start=a,values=v);a+=12*size
 assert len(raw)==a+4
 res[k]=dict(fields=fields,tail=raw[a:].hex(),length=len(raw),root=struct.unpack_from('<iq',raw,p))
 if i<13:continue
 ks=mapping['MF'+str(i)];aid=m['objects'][ks[0]]['record']['atlas'];at=m['atlases'][str(aid)]
 guards=[tuple(map(int,r[:4])) for r in at['rects']]
 def fit54(w,h,rects):
  return next(([x,y] for x in range(257-w) for y in range(257-h) if all(x+w<=u or y+h<=v or x>=u+l or y>=v+t for u,v,l,t in rects)),None)
 active=[];rest=[];info={}
 for key,rd in o('S2:'+str(aid)).read().m_RenderDataMap:
  k2=next('S2:'+str(pid) for pid in at['packed'] if o('S2:'+str(pid)).read().m_RenderDataKey==key)
  b=rd.textureRect;rect=tuple(map(int,[b.x,b.y,b.width,b.height]))
  (active if k2 in ks else rest).append(rect)
  info[k2]=[rect,o(k2).peek_name()]
 assert len(active)==3
 sizes={}
 for c in 'AERX':
  dims=[];valid=True
  for j in ks:
   x,y,r,b=Image.open(out/f'{i}-{c}-{idfile(j)}').getbbox()
   w,h=r-x+4,b-y+4;dims.append([w,h])
   u,v=info[j][0][:2]
   valid &= u+w<=256 and v+h<=256 and all(u+w<=a or v+h<=d or u>=a+l or v>=d+t for a,d,l,t in rest)
  placed=[(*info[j][0][:2],*s) for j,s in zip(ks,dims)]
  for u,v,w,h in placed:
   valid &= all(u+w<=a or v+h<=d or u>=a+l or v>=d+t for a,d,l,t in placed if (a,d)!=(u,v))
  sizes[c]=dict(padded=dims,currentAnchors=valid,extraBaseFit=fit54(*dims[-1],guards),extraBaseFitRotated=fit54(*dims[-1][::-1],guards))
 capacity[k]=dict(sprites=info,sizes=sizes,freeUpperBound=65536-sum(w*h for _,_,w,h in guards))
 print(k,info,sizes,flush=True)
put(rep/'routes.json',dict(rows=res,capacity=capacity))
note('routes.json 已核对 14 行男女引用、图集槽位与矩形容量。下一步复核装配证据及编写结论。')

