from task050_base import *
out=root/'artifacts/task051';rep=root/'reports/task051'
baseline=read('reports/task050/summary.json');pkg=root/'artifacts/task050/package'
core=[1,4,7,9,11,14];conds='A0 A1 B0 B1 C0 C1'.split()
head=rows['S2:11439'];base,shadow,ink=head['F'][:3]
def note(text,action):
 with (out/'resume.md').open('a',encoding='utf8') as h:h.write(f'\n## {now()}\n{text}\nGemini $0，待结算和未知请求 0。下一步 {action}\n')
def save(im,path):
 if path.exists():
  assert Image.open(path).convert(im.mode).tobytes()==im.tobytes(),path
 else:im.save(path)
def verifyall():
 h=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
 assert h==baseline['head']=='c72c136809cefcd3947ee0e6ba6d3e817eba803f'
 d=baseline['candidate']
 assert baseline['selected']=='r1' and len(d)==5 and baseline['parent']==P
 assert d['sharedassets2.assets']=='1a0165be59b0fa509d78297613ac38db0342fca24602b45c3735fdcedae7d744'
 assert d['sharedassets2.assets.resS']=='d645bc9048efc3619a97ce922fee8525fcd8724281ccc2f9250e136f9e76ada7'
 for p,t in [(pkg,d),(parent,P),(game,freeze['originalSHA256'])]:verify(p,t)
 return dict(head=h,CP015=P,r1=d,A=freeze['originalSHA256'],time=now())
def extent(im,box):
 z=alpha(im.crop(box)).point(lambda x:255 if x>=128 else 0).getbbox()
 return [a+box[j%2] for j,a in enumerate(z)] if z else None
if __name__=='__main__':
 if not (out/'before.json').exists():dump(out/'before.json',verifyall())
 note('VERIFIED before.json，CP015、050 r1、安装 A 各 5/5。IN PROGRESS 共享头调查，0/36。','运行 scripts/task051_base.py 完成探针')
 load(pkg);style(-1)
 print(head,colors,flush=True)
 info={}
 for k in [base,shadow,ink]:
  a,s,m=get(k);r=records[k];tex=o(k[:3]+str(r['texture'])).read()
  info[k]=dict(record=r,size=a.size,pivot=[s.m_Pivot.x,s.m_Pivot.y],ppu=s.m_PixelsToUnits,texture=[tex.m_Width,tex.m_Height,tex.m_MipCount],nose=extent(a,(600,548,680,603)))
  print(k,info[k])
 cells=[(k,cached(k).crop((594,540,686,612)),'#bb9390') for k in [shadow,ink]]
 cells.append(('FF04',still('Rogue',3,4,0).crop((594,540,686,612)),'#334256'))
 grid(cells,368,288,3,out/'layers.png')
 grid([(p.name,Image.open(p),'#334256') for p in [root/'artifacts/task040/noseF.png',*(pkg.parent/'review'/n for n in ['A.png','BF.png','E.png'])]],465,345,2,out/'prior.png')
 marks={}
 for i in core:
  k=ids('F','F',i)
  marks[i]=[extent(cached(k[1]),box) for box in [(460,440,630,570),(630,440,750,570)]]+[extent(cached(k[3]),(505,580,706,650))]
 print(marks)
 assert all(shadow in dict(parts('F',3,i)) and ink in dict(parts('F',3,i)) for i in range(1,15))
 dump(out/'head.json',dict(head=head,info=info,landmarks=marks,colors=colors,assembly=parts('F',3,4),slots={i:ids('F','F',i) for i in range(1,15)}))
 note('COMPLETE head.json、layers.png、prior.png，0/36。','检查图层后编写位移试验')
