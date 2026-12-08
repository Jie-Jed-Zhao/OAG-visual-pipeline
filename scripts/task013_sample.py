"""Capture atlas and hierarchy evidence for the single Beard01 sample."""
import hashlib
import json
from pathlib import Path
import sys
import os
ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\sharedassets2.assets')
OUT=ROOT/'reports/task013/sample.json'
if OUT.exists():raise FileExistsError(OUT)
def audit(event,args):
    if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(SOURCE.parent.parent).lower()+os.sep):
            if p!=SOURCE or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):raise PermissionError(str(p))
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy
from UnityPy.helpers import TypeTreeHelper
TypeTreeHelper.read_typetree_boost=False
raw=SOURCE.read_bytes(); a=UnityPy.load(raw).file
objects=[]; seen=set()
def capture(pid,depth=0):
    if not pid or pid in seen or depth>8:return
    seen.add(pid);o=a.objects[pid]
    if o.type.name=='MonoBehaviour':
        h=o.parse_monobehaviour_head()
        d={'m_GameObject':{'m_FileID':h.m_GameObject.m_FileID,'m_PathID':h.m_GameObject.m_PathID},
           'm_Script':{'m_FileID':h.m_Script.m_FileID,'m_PathID':h.m_Script.m_PathID}}
    else:d=o.parse_as_dict()
    objects.append({'file':SOURCE.name,'path_id':pid,'type':o.type.name,'data':d})
    if o.type.name=='GameObject':
        for c in d['m_Component']:
            p=c['component']
            if p['m_FileID']==0:capture(p['m_PathID'],depth+1)
    if o.type.name in ('Transform','RectTransform'):
        for p in d['m_Children']:
            if p['m_FileID']==0:
                child=a.objects[p['m_PathID']].parse_as_dict();capture(child['m_GameObject']['m_PathID'],depth+1)
capture(2769) # Beard_01 battle prefab
capture(3282) # first PortraitUI root, full local hierarchy
atlas=a.objects[7012].parse_as_dict()
sprite=a.objects[1422].parse_as_dict()
matched=[item for item in atlas['m_RenderDataMap'] if item[0]==sprite['m_RenderDataKey']]
assert len(matched)==1
textures=[]
for key in ('texture','alphaTexture'):
    p=matched[0][1][key]
    if p['m_FileID']==0 and p['m_PathID']:
        o=a.objects[p['m_PathID']];d=o.parse_as_dict()
        # Strip any inline pixels; this evidence is metadata only.
        d.pop('image data',None)
        textures.append({'path_id':o.path_id,'data':d})
result={'source':str(SOURCE),'sha256':hashlib.sha256(raw).hexdigest(),'atlas':{'path_id':7012,'name':atlas['m_Name'],'beard01_render_data':matched},'textures':textures,'objects':objects}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=lambda v:{'bytes_hex':bytes(v).hex()}),encoding='utf-8')
print('objects',len(objects),'atlas',result['atlas'],'textures',[(x['path_id'],x['data'].get('m_Name')) for x in textures])
