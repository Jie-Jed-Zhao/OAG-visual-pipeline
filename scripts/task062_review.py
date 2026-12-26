from task062_audit import *
from task061_review import cell
P=work/'review';P.mkdir(exist_ok=True)
q=src('061_review');exec(q[q.index('def page('):q.index('def binary(')].replace('061    /','062    /'))
new=set(n for n,s,v in a['mapping'].values())
light=sorted(a['lights']);tags={'K':dark,'W':white,'S':silver,'B':brown,'R':red}
chosen={n:j[0] for n,j in sel.items()};primary=list(sel)
def pic(n,c='W',job='',face=7,frame=box):
 render([],tags[c],int(c=='S'))
 return portrait(n,tags[c],face,0,job).crop(frame)
def make():
 assert read(work/'audit.json')['candidate']==candidate
 init(pkg)
 controls=['FH06','MH19','MH37','MH46']
 oldpics={}
 for n in new|set(controls):
  for c in set(('W','K','S','B','R') if n in sel else ('K','S','R')):oldpics[n,c]=pic(n,c)
 init(target)
 def pair(n,c,roi=None):
  left=oldpics[n,c];right=pic(n,c)
  return [(n+'    '+label,im.crop(roi) if roi else im) for label,im in [('059',left),('062',right)]]
 def seq1(n,c):return [(n+'    061 '+chosen[n],cell(n,chosen[n],tags[c])),(n+'    062',pic(n,c))]
 page('01','五款结构   /   059 与 062','上排为父包，下排为回读结果。FH36 已修正下颌负形，FH32 采用 B。',[(n+'   '+str(j),im) for j in [59,62] for n in primary for im in [oldpics[n,'B'] if j==59 else pic(n,'B')]],5,262)
 page('02','人工选稿与回读   /   冷白','左列与第三列为 061 实验预览。相邻右图为 062 包回读。末组专看 FH36 右侧。',sum([seq1(n,'W') for n in primary],[])+[(s,im.crop((330,355,600,625))) for s,im in seq1('FH36','W')],4,316)
 cells=[]
 for c in 'WKBS':
  pair0=[('061 D',cell('FH36','D',tags[c],int(c=='S'))),('062',pic('FH36',c))]
  cells.extend(pair0+[(s+'    局部',im.crop((322,364,608,650))) for s,im in pair0])
 page('03','FH36   /   远侧下颌与辫子','左两列为 204 px 常规大小，右两列为局部放大。每组先看 061 预览，再看 062 回读。',cells,4,204)
 roi=(171,188,425,442)
 page('04','接合   /   前后对照','每行左半为深发浅肤，右半为银发深肤。MH06 只补耳侧，MH39 调整中层，FH13 沿用一次补缝。',sum([pair(n,c,roi) for n in joins for c in 'KS'],[]),4,245)
 for i in range(2):
  cases=light[i*14:(i+1)*14]
  cells=[]
  for n in cases:
   for j,(s,im) in enumerate(pair(n,'K',(84,50,634,600))):cells.append((s+('   '+a['lights'][n] if j else ''),im))
  page('05'+'ab'[i],'独立高光   /   深发','每两列一组，左为 059，右为 062。E 为渐弱分段，C 为柔化短反光。',cells,6,205)
 page('05c','彩色反光   /   062','朱红发色，逐款检查 26 个修改的独立反光层。',[(n+'   '+a['lights'][n],pic(n,'R')) for n in light],7,178)
 page('06','发色与体积   /   062','冷白、棕色、深发、银发深肤。FH32 采用 061 B。',[(n,pic(n,c)) for c in 'WBKS' for n in primary],5,228)
 for i,g in enumerate('MF'):
  cases=sorted(n for n in inventory if n[0]==g)
  page('07'+'ab'[i],('男发' if i==0 else '女发')+'全览   /   '+str(len(cases)),'＋ 表示本批修改，含仅改高光的款式。固定表情与光照。',[(n+('   ＋' if n in new else ''),pic(n,'B')) for n in cases],6,200)
 cells=[]
 for n in ['FH36','MH19','FH13','FH30','FH32','MH39']:
  for j in range(2):
   job=(['Rogue','Mage'] if n[0]=='F' else ['Shield','Archer'])[j]
   c=['W','K'][j]
   cells.append((n+'    '+job+'   F0'+str(7-5*j),pic(n,c,job,7-5*j,(57,28,1197,1168))))
 page('08','装备与长发续接   /   062','同款成对阅读，交替脸型和装备。扩大取景检查原裁区外的头发、肩甲与围巾。',cells,4,325)
 page('09','观察项   /   059 与 062','FH06 仅改反光，MH19 保留额边分离，MH37 与 MH46 为未修改对照。',sum([pair(n,'K',(165,141,555,531)) for n in controls],[]),4,277)
 results={}
 for n in primary:
  v=pic(n);ref0=cell(n,chosen[n]);err=ImageChops.difference(v,ref0)
  results[n]=dict(selected=chosen[n],mae=ImageStat.Stat(err).mean)
  if n=='FH32':results[n]['versusD']=ImageStat.Stat(ImageChops.difference(v,cell(n,'D'))).mean
  if n=='FH36':
   r1=read(logdir/'jaw.json')['roi']
   results[n]['openPixels']=[sum(alpha(im.crop(r1)).histogram()[:128]) for im in [ref0,v]]
 print(results)
 paths=sorted(P.glob('*.png'))
 put(logdir/'review.json',dict(candidate=candidate,results=results,changed=sorted(new),files=hashes(paths)))
 mark('plates rendered',paths+[logdir/'review.json'],'finish.py')
if __name__=='__main__':make()
