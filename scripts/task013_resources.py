"""Read-only, bounded component probe. Uses installed UnityPy; no image export.

Schemas below are restricted to types verified in task013 metadata-expanded.
Every parsed custom object must consume its entire serialized payload.
"""
import hashlib
import json
import os
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
GAME = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
OUT = ROOT / 'reports/task013/resources'
if OUT.exists():
    raise FileExistsError(OUT)
ALLOWED = {str(GAME / n).lower() for n in ('resources.assets', 'globalgamemanagers.assets')}

def audit(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes, os.PathLike)):
        p = os.path.abspath(os.fsdecode(args[0])).lower()
        if p.startswith(str(GAME.parent).lower() + os.sep):
            if p not in ALLOWED or args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
                raise PermissionError(p)
    if event in ('socket.connect', 'socket.getaddrinfo', 'subprocess.Popen', 'os.system'):
        raise PermissionError(event)

sys.addaudithook(audit)
import UnityPy
from UnityPy.helpers import TypeTreeHelper
TypeTreeHelper.read_typetree_boost = False

class Cursor:
    def __init__(self, raw): self.raw, self.pos = raw, 0
    def read(self, fmt):
        v = struct.unpack_from('<' + fmt, self.raw, self.pos)
        self.pos += struct.calcsize('<' + fmt)
        return v[0] if len(v) == 1 else v
    def align(self): self.pos = (self.pos + 3) & ~3
    def string(self):
        n = self.read('i')
        assert 0 <= n <= len(self.raw) - self.pos
        s = self.raw[self.pos:self.pos+n].decode('utf-8')
        self.pos += n
        self.align()
        return s
    def ptr(self): return dict(zip(('file_id', 'path_id'), self.read('iq')))
    def ptrs(self):
        n = self.read('i')
        assert 0 <= n <= 1000
        return [self.ptr() for _ in range(n)]

raw = (GAME / 'resources.assets').read_bytes()
digest = hashlib.sha256(raw).hexdigest()
prior = json.loads((ROOT/'reports/task005/summary.json').read_text())
assert digest == prior['sha256'], 'R changed; do not reuse old IDs'
env = UnityPy.load(raw)
env.typetree_generator = None
asset = env.file
graw = (GAME/'globalgamemanagers.assets').read_bytes()
g = UnityPy.load(graw).file
mapping = json.loads((ROOT/'reports/task006/d8db201baf524edc8fec83ed2f5c16cd/mapping.json').read_text())
selected = [m for m in mapping if m['script']['class_name'] == 'Beard' or m['source']['path_id'] == 22136]
records = []
for m in selected:
    pid = m['source']['path_id']
    obj = asset.objects[pid]
    c = Cursor(obj.get_raw_data())
    data = {'m_GameObject': c.ptr(), 'm_Enabled': c.read('B')}
    c.align()
    data['m_Script'], data['m_Name'] = c.ptr(), c.string()
    assert data['m_Script']['file_id'] == 1
    script = g.objects[data['m_Script']['path_id']].parse_as_dict()
    cls = script['m_ClassName']
    assert cls == m['script']['class_name']
    if cls == 'Beard':
        data.update(ID=c.string(), Weight=c.read('f'), BattlePrefab=c.ptr(), PortraitSprite=c.ptr())
    elif cls == 'AppearanceManager':
        data.update(Hair=c.ptr(), Face=c.ptr(), WeaponAppaeranceUIs=c.ptrs(),
                    OffhandWeaponApperanceUIs=c.ptrs(), SkinColorBaseRenderers=c.ptrs(),
                    SkinColorShadeRenderers=c.ptrs(), Character=c.ptr())
    assert c.pos == len(c.raw), (pid, c.pos, len(c.raw))
    records.append({'file': 'resources.assets', 'path_id': pid, 'class': cls,
                    'consumed_bytes': c.pos, 'object_bytes': len(c.raw), 'fields': data})

def target(ptr):
    if not ptr['path_id']: return {'status': 'null'}
    if ptr['file_id']: return {'status': 'external', **ptr}
    o = asset.objects[ptr['path_id']]
    return {'file': 'resources.assets', 'path_id': o.path_id, 'type': o.type.name, 'name': o.peek_name()}

for rec in records:
    rec['targets'] = {k: target(v) if isinstance(v, dict) else [target(p) for p in v]
                      for k, v in rec['fields'].items() if isinstance(v, (dict, list))}
sprites = []
for rec in records:
    if rec['class'] != 'Beard': continue
    ptr = rec['fields']['PortraitSprite']
    if ptr['file_id'] == 0 and ptr['path_id']:
        obj = asset.objects[ptr['path_id']]
        d = obj.parse_as_dict()
        sprites.append({'file':'resources.assets','path_id':obj.path_id,'data':d})
OUT.mkdir(parents=True)
def save(name, data):
    (OUT/name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=lambda v: {'bytes_hex': bytes(v).hex()}), encoding='utf-8')
save('components.json', records)
save('beard-sprites.json', sprites)
save('sources.json', {'resources.assets': digest, 'globalgamemanagers.assets': hashlib.sha256(graw).hexdigest(),
                     'resources_matches_task005': True, 'externals': [x.path for x in asset.externals],
                     'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                     'schema_basis':'metadata-expanded/types.json; full byte consumption and current MonoScript identity checks',
                     'limitations':'Only Beard and R:22136 custom fields; no runtime validation, texture decoding or external pointer dereference'})
print(json.dumps({'components': len(records), 'portrait_sprites':len(sprites), 'output':str(OUT)}))
