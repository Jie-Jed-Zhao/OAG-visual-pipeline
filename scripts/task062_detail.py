from task062_audit import *
import re
init(target)
expected={inventory[n]['row']:None for n,s,v in a['mapping'].values()}
hits=collections.defaultdict(list)
q=src('059_consumers')
exec(q[q.index('for index,f'):q.index('extra=')].replace('k in keys','k in expected'))
cl={s['identity']['path_id']:s['class_name'] for s in read('reports/task006/d8db201baf524edc8fec83ed2f5c16cd/monoscripts.json')}
indirect={}
for key,items in hits.items():
 for x,t,p in items:
  if t!='MonoBehaviour' or not p:continue
  ob=o(x);c=cl.get(ob.parse_monobehaviour_head().m_Script.m_PathID)
  if c not in ('Hair','HairDatabase'):indirect.setdefault(key,[]).append([x,c,ob.peek_name(),p])
print(indirect,flush=True)
def vis(m):return sum(m.histogram()[24:])
alignment={};refs={}
for n in a['lights']:
 d=keys(n);m0=Image.new('L',(720,720))
 for s in 'FRM':
  if d[s]:m0=ImageChops.lighter(m0,alpha(cached(d[s]).crop(box)))
 h=alpha(cached(d['H']).crop(box))
 def beyond(h0):return vis(ImageChops.subtract(h0,m0.filter(ImageFilter.MaxFilter(5))))
 alignment[n]=dict(pixels=vis(h),outside=beyond(h),peak=h.getextrema()[1])
 if n in ['FH17','MH14']:
  ref0=alpha(variant(n,light=a['lights'][n])['H'])
  refs[n]=dict(reference='060 '+a['lights'][n],mae=ImageStat.Stat(ImageChops.difference(h,ref0).crop(ref0.getbbox())).mean[0])
print('alignment',[(n,v) for n,v in alignment.items() if v['outside']],refs)
for n in joins:
 s='M' if n=='MH39' else 'F'
 ref0=alpha(Image.open(O/n/'DF.png') if n=='FH13' else correction(n))
 roi=[(x*2,y*2) for x,y in patches[n][0]]
 mask=Image.new('L',(720,720));ImageDraw.Draw(mask).polygon(roi,255)
 def test(img):return sum(ImageChops.multiply(mask,img).histogram()[128:])
 def calc(fn):return test(ImageChops.lighter(*[alpha(fn(s0)) for s0 in ['F','M']])) if n=='MH39' else test(alpha(fn('F')))
 refs[n]=dict(baseline=calc(lambda u:layers(n)[u][1]),reference=test(ImageChops.lighter(ref0,alpha(layers(n)['M'][1])) if n=='MH39' else ref0),actual=calc(lambda u:cached(keys(n)[u]).crop(box)))
print(refs)
put(logdir/'detail.json',dict(candidate=candidate,indirect=indirect,alignment=alignment,localChecks=refs))
mark('local checks',[logdir/'detail.json'],'finish.py')
