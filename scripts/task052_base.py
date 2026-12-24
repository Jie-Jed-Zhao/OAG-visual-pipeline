from task051_design import *
prior=out;out=root/'artifacts/task052';rep=root/'reports/task052'
work52=out;dest=out/'package';T=baseline['candidate'];keys52=[shadow,ink]
exp=read('reports/task051/experiment.json');study51=read('reports/task051/summary.json')
tones={'Light':(normal['base'],normal['shade']),'Medium':((211,166,138,255),(178,119,106,255)),'Dark':((170,111,84,255),(117,69,62,255))}
def log(msg,nxt):
 with (work52/'resume.md').open('a',encoding='utf8') as h:h.write(f'\n## {now()}\n{msg}\nGemini 0，未决 0。下一步 {nxt}\n')
def record(p,d):
 if not p.exists():dump(p,d)
 assert read(p)==json.loads(json.dumps(d))
def history():
 a=verifyall()
 for table in [baseline['bound'],study51['bound'],study51['images'],exp['tiles']]:
  for k,h in table.items():assert digest(root/k)==h,k
 assert a['r1']==study51['baseline']['r1']
 return a
def corrected():return [Image.open(work52/idfile(k)).convert('RGBA') for k in keys52]
def tone(n):colors.update(base=tones[n][0],shade=tones[n][1])
def plate(n,cells,w,h,cols):
 p=out/'review';p.mkdir(exist_ok=True)
 q=out/('draft-'+n+'.png');grid(cells,w,h,cols,q)
 im=Image.open(q);save(im,p/(n+'.png'));im.thumbnail((1050,1040));save(im,out/(n+'.png'))
def full(i,n,p=None):
 style(-1);tone(n)
 im=Image.new('RGBA',(1300,1300))
 for k,c in parts('F',3,i):
  if not k:continue
  t=cached(k)
  if p and k in keys52:
   t=t.copy();t.paste(p[keys52.index(k)],roi)
  im.alpha_composite(tint(t,c))
 return im
if __name__=='__main__':
 if not (out/'before.json').exists():dump(out/'before.json',history())
 log('VERIFIED before.json，安装 A、CP015 和 050 r1 各 5/5，实验绑定通过。IN PROGRESS C1 原稿核对。','scripts/task052_base.py')
 load(pkg)
 assert head['F']==['S1:2385','S1:2101','S1:2303'] and not set(head['M'])&set(head['F'])
 assert exp['P1']==[638,575] and exp['shift']==list(dxy) and exp['roi']==list(roi)
 for i in range(1,15):
  seq=dict(parts('F',3,i));assert seq[shadow]=='shade' and seq[ink] is None and seq[base]=='base'
  assert ids('F','F',i)==exp['head']['slots'][str(i)]
  if i>12:assert ids('M','F',i)==ids('F','F',i)
 for k in head['F']:
  a,s,m=get(k);assert a.size==(1300,1300) and s.m_PixelsToUnits==100 and s.m_Pivot.x==s.m_Pivot.y==.5
  assert json.loads(json.dumps(records[k]))==exp['head']['info'][k]['record']
 for a,b in zip(pair('C1'),shift(design('C'),*dxy)):assert a.tobytes()==b.tobytes()
 q=src('051_design');stroke,=[x for x in q.splitlines() if 'draw(ln,(255,246,232,175)' in x]
 exec(q[q.index('def design'):q.index('def pair')].replace(stroke,'').replace('def design','def clean'))
 cleanpair=shift(clean('C'),*dxy)
 assert cleanpair[0].tobytes()==pair('C1')[0].tobytes()
 delta=ImageChops.difference(pair('C1')[1],cleanpair[1]).getbbox(alpha_only=False)
 print(delta,flush=True)
 for k,a in zip(keys52,cleanpair):save(a,out/idfile(k))
 record(out/'source.json',dict(removed=stroke,roi=roi,anchor=exp['P1'],deltaLocal=delta,head=head,tones=tones,inputs={k:v for k,v in exp['tiles'].items() if 'C1-' in k},tiles={k:digest(out/idfile(k)) for k in keys52}))
 log('VERIFIED C1 两层逐字节复现。仅删除固定轮廓高光笔触，原阴影一致。source.json 和 S1_*.png。','检查 trial2.png，未生成时 scripts/task052_base.py')
 cells=[]
 for i in [1,10,14]:
  pass
  for n in tones:
   tone(n)
   for label,tiles0 in [('051 C1',pair('C1')),('No glint',cleanpair)]:
    cells.append((f'FF{i:02} {n} {label}',full(i,n,tiles0).crop((555,491,699,635)),'#48596b'))
 grid(cells,171,171,6,out/'trial2.png')
 log('COMPLETE 三肤色 × FF01/10/14 原 C1 与无高光试稿。尚未构建。','目检 trial2.png 后 scripts/task052_build.py')

if '--r2' in sys.argv:
 out=work52/'r2';dest=out/'package'
