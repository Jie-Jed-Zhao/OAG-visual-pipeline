"""Locate a bounded set of native appearance instances outside resources.assets.
No resource mutation or texture decoding. Refuse existing output directory.
"""
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import gc

ROOT = Path(__file__).resolve().parents[1]
GAME = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
OUT = ROOT/'reports/task013/containers'
if OUT.exists(): raise FileExistsError(OUT)
NAMES = ['sharedassets0.assets','sharedassets1.assets','sharedassets2.assets','level1','level2','level3']
def audit(event, args):
    if event == 'open' and isinstance(args[0], (str,bytes,os.PathLike)):
        p = Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(GAME.parent).lower()+os.sep):
            if p.parent != GAME or p.name not in NAMES or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC): raise PermissionError(str(p))
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'): raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy
from UnityPy.helpers import TypeTreeHelper
TypeTreeHelper.read_typetree_boost = False
types = {t['name']:t for t in json.loads((ROOT/'reports/task013/metadata-expanded/types.json').read_text(encoding='utf-8-sig'))}
scripts = {s['identity']['path_id']:s['class_name'] for s in json.loads((ROOT/'reports/task006/d8db201baf524edc8fec83ed2f5c16cd/monoscripts.json').read_text())}
WANTED = {'Hair','Beard','PortraitUI','HairDatabase','FaceDatabase'}
class Cursor:
    def __init__(self,b): self.b,self.p=b,0
    def read(self,fmt):
        v=struct.unpack_from('<'+fmt,self.b,self.p); self.p+=struct.calcsize('<'+fmt)
        return v[0] if len(v)==1 else v
    def align(self): self.p=(self.p+3)&~3
    def string(self):
        n=self.read('i'); assert 0<=n<=len(self.b)-self.p
        v=self.b[self.p:self.p+n].decode();self.p+=n;self.align();return v
    def ptr(self): return dict(zip(('file_id','path_id'),self.read('iq')))
    def field(self,t):
        if t=='String':return self.string()
        if t=='Single':return self.read('f')
        if t=='Boolean':v=bool(self.read('B'));self.align();return v
        if t=='HairGenderStates':return self.read('i')
        if t.startswith('System.Collections.Generic.List'):
            n=self.read('i');assert 0<=n<=1000;return [self.ptr() for _ in range(n)]
        return self.ptr()
records=[]; sources=[]; errors=[]; details=[]
for name in NAMES:
    raw=(GAME/name).read_bytes(); env=UnityPy.load(raw);env.typetree_generator=None;a=env.file
    externals=[x.path for x in a.externals]
    sources.append({'file':name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'externals':externals})
    def target(p):
        if p['path_id']==0:return {'status':'null'}
        f= p['file_id']; container=name if f==0 else externals[f-1].replace('\\','/').split('/')[-1]
        result={'file':container,'path_id':p['path_id']}
        if f==0:
            o=a.objects[p['path_id']];result.update(type=o.type.name,name=o.peek_name())
        return result
    for o in a.objects.values():
        if o.type.name!='MonoBehaviour':continue
        head=o.parse_monobehaviour_head();s=head.m_Script
        if not (0<s.m_FileID<=len(externals) and externals[s.m_FileID-1].replace('\\','/').split('/')[-1]=='globalgamemanagers.assets'):continue
        cls=scripts.get(s.m_PathID)
        if cls not in WANTED:continue
        c=Cursor(o.get_raw_data()); d={'m_GameObject':c.ptr(),'m_Enabled':c.read('B')};c.align();d.update(m_Script=c.ptr(),m_Name=c.string())
        try:
            if types[cls]['baseType']=='BaseScriptableObject':d['ID']=c.string()
            for f in types[cls]['fields']:
                if f['attributes']=='Public':d[f['name']]=c.field(f['type'])
            assert c.p==len(c.b),(c.p,len(c.b))
            targets={k:target(v) if isinstance(v,dict) else [target(p) for p in v] for k,v in d.items() if isinstance(v,(dict,list))}
            records.append({'file':name,'path_id':o.path_id,'class':cls,'fields':d,'targets':targets,'consumed_bytes':c.p,'object_bytes':len(c.b)})
            # Keep small, concrete structures for first non-null beard and first portrait UI.
            chosen=[]
            if cls=='Beard' and not any(x['kind']=='beard_sprite' for x in details):chosen=[('beard_sprite',d['PortraitSprite']),('beard_prefab',d['BattlePrefab'])]
            if cls=='PortraitUI' and not any(x['kind']=='portrait_image' for x in details):chosen=[('portrait_image',d['PortraitBeard']),('portrait_root',d['m_GameObject'])]
            for kind,p in chosen:
                if p['file_id']==0 and p['path_id']:
                    obj=a.objects[p['path_id']]
                    details.append({'kind':kind,**target(p),'data':obj.parse_as_dict() if obj.type.name!='MonoBehaviour' else {'raw_bytes':obj.get_raw_data().hex()}})
        except Exception as ex:errors.append({'file':name,'path_id':o.path_id,'class':cls,'error':str(ex)})
    print(name,len(records),len(errors),flush=True)
    if WANTED <= {r['class'] for r in records}: break
    del env,a,raw;gc.collect()
OUT.mkdir(parents=True)
for filename,value in [('instances.json',records),('sources.json',sources),('errors.json',errors),('sample-structures.json',details)]:
    (OUT/filename).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=lambda v:{'bytes_hex':bytes(v).hex()}),encoding='utf-8')
