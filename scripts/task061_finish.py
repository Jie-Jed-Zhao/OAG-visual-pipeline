from task061_review import *
from PIL import ImageOps
check()
def holes(im):
 a=ImageOps.expand(binary(alpha(im)),1);ImageDraw.floodfill(a,(0,0),128)
 return a.histogram()[0]
q=read(R/'checks.json')
for s in 'FRSH':assert state('FH13','B')[s].tobytes()==Image.open(out/'design'/('FH13_comboE_'+s+'.png')).tobytes()
for n in N:
 for j in 'CD':
  v=q[n][j]
  assert not any([v['extraSkin'],v['eyesChanged'],v['glowBeyond2'],*(x['out'] for x in v['slots'].values())])
hs={n:{j:holes(cell(n,j)) for j in 'ABCD'} for n in N}
print(hs)
files=[*R.glob('*.json'),*P.glob('*.png'),*(root/'scripts').glob('task061_*.py'),root/'docs/task061.md']
files=[p for p in files if p.name!='summary.json']
assert len(list(P.glob('*.png')))==7
z=dict(task='061',status='offline previews complete, Human selection pending',official='CP016',acceptedParent='058 r3',candidate=F,priorHuman='060 highlight and attachment direction accepted, FH13 combined marginal, mass unresolved, parameters not individually approved',accepted061=False,productionVerified=False,packageBuilt=False,externalCostUSD=0,quota=None,review=[f'artifacts/task061/review/{i:02d}.png' for i in [6,2,3,4,5,1,7]],controls=dict(A='059',B='060 recommended structures, FH13 comboE pixel-identical, E for 3 primaries, C light FH30, original muted FH32',C='local crown and perspective',D='redrawn flow and contour'),recommendation=dict(zip(N,['D bob','D gathered','D tension, compare B fan','D jaw release','B flare'])),findings='Flow and enclosed volume supported, incorrect base skull unproven. See docs/task061.md',checks='720px F07. C,D vs B zero added exposed head and eye ROI front alpha changes at 128. No projected slot overflow at 24 or glow beyond 2px. Tight mesh, native lower portions, BC3 and mip levels untested.',transparentEnclosedPixels128=hs,outputs=hashes(files),resume='From root run .venv/Scripts/python.exe -B scripts/task061_draw.py check. Read docs/task061.md. No further work authorized.')
put(R/'summary.json',z);verify(root,z['outputs']);print('verified',len(z['outputs']))
