"""Executed after rollback test by task036_run audit."""
verify(prior35/'package',priorhash)
verify(cp,proof['jointSHA256'])
from task036_art import pairs
result['pairs']=pairs
result['staticMatches']=[]
result['changed']=[]
result['qMatches']=[]
result['eyeBoxes']={}
result['combatSprites']=len(data['dynamic'])
assert data['dynamic']==prev['dynamic']
checks=read(out/'check.json')
def rgba(n):return Image.open(n).convert('RGBA').tobytes()
for k in checks['static']:
 name='new'+k+'.png'
 result['changed' if rgba(out/name)!=rgba(prior35/name) else 'staticMatches'].append(k)
assert set(result['changed'])=={'MF3','MF5','MF6','FF2','FF10','FH4','FH32','MB4'}
for key in checks['q']:
 name=('unit'+key if key.isdigit() else key)+'.png'
 assert rgba(out/name)==rgba(prior35/name),name
 result['qMatches'].append(name)
palette()
def fingerprint(im):return hashlib.sha256(im.tobytes()).hexdigest()
for label,folder0 in [('035',prior35/'package'),('036',out/'package')]:
 use(folder0);layer.cache_clear();colored.cache_clear()
 back=alpha(get('S2:1783')[0]).crop((272,218,606,755))
 solid=back.point(lambda p:255 if p>=100 else 0)
 ImageDraw.floodfill(solid,(160,100),128)
 bits=[]
 while solid.histogram()[255]:
  x,y,w,h=solid.point(lambda p:255 if p==255 else 0).getbbox()
  point=next((i,y) for i in range(x,w) if solid.getpixel((i,y))==255)
  count=solid.histogram()[255]
  ImageDraw.floodfill(solid,point,0)
  bits.append(count-solid.histogram()[255])
 result['H04-'+label]=dict(maxDisconnected=max(bits,default=0),totalDisconnected=sum(bits),coverage=sum(back.histogram()[100:]))
 hashes={k:fingerprint(get(k)[0]) for k in checks['changed']}
 if label=='035':first=hashes
 else:
  changed=[k for k in first if hashes[k]!=first[k]]
  permitted={k for tag,i,ks in entries() if tag+str(i) in result['changed'] for k in ks if k}
  assert set(changed)<=permitted and not set(changed).intersection(data['dynamic'])
  result['spriteDelta']=changed
 for key in pairs:
  ks=ids(key[0],'F',int(key[1:]))
  for part,k in zip(('white','iris'),ks[1:3]):
   mask0=alpha(layer(k)).point(lambda a:255 if a>127 else 0)
   boxes=[]
   for left,right in [(460,630),(630,735)]:
    x,y,u,v=mask0.crop((left,450,right,580)).getbbox()
    boxes.append([x+left,y+450,u-x,v-y])
   result['eyeBoxes'][label+key+part]=boxes
 basecolors=colors.copy()
 for i in [1,2,3,5,6]:
  show('M',23,i,4,box=(455,439,726,689)).save(out/f'b{label}-{i}.png')
 for j,(h,f) in enumerate([(4,2),(32,10),(4,10),(32,2)]):
  colors.update(basecolors)
  if j>=2:colors.update(hair=(108,73,95,255),eye=(220,154,55,255),base=(216,157,120,255),shade=(171,113,91,255))
  show('F',h,f,box=(245,212,915,1260)).save(out/f'h{label}-{j}.png')
 colors.update(basecolors)
(out/'audit.json').write_text(json.dumps(result,indent=2))
print(result['staticMatches'],result['spriteDelta'],len(result['qMatches']))
