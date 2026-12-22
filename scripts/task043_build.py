"""Run 'study' before building a fresh candidate."""
import task043_render as r
from task043_art import plate,combat
import sys
def make():
 targets={'R:3120':plate(get('R:3120')[0])}
 for v in ab['parts']['body']:
  im=get(v)[0]
  if im.getbbox():targets[v]=combat(v,im)
 return targets
def study():
 preview('draft',targets)
 sheet=Image.new('RGB',(1000,800),'#404960')
 for i,v in enumerate([2389,2376,1884,1946,2379,1505]):
  k='R:'+str(v);im=targets[k];x,y=[(0,0),(260,0),(620,0),(0,420),(340,420),(710,420)][i]
  sheet.paste(im,(x,y),im);print(k,im.size,im.getbbox())
  d=ImageDraw.Draw(sheet)
  for j in range(0,im.width,25):d.text((x+j,y),str(j))
  for j in range(25,im.height,25):d.text((x,y+j),str(j))
 sheet.save(out/'coords.png')
def safe(im):return channel(im).point(lambda v:255 if v>=128 else 0)
def build():
 global out,report
 assert snapshot()==read(out/'start.json')
 out=out/sys.argv[2];out.mkdir()
 report={'targets':list(targets),'files':{}}
 q=src('026')
 codec=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
 codec=codec.replace("for a in ('R','S2'):","for a in ('R',):").replace('min(t.m_MipCount,3)','min(t.m_MipCount,5)')
 exec(codec,globals())
 q=src('029');exec(q[q.index('def sha('):q.index('def rect(')],globals())
 report['stats']=stats
 blob=bytearray(streams['R'].read_bytes());patches=[]
 for (a,tid),ks in groups.items():
  assert a=='R';encode(a,tid,ks,blob,patches)
 del blob
 commit_copy(streams['R'],[(off,new) for off,old,new in patches])
 for n,h in proof['jointSHA256'].items():
  if n not in report['files']:
   shutil.copyfile(cp/n,package/n);report['files'][n]=dict(before=h,candidate=h,restored=h)
 verify(package,{n:v['candidate'] for n,v in report['files'].items()})
 dump(out/'build.json',report)
if __name__=='__main__':
 r.init('r1')
 from task043_render import *
 use(cp);targets=make()
 if sys.argv[1]=='study':study()
 elif sys.argv[1]=='build' and re.fullmatch('v[0-9]+',sys.argv[2]):build()
