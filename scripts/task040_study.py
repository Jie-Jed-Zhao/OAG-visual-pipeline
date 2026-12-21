"""Task040 in-memory trials from hashed Task039 resources."""
from pathlib import Path
def readsrc(n):return Path('scripts/task039_'+n+'.py').read_text('utf-8-sig')
exec(readsrc('base').split('\nif __name__')[0].replace('artifacts/task039','artifacts/task040'))
exec(readsrc('study').split('if __name__')[0].split('import *')[1])
prev=out.parent/'task039'
before=prev/'package'
hashes={n:v['candidate'] for n,v in read(prev/'build.json')['files'].items()}
verify(before,hashes);switch(before)
M=[1,2,3,5,6];F=[1,2,6,8,10]
head=(335,213,824,710)
face=(442,390,737,690)
def nose(g,mode):
 ch={}
 if mode=='A':return ch
 rect=(625,488,681,584) if g=='M' else (625,566,662,600)
 for k in rows['S2:11439'][g][1:3]:
  t=layer(k).copy()
  if mode=='B':move(t,rect,-7 if g=='M' else -5,0)
  elif mode=='C' and g=='M':
   # Reduce bridge length from above, keep the tip and underside in place.
   if k==rows['S2:11439'][g][2]:
    t.paste((0,0,0,0),(625,488,681,516))
    for y in range(516,548):
     move(t,(625,y,681,y+1),-round(10*(548-y)/32),0)
  ch[k]=t
 return ch
def grid(i):
 cells=[]
 for mode in 'ABC':
  ch=nose('M',mode)
  for j,b in enumerate([0,3,4],1):
   cells.append((mode+str(j)+f'    F{i:02}    B{b:02}',view('M',i,23,b,ch,head)))
 sheet('matrix'+str(i),'039   /   nose left 7   /   shorter inset bridge    -    layer trials',3,cells,415,422)
if __name__=='__main__':
 for i in (1,3):grid(i)
 for g,ff in [('M',M),('F',F)]:
  sheet('nose'+g,g+'    A 039   /   B left   '+('/   C bridge only' if g=='M' else '')+'    -    layer trials',5,[(m+f'    F{i:02}',view(g,i,changes=nose(g,m),box=face)) for m in ('ABC' if g=='M' else 'AB') for i in ff],289,295)
 style(2)
 for b in (3,4):
  print(beardid(b),records[beardid(b)]['atlas'])
  sheet('fit'+str(b),f'B0{b}    /    offsets from 039    /    layer trials',4,[(f'F{i:02}    {x:+},{y:+}    {overlay(i,b,beard(b,x,y))}%',view('M',i,23,b,beard(b,x,y),face)) for x,y in [(0,0),(-5,0),(-3,3),(3,2)] for i in (1,3,5,6)],260,265)
