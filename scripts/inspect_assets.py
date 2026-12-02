"""Task 005: single-file metadata only. Run via run_inspection.py watchdog."""
import collections
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\resources.assets')
sys.path.insert(0, str(ROOT / 'scripts'))
from run_inspection import worker_handshake
OUT, unused_args = worker_handshake()
if unused_args:
    raise ValueError('Unexpected worker arguments')
GAME = str(SOURCE.parent.parent).lower()
opened = set()
blocked = []


def audit(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.abspath(os.fsdecode(args[0]))
        if path.lower().startswith(GAME + os.sep):
            mode, flags = args[1:3]
            if path.lower() != str(SOURCE).lower() or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
                blocked.append(path)
                raise PermissionError('Game file access outside read-only input whitelist')
            opened.add(path)
    if event in ('socket.connect', 'socket.getaddrinfo', 'subprocess.Popen', 'os.system'):
        raise PermissionError('Network and subprocess operations prohibited in inspection worker')


sys.addaudithook(audit)
import UnityPy
from UnityPy.helpers import TypeTreeHelper

# Use Python parser for inspectable error behavior; no optional type tree generator.
TypeTreeHelper.read_typetree_boost = False
assert UnityPy.__version__ == '1.25.4'
pattern = re.compile(r'appearance|hair|face|beard|battlecharacter|portrait|skincolor', re.I)


def save(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def main():
    started = time.monotonic()
    raw = SOURCE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    env = UnityPy.load(raw)  # No game folder as search root; never dereference external pointers.
    env.typetree_generator = None
    asset = env.file
    objects = asset.objects
    externals = [{'file_id': i + 1, 'path': x.path} for i, x in enumerate(asset.externals)]
    rows, refs, errors, scripts, fields = [], [], [], {}, []

    def reference(owner, field, fid, pid):
        target = objects.get(pid) if fid == 0 and pid else None
        refs.append({'source_path_id': owner, 'field': field, 'file_id': fid, 'path_id': pid,
                     'status': 'null' if not pid else ('local' if target else 'missing_local') if fid == 0 else 'external_not_loaded',
                     'target_type': target.type.name if target else None,
                     'external_path': externals[fid-1]['path'] if 0 < fid <= len(externals) else None})

    def walk(owner, value, path='', depth=0):
        if depth > 40:
            raise ValueError('Reference traversal depth exceeded')
        if isinstance(value, dict):
            if 'm_FileID' in value and 'm_PathID' in value:
                reference(owner, path, value['m_FileID'], value['m_PathID'])
            else:
                for key, item in value.items():
                    walk(owner, item, f'{path}.{key}' if path else key, depth+1)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                if isinstance(item, (dict, list)):
                    walk(owner, item, f'{path}[{index}]', depth+1)

    for obj in objects.values():
        if obj.type.name == 'MonoScript':
            try:
                d = obj.parse_as_dict()
                scripts[obj.path_id] = {k: d.get(k) for k in ('m_Name','m_ClassName','m_Namespace','m_AssemblyName')}
            except Exception as exc:
                errors.append({'path_id': obj.path_id, 'stage': 'script', 'error': str(exc)[:600]})

    for obj in objects.values():
        embedded = bool(obj.serialized_type and obj.serialized_type.node)
        row = {'path_id': obj.path_id, 'type': obj.type.name, 'byte_size': obj.byte_size,
               'embedded_type_tree': embedded, 'name': None}
        try:
            row['name'] = obj.peek_name()
        except Exception as exc:
            errors.append({'path_id': obj.path_id, 'stage': 'name', 'error': str(exc)[:600]})
        if obj.path_id in scripts:
            row['script'] = scripts[obj.path_id]
        if obj.type.name == 'MonoBehaviour':
            try:
                head = obj.parse_monobehaviour_head()
                ptr = head.m_Script
                row['script_pointer'] = {'file_id': ptr.m_FileID, 'path_id': ptr.m_PathID}
                row['script'] = scripts.get(ptr.m_PathID) if ptr.m_FileID == 0 else None
                reference(obj.path_id, 'm_Script', ptr.m_FileID, ptr.m_PathID)
                go = head.m_GameObject
                reference(obj.path_id, 'm_GameObject', go.m_FileID, go.m_PathID)
                row['custom_fields_status'] = 'embedded_tree_available' if embedded else 'blocked_missing_embedded_type_tree'
            except Exception as exc:
                errors.append({'path_id': obj.path_id, 'stage': 'behaviour_head', 'error': str(exc)[:600]})
        row['candidate'] = bool(pattern.search(str(row['name']) + str(row.get('script', ''))))
        if row['candidate'] and obj.type.name == 'MonoBehaviour' and not embedded:
            try:
                # Deliberate compatibility probe: fallback base header is not a custom schema.
                obj.parse_as_dict(check_read=True)
                row['custom_parse_probe'] = 'base_schema_consumed_object; custom_schema_still_unverified'
            except Exception as exc:
                row['custom_parse_probe'] = 'failed'
                errors.append({'path_id': obj.path_id, 'stage': 'custom_schema_probe', 'error': str(exc)[:600]})
        # Never decode images/audio. Small structural objects only; no full dictionaries saved.
        inspect_type = obj.type.name in ('GameObject','Transform','RectTransform','SpriteRenderer','Animator','AnimatorOverrideController')
        inspect_mb = obj.type.name == 'MonoBehaviour' and row['candidate'] and embedded
        if (inspect_type or inspect_mb) and obj.byte_size <= 2 * 1024 * 1024:
            try:
                data = obj.parse_as_dict()
                walk(obj.path_id, data)
                if row['candidate'] or not any(f['type'] == obj.type.name for f in fields):
                    fields.append({'path_id': obj.path_id, 'type': obj.type.name,
                        'scope': 'candidate_or_first_example_of_type',
                        'fields': [{'name': k, 'kind': type(v).__name__,
                        'count': len(v) if isinstance(v, (list,dict)) else None} for k,v in data.items()]})
            except Exception as exc:
                errors.append({'path_id': obj.path_id, 'stage': 'structure', 'error': str(exc)[:600]})
        rows.append(row)
    summary = {'input': str(SOURCE), 'size': len(raw), 'sha256': digest,
        'unity_version': asset.unity_version, 'embedded_type_tree_enabled': asset._enable_type_tree,
        'object_count': len(rows), 'types': dict(collections.Counter(r['type'] for r in rows)),
        'candidate_count': sum(r['candidate'] for r in rows), 'error_count': len(errors),
        'reference_count': len(refs), 'elapsed_seconds': time.monotonic()-started,
        'opened_game_files': sorted(opened), 'blocked_accesses': blocked,
        'python': sys.version, 'executable': sys.executable,
        'packages': {d.metadata['Name']: d.version for d in importlib.metadata.distributions()},
        'limitations': ['Only resources.assets loaded', 'No external pointer dereference',
            'Custom fields require embedded type tree', 'Reference inventory limited to selected structural types']}
    index = {r['path_id']: r for r in rows}
    focus_ids = {18776,5122,10950,9620,5170,17524}
    focused = {'note': 'Selected evidence, not a complete appearance-system graph',
        'objects': [r for r in rows if r['candidate']],
        'edges': [dict(r, source_name=index[r['source_path_id']]['name'],
            target_name=index.get(r['path_id'],{}).get('name') if r['file_id']==0 else None)
            for r in refs if r['source_path_id'] in focus_ids]}
    for name, data in [('summary.json',summary),('objects.json',rows),('references.json',refs),
                       ('appearance-evidence.json',focused),
                       ('externals.json',externals),('fields.json',fields),('errors.json',errors)]:
        save(name,data)
    print(json.dumps(summary,ensure_ascii=True),flush=True)


if __name__ == '__main__':
    main()
