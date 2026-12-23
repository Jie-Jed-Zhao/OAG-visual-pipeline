from task048_paint import *
final=out/'paint'
if __name__=='__main__':
 final.mkdir(exist_ok=True);load(parent);style(-1)
 art.pairs['F4']=[(223,227,34,15,18,3,1),(323,234,21,13,14,-2,1.2)]
 fn=src('048_art')
 exec(fn[fn.index('def expression('):fn.index("q=src('036_face')")].replace('1 if m else .9','.92 if m else .9').replace('(x,y),(x+31','(x-4,y+4),(x+31'),vars(art))
 changes={};cells=[]
 for n in names:
  for k in mapping[n]:
   if n in ('MF07','FF07','FF04'):continue
   changes[k]=Image.open(out/idfile(k)).convert('RGBA')
  if n in ('MF07','FF07','FF04'):changes.update(painted(n))
 for k,img in changes.items():
  dest=final/idfile(k)
  if not dest.exists():img.save(dest)
  else:assert not diff(img,Image.open(dest))
 for g,h,f,b in [('M',23,7,7),('M',23,7,8),('M',23,7,4),('F',3,4,0),('F',3,7,0),('M',5,9,8)]:
  cells.append((f'{g} F{f} B{b}',static(parts(g,h,f,b),changes).crop((436,398,752,714)),'#00ff70'))
 grid(cells,300,300,3,out/'refine.png')
 resume('七件精修','F04 双版冷淡，MF09 收口，F07 尖齿并微收男版右嘴角，两须保留近侧。paint/ 下 26 层，见 refine.png。','核对唇距后运行 scripts/task048_build.py')

