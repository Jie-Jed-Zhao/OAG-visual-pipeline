"""Task043 offline tools. Use project Python -B from repository root."""
from pathlib import Path
import re,sys
if not __debug__:raise RuntimeError('Assertions required')
home=Path(__file__).resolve().parent
def src(n):return (home/('task'+n+'.py')).read_text('utf-8-sig')
# Reuse the historical reader, never run its production or review entrypoint.
def init():
 q=src('032_base').split('if __name__==')[0]
 q=q.replace("artifacts/task032","artifacts/task043")
 q=q.split('def femaleBattle')[0]
 exec(q,globals())
def setup(run):
 global out,cp,proof,arch,am,ab,role
 assert re.fullmatch('r[0-9]+',run)
 init()
 out=out/run
 proof=read('reports/checkpoint013/evidence.json')
 cp=root/'artifacts/task040/package'
 arch=rows['S1:44426'];ab=trees[arch['roots'][0]];am=inv['managers'][arch['roots'][0]]
 role=next(v for _,v in roster(files,'autosave') if v['recruited'] and v['CharacterClass']=='S1:44426')
 assert role['Gender']==1 and not role['CustomPortraitID'] and not role['UserPortraitFilePath']
def snapshot():
 backups=root/'artifacts/task029/installation/original'
 for p,table in [(game,'originalSHA256'),(backups,'originalSHA256'),(cp,'jointSHA256')]:verify(p,proof[table])
 return {n:digest(folder/(n+'.save')) for n in ('111','autosave')}
def dump(path,v):
 with path.open('x',encoding='utf8') as f:json.dump(v,f,indent=1,ensure_ascii=False)
def survey():
 out.mkdir()
 dump(out/'start.json',snapshot())
 classes={k:r for k,r in rows.items() if r['category']=='Class'}
 table={};seen=collections.defaultdict(list)
 for k,r in classes.items():
  b=o(k).get_raw_data();refs=[]
  ext=[k.split(':')[0]]+[{v.name.split('.')[0]:a for a,v in orig.items()}.get(Path(x.path).stem) for x in o(k).assets_file.externals]
  for pos in range(32,len(b)-11,4):
   f,p=struct.unpack_from('<iq',b,pos)
   if 0<=f<len(ext) and f'{ext[f]}:{p}' in classes:refs.append([pos,classes[f'{ext[f]}:{p}']['name']])
  item=table[r['name']]=dict(id=k,helmet=r['helmet'],classPointers=refs)
  for g,a in zip('MF',r['roots']):
   tree=trees[a];m=inv['managers'][a];groups=collections.defaultdict(list)
   for u,v in tree['renderers'].items():
    if v in tree['parts']['body']:
     groups[tree['paths'][u].split('/')[1]].append([u,v])
   item[g]=dict(slots=r[g],root=a,name=tree['name'],groups=groups,body=len(tree['parts']['body']),skin=tree['skinned'],weapons=m['weapons'],mounts=m['mounts'])
   for v in tree['parts']['body']+[i for i in r[g] if i]:seen[v].append([r['name'],g])
 dump(out/'inventory.json',table)
 print('classes',len(table),'repeated',sum(len(v)>1 for v in seen.values()),'edges',[(k,v['classPointers']) for k,v in table.items() if v['classPointers']])
 print(role,am)
 for u,v in ab['renderers'].items():
  print(u,v,ab['paths'][u].split('/')[-1],o(v).peek_name() if v else '-',o(u).read().m_SortingOrder)
 print('weapon',o(role['weapon']).peek_name(),len(o(role['weapon']).get_raw_data()))
 for n in ('111','autosave'):
  dump(out/(n+'.json'),[r for _,r in roster(files,n) if r['recruited']])
 use(cp)
 sheet=Image.new('RGB',(1200,1000),'#455061')
 for i,k in enumerate([k for k in arch['M'] if k]+ab['parts']['body']):
  im=get(k)[0];t=im.crop(im.getbbox());t.thumbnail((149,136))
  x=i%8*150;y=i//8*165;sheet.paste(t,(x,y+22),t)
  ImageDraw.Draw(sheet).text((x,y),k+' '+str(im.size))
  if not i:im.save(out/'cloth.png')
 sheet.save(out/'map.png')
if __name__=='__main__':
 setup(sys.argv[1]);survey()
