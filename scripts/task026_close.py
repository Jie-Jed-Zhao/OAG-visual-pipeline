"""Verify deployed and restored hashes, summarize user-provided local evidence."""
from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];out=root/'artifacts/task026';logs=out/'installation'
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def record(prefix):
 p,=logs.glob(prefix+'-*.json')
 return read(p)
a,b,c=map(record,['before','after-deploy','after-restore'])
v=read(out/'verification.json')['streams']
assert a['hashes']==c['hashes']==[v[k]['original'] for k in ('R','S2')]
assert b['hashes']==[v[k]['candidate'] for k in ('R','S2')]
game=Path(read(root/'reports/task020/deployment-proposal.json')['target']).parent
for i,n in enumerate(['resources.assets','sharedassets2.assets']):
 assert sha(game/n)==read(root/'reports/task023/inventory.json')['hashes'][n]
 assert sha(game/(n+'.resS'))==sha(logs/'original'/(n+'.resS'))==c['hashes'][i]
changed=[k for k in sorted(set(a['saves'])|set(c['saves'])) if a['saves'].get(k)!=c['saves'].get(k)]
frames=sorted((out/'field').glob('*.png'))
assert len(frames)==6
sheet=Image.new('RGB',(1590,1470),'#111d30')
d=ImageDraw.Draw(sheet)
def label(x,y,msg):d.text((x,y),msg,fill='#e6eff8',font=ImageFont.load_default(size=25))
label(22,15,'Task026   /   Field observations     +     original screenshots in field/')
for i,(p,title) in enumerate(zip(frames,['Saved look','Hair and eye color','Character panel','Alternate hair and skin','Second character','Third character'])):
 im=Image.open(p);im.thumbnail((745,391),Image.Resampling.LANCZOS)
 x=22+i%2*788;y=76+i//2*459
 label(x,y,p.stem[-6:]+'    /    '+title);sheet.paste(im,(x,y+41))
sheet.save(out/'field-review.png')
summary=dict(installedAndRestored=True,companionMatches=True,backupMatches=True,changed=changed,unchanged=sorted(set(a['saves'])-set(changed)),screenshots={p.name:sha(p) for p in frames})
(out/'closure.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
print(changed)
