"""Only writes artifacts/task032. Parent and undo target are CP011."""
from task032_base import *
import task032_cloth as cloth
verify(cp,parent['jointSHA256']);use(cp)
def safe(im):return alpha(im).point(lambda v:255 if v>=128 else 0)
def fit(k):return Image.open(out/('fit-'+idfile(k))).convert('RGBA')
targets={}
for k in ('R:2870','R:3319'):
 assert get(k)[0].size==fit(k).size
 targets[k]=fit(k)
skinparts={fbody['renderers'][k] for k in manager['base']+manager['shade']}
for k in sorted(set(fbody['parts']['body'])-skinparts):
 assert k.startswith('R:')
 targets[k]=cloth.palette(get(k)[0])
for k in ('S2:2344','S2:2406'):
 im=get(k)[0]
 targets[k]=cloth.finish(ImageOps.colorize(im.convert('L'),'#201731','#fffdf7','#958fab',midpoint=148),im)
cp26=(here/'task026.py').read_text('utf-8-sig')
exec(cp26[cp26.index('groups=collections.defaultdict(list)'):cp26.index("for a in ('R','S2'):\n blob=")])
additions={}
report={'files':{},'slots':{},'atlas':{},'targets':list(targets),'stats':stats}
for a in ['R','S2']:
 blob=bytearray(streams[a].read_bytes());patches=[];additions[a]=[]
 for (idx,tid),ks in groups.items():
  if idx!=a:continue
  encode(a,tid,ks,blob,patches)
  st=o(f'{a}:{tid}').read().m_StreamData
  additions[a].append((st.offset,bytes(blob[st.offset:st.offset+st.size])))
 del blob
positions={'S1:2385':(16,16),'S1:2101':(360,16),'S1:2303':(16,400),'S1:2307':(8,16),'S1:2500':(326,626),'S1:1719':(650,624),'S1:2185':(330,968),'S2:1312':(16,216),'S2:1440':(16,296),'S2:2193':(16,16),'S2:2098':(16,384)}
keys=list(positions);slots=list(positions.values())
targets={k:fit(k) for k in keys};oldmasks={k:mask(k) for k in keys}
q=(here/'task029.py').read_text('utf-8-sig')
codec=q[q.index('def sha('):q.index('# Only CP009')].replace('path=game/','path=cp/').replace('streams_delta=[]','streams_delta=list(additions.get(a,[]))')
codec=codec.replace('canvas.paste(filled,(x,y))','margin=(x-2,y-2,x+ww+2,y+hh+2);canvas.paste((0,0,0,0),margin);active.paste(255,margin);canvas.paste(filled,(x,y))')
codec=codec.replace('s.m_PixelsToUnits==100','abs(n/s.m_PixelsToUnits-13)<.001').replace('n/2)/100','n/2)/s.m_PixelsToUnits')
exec(codec)
for a in ['S1','S2']:build(a)
commit_copy(cp/orig['R'].name,additions['R'])
assert {k:v['before'] for k,v in report['files'].items()}==parent['jointSHA256']
(out/'build.json').write_text(json.dumps(report,indent=2))
