from task054_select import *
def minimal(i,c):
 return [[[0,0],[4,-2]],[G0[0],[-4,-1,0,0,-2]],[[0,0],[0,0,-2 if i==13 else -1]]]
def tiles54(i,c):
 return {k:op(f'{i}-{c}-'+idfile(k)[:-4]).resize((1300,1300),Image.Resampling.LANCZOS) for k in mapping['MF'+str(i)]}
if __name__=='__main__':
 load(pkg);look()
 for i in (13,14):
  look();study(i,'R',minimal)
  plate(out/f'local{i}.png',comparison(i,'AERX'),280,226,4)
  for g,h,b,job,s in [('M',23,1,'Shield',-1),('M',5,0,'Archer',1),('F',3,0,'Rogue',0)]:
   style(s)
   if s==-1:look()
   for c in 'AERX':
    z=compose(g,i,{} if c=='X' and g=='F' else tiles54(i,c),h,b,job)
    if c=='A':assert not diff(z,still(job,h,i,b))
    if c=='A' and s==-1:assert not diff(z,op(f'MF{i}-stubble'))
    save54(z,out/f'{job}{i}-{c}.png')
  note(f'{i} R 和常规装配 AERX 已完成，下一步核实图板。')
 plate(out/'history.png',[(str(p.parent.parent.name)+' '+p.name,Image.open(p)) for p in [root/'artifacts/task050/review'/f for f in ['BM.png','BF.png']]+[pkg.parent/'review'/f for f in ['B.png','E.png']]],420,276,2)
 note('history.png 历史审阅索引，下一步制作 review 图。')

