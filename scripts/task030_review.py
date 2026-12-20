"""Review boards from cached reloads, no model calls and no game access."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
o=Path('artifacts/task030')
def pic(n):return Image.open(o/(n+'.png')).convert('RGBA')
def text(im,x,y,t,n=21,c='#edf1ff'):ImageDraw.Draw(im).text((x,y),t,font=ImageFont.load_default(size=n),fill=c)
def sheet(w,h,t,sub):
 im=Image.new('RGB',(w,h),'#101a2d')
 text(im,24,15,t,30);text(im,24,56,sub,18,'#bbcee7')
 return im
def panel(im,x,y,w,h,src,t,fill='#33445e'):
 text(im,x,y,t,19,'#ffda9a')
 tile=Image.new('RGB',(w,h),fill)
 z=min(w/src.width,h/src.height)
 src=src.resize((round(src.width*z),round(src.height*z)),Image.Resampling.LANCZOS)
 tile.paste(src,((w-src.width)//2,(h-src.height)//2),src)
 im.paste(tile,(x,y+32))
labels=['Original','CP009','Task030   /   disk reload']
idle=[pic(n).crop((596,159,1520,1391)) for n in ('original','cp009','final')]
im=sheet(1540,832,'Branock    /    Shield bearer','Idle mount, same bones, weapon and appearance parameters. Offline only.')
for i,src in enumerate(idle):panel(im,22+502*i,99,490,654,src,labels[i])
im.save(o/'lineup.png')
im=sheet(1312,862,'One character    /    two scales','Accepted static portrait and new battle idle. Both assembled from the same five-file package.')
panel(im,24,98,688,705,pic('../task029/final/portrait').crop((140,156,1180,1300)),'CP010   /   Task029 portrait')
panel(im,730,98,558,705,idle[-1],'Task030   /   battle')
im.save(o/'pairing.png')
im=sheet(1100,720,'Reading size    /    100%','Size estimates only. No game UI, camera sampling or effects. View at 100%.')
for i,src in enumerate(idle):
 x=30+265*i
 panel(im,x,95,240,320,src,labels[i])
 panel(im,x,468,120,160,src,'120 x 160','#554f45')
 panel(im,x+140,468,90,120,src,'90 x 120','#233b33')
panel(im,833,95,230,320,pic('../task029/final/portrait').crop((174,166,959,1359)),'Static')
panel(im,833,468,210,160,pic('finalIdle'),'Face detail')
im.save(o/'scale.png')
pose=['Idle','Attack','Hit','Casting1','Hostile_Casting']
im=sheet(1610,1640,'Five equipment poses    /    native mounts','Serialized default transforms with matching expressions. Not sampled animation frames. Same scale in all panels.')
for i,k in enumerate(pose):
 panel(im,20+(i%2)*794,88+(i//2)*510,775,460,pic('pose-'+k).crop((90,120,1960,1460)),k.replace('_',' '))
panel(im,814,1108,775,460,pic('final').crop((651,464,1480,955)),'Detail    /    grip and emblem')
im.save(o/'poses.png')
im=sheet(1590,1732,'Action comparison    /    offline assemblies','Rows use the same renderer IDs and sorting order across all three builds. No clip playback or skill effects.')
for i,k in enumerate(pose):
 for j,n in enumerate(['orig','prev','pose']):
  panel(im,20+524*j,90+326*i,500,283,pic(n+'-'+k).crop((90,120,1960,1460)),labels[j].split('   ')[0]+'   /   '+k)
im.save(o/'action-ab.png')
im=sheet(1540,1405,'Expression set    /    shared eyes','The first two rows show Face01. The last row uses Face02 with beard removed. Same head mount throughout.')
for j,(prefix,title) in enumerate([('cp','CP009'),('final','Task030'),('alt','Face02')]):
 for i,k in enumerate(['Idle','Attack','Hit','Chanting']):
  panel(im,20+i*380,90+j*435,366,368,pic(prefix+k),title+'   /   '+k)
im.save(o/'expressions.png')
im=sheet(1350,1060,'Component tests    /    offline reload','Hair and eye color, skin and shade, facial hair, hair slot and adjacent face preset.')
for i,(k,t) in enumerate([('default','Baseline'),('dark','Dark hair, blue iris, deep skin'),('red','Red iris, warm skin'),('nobeard','Beard off'),('hair01','Hair01, beard off'),('pair','Hair01, Face02, beard off')]):
 panel(im,20+i%3*443,96+i//3*474,423,424,pic(k),t)
im.save(o/'checks.png')
im=sheet(1500,1090,'Texture integration    /    before and after BC3','The shield, hairline and brows expose small-scale compression losses. Same crops throughout.')
for j,(k,t) in enumerate([('cp009','CP009'),('draft','Task030   /   pre-encode'),('final','Task030   /   disk reload')]):
 for i,(box,title) in enumerate([((831,185,1240,584),'head'),((1060,492,1500,1010),'shield')]):
  panel(im,20+j*493,90+i*478,470,436,pic(k).crop(box),t+'   /   '+title)
im.save(o/'detail.png')
