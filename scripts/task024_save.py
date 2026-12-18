from pathlib import Path
import json
folder=Path.home()/'AppData/LocalLow/TheGreenGuy/Our Adventuring Guild'
import struct,io,hashlib
if not __debug__:raise RuntimeError('Assertions required')
def parse(data):
 f=io.BytesIO(data);records={};schemas={}
 def unpack(fmt):
  return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))[0]
 def i():return unpack('i')
 def byte():return unpack('B')
 def string():
  n=0
  for shift in range(0,35,7):
   v=byte();n|=(v&127)<<shift
   if v<128:return f.read(n).decode()
  raise ValueError()
 def typ(t):
  if t in (0,7):return byte()
  if t==3:return string()
  if t==4:return (string(),i())
  assert t in (1,2,5,6)
 def value(t=2,info=None):
  if t==0:return unpack({1:'?',2:'B',6:'d',7:'h',8:'i',9:'q',10:'b',11:'f',12:'q',13:'Q',14:'H',15:'I',16:'Q'}[info])
  tag=byte()
  if tag==9:return ('ref',i())
  if tag==10:return None
  if tag==8:return value(0,byte())
  if tag==12:i();string();return value()
  if tag in (13,14):return ('null',byte() if tag==13 else i())
  k=i()
  if tag==6:obj=string()
  elif tag in (1,4,5):
   if tag==1:name,fields=schemas[i()]
   else:
    name=string();names=[string() for _ in range(i())];types=[byte() for _ in names]
    fields=[(n,t,typ(t)) for n,t in zip(names,types)]
    if tag==5:i()
    schemas[k]=name,fields
   obj={'_type':name,**{n:value(t,a) for n,t,a in fields}}
  elif tag in (7,15,16,17):
   if tag==7:
    shape=byte();assert i()==1 and shape in (0,1,2)
    length=i();t=byte();a=typ(t)
   else:length=i();t=0 if tag==15 else 2;a=typ(t)
   obj=[]
   while len(obj)<length:
    item=value(t,a)
    if isinstance(item,tuple) and item[0]=='null':obj.extend([None]*item[1])
    else:obj.append(item)
  else:raise ValueError((tag,f.tell()))
  records[k]=obj
  return ('ref',k)
 assert byte()==0 and i()==1
 f.read(12)
 while f.tell()<len(data)-1:value()
 assert byte()==11 and f.tell()==len(data)
 def get(x):
  if isinstance(x,tuple):x=records[x[1]]
  if isinstance(x,dict) and '_items' in x:return get(x['_items'])[:x['_size']]
  if isinstance(x,dict) and 'value__' in x:return x['value__']
  if isinstance(x,list):return [get(v) for v in x]
  return x
 return records,get
root=Path(__file__).resolve().parents[1] if __file__!='<stdin>' else Path.cwd()
def read(p):return json.loads((root/p).read_text('utf8'))
inv=read('reports/task023/inventory.json')
game=Path(read('reports/task020/deployment-proposal.json')['target']).parent
def loadfiles():
 import UnityPy
 files={}
 for prefix,n in [('R','resources.assets'),('S1','sharedassets1.assets'),('S2','sharedassets2.assets')]:
  b=(game/n).read_bytes();assert hashlib.sha256(b).hexdigest()==inv['hashes'][n]
  files[prefix]=UnityPy.load(b).file
 return files
def obj(files,k):
 a,i=k.split(':');return files[a].objects[int(i)]
def roster(files,slot='111'):
 if not (slot.isdecimal() or slot in ('autosave','task020test')):raise ValueError('Unknown slot format')
 data=(folder/(slot+'.save')).read_bytes()
 a,get=parse(data)
 ids={}
 for k in list(inv['rows'])+inv['weaponObjects']:
  if k=='S2:11439':continue
  b=obj(files,k).get_raw_data()
  p=32+((struct.unpack_from('<i',b,28)[0]+3)//4)*4
  ids[b[p+4:p+40].decode()]=k
 for i,x in a.items():
  if isinstance(x,dict) and x['_type']=='SaveDataCharacter':
   d=dict(recruited=get(x["ID"]) in get(get(a[1]["SaveDataHubScene"])["RecruitedCharacters"]))
   d.update({k:get(x[k]) for k in 'Gender Hair Beard HairColor SkinColor EyeColor Face FaceExtras CharacterClass CustomPortraitID UserPortraitFilePath DaysHired'.split()})
   for k in ['CustomPortraitID','UserPortraitFilePath']:d[k]=bool(d[k])
   for k in ['Hair','Beard','Face','CharacterClass']:d[k]=ids.get(d[k],'?')
   d['FaceExtras']=[ids.get(v,'?') for v in d['FaceExtras']]
   w=get(x['EquippedWeapon'])
   d['weapon']=ids.get(get(w['ID']),'?') if w else None
   yield i,d

if __name__=='__main__':
 import sys
 files=loadfiles()
 for i,d in roster(files,sys.argv[1] if len(sys.argv)>1 else '111'):
  print(i,d['recruited'],d['Gender'],*[obj(files,k).peek_name() if k and k!='?' else k for k in (d[x] for x in ('CharacterClass','Hair','Face','Beard','weapon'))],d['FaceExtras'],d['SkinColor'])
