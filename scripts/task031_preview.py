"""Pre-deployment replay with live slot read-only and the reviewed package."""
from pathlib import Path
src=Path('scripts/task030.py').read_text('utf-8-sig').split('B,bl=battle(hair)')[0]
exec(src.replace('artifacts/task030','artifacts/task031'))
savepath=folder/'111.save'
savestart=digest(savepath)
current=dict(roster(files))[636]
assert current['recruited'] and all(current[k]==d[k] for k in ('Gender','Beard','Face','CharacterClass','weapon','FaceExtras'))
assert current['Hair']=='S2:7487' and current['SkinColor']=='MEDIUM_EASTERN'
package=root/'artifacts/task030/package'
audit=read('artifacts/task030/audit.json')['files']
for a,path in orig.items():
 streams[a]=package/path.name
 assert digest(streams[a])==audit[path.name]['package']
 if a!='R':
  q=streams[a].with_suffix('')
  assert digest(q)==audit[q.name]['package']
  files[a]=UnityPy.load(q.read_bytes()).file
textures.clear()
p,b=render(hair)
assert not diff(p[0],Image.open(cp/'portrait.png')) and not diff(b[0],Image.open(package.parent/'final.png'))
raw=o('R:18774').get_raw_data()
assert raw[6408:6422]==b'MEDIUM_EASTERN'
colors.update(base=rgb(struct.unpack_from('<4f',raw,6424)),shade=rgb(struct.unpack_from('<4f',raw,6440)),hair=rgb(current['HairColor']),eye=rgb(current['EyeColor']))
sheet=Image.new('RGB',(1240,1040),'#101a2d')
draw=ImageDraw.Draw(sheet)
for j,(title,pair) in enumerate([('01    Slot 111   /   Hair01',render(current['Hair'])),('02    Preview   /   Hair23 only',render(hair)),('03    Reference   /   Task030',(p,b))]):
 x=20+j*408
 draw.text((x,20),title,font=ImageFont.load_default(size=20),fill='#ffda91')
 for i,(im,_) in enumerate(pair):
  q=im.crop([(170,155,994,1205),(596,159,1520,1391)][i])
  q.thumbnail((388,459),Image.Resampling.LANCZOS)
  sheet.paste(flat(q),(x+(388-q.width)//2,64+i*469))
draw.text((20,1000),'Offline assembly from joint package. Same shield bearer, Face01, Beard01 and equipment. No game capture.',font=ImageFont.load_default(size=19),fill='#c3d8ee')
assert digest(savepath)==savestart
sheet.save(out/'field-guide.png')
print('Slot unchanged; static and battle references reproduced')
