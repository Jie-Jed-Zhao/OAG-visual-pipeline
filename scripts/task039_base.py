"""Offline only. Resolve original S1/S2 from backups, R metadata from unchanged companion."""
import sys,types
from pathlib import Path
import task024_save as sv
def source(n):return Path('scripts/task'+n+'.py').read_text('utf-8-sig')
van=sv.root/'artifacts/task029/installation/original'
def loadfiles():
 import UnityPy,hashlib
 files={}
 for a,n in zip(('R','S1','S2'),('resources.assets','sharedassets1.assets','sharedassets2.assets')):
  raw=((sv.game if a=='R' else van)/n).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==sv.inv['hashes'][n]
  files[a]=UnityPy.load(raw).file
 return files
# Reuse the checked offline renderer without importing historical top-level writers.
s=source('032_base').split('if __name__==')[0].replace('artifacts/task032','artifacts/task039')
s=s.replace('exec(code)',"""code=code.replace('files=loadfiles()', 'files=original_files();game=van')
exec(code)""")
original_files=loadfiles
exec(s)
s=source('035_base')
exec(s[s.index('def ref'):s.index('if __name__',s.index('def ref'))])
s=source('035_fast')
exec(s[s.index('from functools'):s.index('def show')])
parentdir=out.parent/'task036'
parentpkg=parentdir/'package'
manifest=read(out.parent/'task037/installation/recovery.json')
meta=read(parentdir/'build.json')
assert {n:r['candidate'] for n,r in meta['files'].items()}==manifest['candidate']
package=out/'package'
def switch(p):
 use(p);layer.cache_clear();colored.cache_clear()
switch(parentpkg)
palette()
normal=colors.copy()
def style(n):
 colors.update(normal)
 if n==1:colors.update(hair=(0,255,0,255),eye=(255,0,0,255),base=(223,167,117,255),shade=(177,120,87,255))
 if n==2:colors.update(hair=(101,72,95,255),eye=(255,170,55,255),base=(214,154,116,255),shade=(174,112,88,255))
faceset=[('M',3),('M',5),('M',6),('F',2),('F',10)]
frozen=[('M',1),('M',2),('F',1),('F',6)]
def faceids(g,i):return ids(g,'F',i)
def beardid(i):return ids('M','B',i)[0]
def view(g,i,h=None,b=0,changes=None,box=(395,330,760,704)):
 im=Image.new('RGBA',(box[2]-box[0],box[3]-box[1]))
 for k,c in parts(g,h or (23 if g=='M' else 3),i,b):
  if not k:continue
  tile=changes[k] if changes and k in changes else layer(k)
  im.alpha_composite(tint(tile.crop(box),c))
 return im
def sheet(name,title,cols,items,w=315,h=314):
 bg=Image.new('RGB',(16+cols*(w+10),62+math.ceil(len(items)/cols)*(h+37)),'#111d30')
 d=ImageDraw.Draw(bg)
 d.text((13,10),title,font=ImageFont.load_default(size=24),fill='#ecf5ff')
 for j,(label,im) in enumerate(items):
  x=13+j%cols*(w+10);y=52+j//cols*(h+37)
  d.text((x,y),label,font=ImageFont.load_default(size=17),fill='#ffdb94')
  bg.paste(ImageOps.contain(flat(im),(w,h),Image.Resampling.LANCZOS),(x,y+26))
 bg.save(out/(name+'.png'))
if __name__=='__main__':
 print(out,normal)
 for k in [beardid(3),beardid(4),*rows['S2:11439']['M'][:3],*rows['S2:11439']['F']]:
  v,s,m=get(k);print(k,v.size,v.getbbox(),records[k]['atlas'])
 sheet('anatomy','Shared layers',3,[(k,layer(k).crop((470,430,745,690))) for g in 'MF' for k in rows['S2:11439'][g][:3]])
 print(meta['slots']['S2:1560'])
