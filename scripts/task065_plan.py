from task065_art import *
def art(k):return Image.open(work/idfile(k)).convert('RGBA')
def sha(v):return hashlib.sha256(v).hexdigest()
def props(k):
 im,sp,mesh=get(k)
 return [pixels[k],sha(alpha(im).tobytes())]
def plan():
 load6(pkg);m=read(logdir/'map.json')
 assert json.loads(json.dumps(graph()))=={k:m[k] for k in ['inventory','refs']}
 groups={'S2:101':[]};mapping={};before={};slots={};rgb=[];fit={}
 for i in nums:
  rec=m['inventory'][mb(i)]
  assert rec['trees']==[rec['root']] and rec['uses']==[rec['row']] and rec['tintRef']
  for tag in ['static','battle']:
   k=rec[tag];g=before[k]=geo(k);groups['S2:101'].append(k);mapping[k]=[mb(i),tag]
   assert g['texture']==101 and g['atlas']==7012 and [h[0] for h in m['refs'][k[3:]] if h[1]!='SpriteAtlas']==[rec['row' if tag=='static' else 'renderer']]
   im=art(k);assert im.size==get(k)[0].size
   if tag=='battle':
    rgb.append(k);assert alpha(im).tobytes()==alpha(get(k)[0]).tobytes();continue
   x,y,X,Y=g['rect'];tx,ty=g['translation'];dx,dy=offset.get(i,(0,0));l=x-tx+dx;b=y-ty+dy
   L,T,U,V=ImageOps.flip(alpha(im)).getbbox()
   assert l<=L<U<=l+X-x and b<=T<V<=b+Y-y,(i,l,b,L,T,U,V)
   leak=ImageChops.subtract(alpha(im),meshmask(k))
   fit[k]=dict(outside=sum(leak.histogram()[1:]),strong=sum(leak.histogram()[128:]),offset=[dx,dy],gapsBefore=gaps(i,get(k)[0]))
   if leak.getbbox() or dx or dy:slots[k]=dict(rect=g['rect'],origin=[l,b])
   print(k,fit[k]['outside'],len(fit[k]['gapsBefore']))
 entries=scan(groups);controls={};base=read(old/'audit.json')['fingerprints']
 for k in mapping:
  assert sum(e['users']==[k] for e in entries['S2:101'])==1
  assert all(not overlap(before[k]['rect'],e['rect']) for e in entries['S2:101'] if k not in e['users'])
 for e in entries['S2:101']:
  for k in e['users']:
   controls[k]=props(k)
   if k in base:assert controls[k]==base[k]
 print(len(controls),len(set(controls)-base.keys()),slots.keys())
 put(logdir/'fit.json',dict(fit=fit,controls=controls,guides=guides))
 put(work/'allow.json',dict(parent=F,mapping=mapping,groups=groups,before=before,entries=entries,slots=slots,meta=[*slots,'S2:7012'],rgb=rgb,levels=list(range(5)),design={k:digest(work/idfile(k)) for k in mapping},map=digest(logdir/'map.json'),fit=digest(logdir/'fit.json'),colorCorrection=digest(here/'task058_color.py')))
 mark('frozen',[logdir/'fit.json',work/'allow.json'],'build.py')
if __name__=='__main__':plan()
