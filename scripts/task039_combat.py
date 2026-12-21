from task039_base import *
switch(package)
s=source('035_check')
exec(s[s.index('combos='):s.index('if __name__')].replace("roles=read(out/","roles=read(parentdir/"))
matches=[]
for j,c in enumerate(combos):
 config(j)
 for p in (['Idle','Attack','Hit','Casting1'] if j in (0,1,2,5,6,7) else ['Idle']):
  im,_=combat(*c,p)
  n=('unit' if p=='Idle' else p)+str(j)+'.png'
  assert not diff(im,Image.open(parentdir/n)),n
  matches.append(n)
print('matched',len(matches),flush=True)
cells=[]
for mode,folder in [('036',parentpkg),('039',package)]:
 switch(folder);style(1)
 for i in (1,5,3):
  im,_=combat('M',31,i,3)
  if mode=='036':im.save(out/f'Q036-{i}.png')
  else:assert not diff(im,Image.open(out/f'Q036-{i}.png'))
  cells.append((mode+'   F0'+str(i),im.crop(im.getbbox())))
sheet('combat','H31 B03    /    rest pose only    /    offline color approximation',3,cells,290,354)
(out/'combat.json').write_text(json.dumps(dict(matches=matches,H31B03=[1,5,3]),indent=2))
