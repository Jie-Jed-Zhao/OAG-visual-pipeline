"""Task 006: one new Unity input plus the immutable Task 005 metadata baseline."""
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'reports/task005'
DATA = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
SOURCE = DATA/'globalgamemanagers.assets'
SRC = 'resources.assets'
DST = 'globalgamemanagers.assets'
FOCUS = re.compile(r'appearance|hair|face|beard|battlecharacter|portrait|spritescriptableobject|spriteskin', re.I)


def identity(file, path_id):
    return {'file': file, 'path_id': path_id}


def resolve_script(ref, externals, target_objects, scripts):
    """FileID belongs to resources.assets; never resolve by PathID alone."""
    fid, pid = ref['file_id'], ref['path_id']
    result = {'source': identity(SRC, ref['source_path_id']), 'field':ref['field'],
              'file_id':fid, 'target':None, 'status':None, 'script':None}
    if pid == 0:
        result['status'] = 'null_pointer'
        return result
    if fid == 0:
        target_file = SRC
    elif fid in externals:
        target_file = externals[fid]
    else:
        result['status'] = 'invalid_file_id'
        return result
    result['target'] = identity(target_file,pid)
    if target_file != DST:
        result['status'] = 'target_file_not_loaded'
    elif pid not in target_objects:
        result['status'] = 'missing_target_path_id'
    elif target_objects[pid] != 'MonoScript':
        result['status'] = 'target_not_monoscript'
    elif pid not in scripts:
        result['status'] = 'script_parse_failed'
    else:
        result['status'] = 'matched'
        result['script'] = scripts[pid]
    return result


def main():
    sys.path.insert(0,str(ROOT/'scripts'))
    from run_inspection import worker_handshake, write_json
    out, rest = worker_handshake()
    if rest:
        raise ValueError('Unexpected worker arguments')
    opened, blocked = set(), []
    game = os.path.normcase(str(DATA.parent)) + os.sep
    allowed = os.path.normcase(str(SOURCE))
    def audit(event,args):
        if event == 'open' and isinstance(args[0],(str,bytes,os.PathLike)):
            path = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
            if path.startswith(game):
                if path != allowed or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):
                    blocked.append(path)
                    raise PermissionError('Only globalgamemanagers.assets may be opened read-only')
                opened.add(path)
        if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):
            raise PermissionError('Network/subprocess prohibited in worker')
    sys.addaudithook(audit)
    import UnityPy
    from UnityPy.helpers import TypeTreeHelper
    assert UnityPy.__version__ == '1.25.4'
    TypeTreeHelper.read_typetree_boost = False
    hashes = {}
    def baseline(name):
        raw = (BASE/name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw.decode('utf-8-sig'))
    old = baseline('summary.json')
    rows = baseline('objects.json')
    refs = baseline('references.json')
    external_rows = baseline('externals.json')
    externals = {r['file_id']:r['path'] for r in external_rows}
    index = {r['path_id']:r for r in rows}
    raw = SOURCE.read_bytes()
    env = UnityPy.load(raw)
    env.typetree_generator = None
    asset = env.file
    types = {pid:obj.type.name for pid,obj in asset.objects.items()}
    scripts, errors = {}, []
    for pid,obj in asset.objects.items():
        if obj.type.name != 'MonoScript':
            continue
        try:
            d = obj.parse_as_dict()
            scripts[pid] = {'identity':identity(DST,pid), 'type':'MonoScript',
                'class_name':d.get('m_ClassName'),'namespace':d.get('m_Namespace'),
                'assembly_name':d.get('m_AssemblyName'),'name':d.get('m_Name')}
        except Exception as exc:
            errors.append({'identity':identity(DST,pid),'error':str(exc)[:600]})
    mappings = [resolve_script(r,externals,types,scripts) for r in refs
                if r['field']=='m_Script' and index[r['source_path_id']]['type']=='MonoBehaviour']
    by_script = collections.defaultdict(list)
    by_instance = {}
    for m in mappings:
        m['instance_name'] = index[m['source']['path_id']]['name']
        if m['status']=='matched':
            by_script[m['target']['path_id']].append(m['source']['path_id'])
            by_instance[m['source']['path_id']] = m['script']
    relevant = [dict(s,known_resource_instances=by_script[pid],instance_count=len(by_script[pid]))
                for pid,s in scripts.items() if
                (s['assembly_name']=='Assembly-CSharp.dll' and FOCUS.search(s['class_name'] or '')) or
                (s['class_name']=='SpriteSkin' and s['namespace']=='UnityEngine.U2D.Animation')]
    outgoing = collections.defaultdict(list)
    for r in refs:
        outgoing[r['source_path_id']].append(r)
    def local_target(pid,field):
        return next((r['path_id'] for r in outgoing[pid] if r['field']==field and r['file_id']==0 and r['path_id']),None)
    def components(go):
        return [r['path_id'] for r in outgoing[go] if r['field'].startswith('m_Component[') and r['file_id']==0 and r['path_id']]
    def describe(pid):
        row = index.get(pid,{})
        return {'identity':identity(SRC,pid),'type':row.get('type'),'name':row.get('name'),
                'script_class':by_instance.get(pid,{}).get('class_name')}
    contexts, chosen = [], set()
    for s in relevant:
        for pid in s['known_resource_instances']:
            chosen.add(pid)
            go = local_target(pid,'m_GameObject')
            context = {'instance':describe(pid),'game_object':describe(go) if go else None,'ancestors':[], 'components':[]}
            if go:
                comps = components(go)
                context['components'] = [describe(x) for x in comps]
                chosen.update([go,*comps])
                transform = next((x for x in comps if index.get(x,{}).get('type') in ('Transform','RectTransform')),None)
                seen = set()
                while transform and transform not in seen and len(context['ancestors'])<8:
                    seen.add(transform)
                    parent = local_target(transform,'m_Father')
                    if not parent:
                        break
                    parent_go = local_target(parent,'m_GameObject')
                    context['ancestors'].append({'transform':identity(SRC,parent),'game_object':describe(parent_go) if parent_go else None})
                    chosen.add(parent)
                    if parent_go:
                        chosen.update([parent_go,*components(parent_go)])
                    transform = parent
            contexts.append(context)
    # Keep every recorded outgoing edge of chosen nodes, including unresolved externals.
    graph_edges = []
    graph_nodes = set(chosen)
    for pid in sorted(chosen):
        for r in outgoing[pid]:
            target_file = SRC if r['file_id']==0 else externals.get(r['file_id'])
            graph_edges.append({'source':identity(SRC,pid),'field':r['field'],'file_id':r['file_id'],
                'target':identity(target_file,r['path_id']), 'status':r['status'] if r['file_id']==0 else
                ('matched_script' if r['field']=='m_Script' and target_file==DST and r['path_id'] in scripts else 'external_not_loaded')})
            if r['file_id']==0 and r['path_id'] in index:
                graph_nodes.add(r['path_id'])
    # Inspect only already-recorded Transform/component references under known roots.
    rigs = []
    for context in contexts:
        if context['instance']['script_class'] != 'AppearanceManager' or not context['game_object']:
            continue
        root_go = context['game_object']['identity']['path_id']
        transforms = [pid for pid in components(root_go) if index[pid]['type'] in ('Transform','RectTransform')]
        pending, visited, renderers = list(transforms), set(), []
        while pending:
            tid = pending.pop()
            if tid in visited:
                continue
            visited.add(tid)
            chosen.add(tid)
            go = local_target(tid,'m_GameObject')
            if go:
                comps = components(go)
                for comp in comps:
                    if index[comp]['type']=='SpriteRenderer':
                        sprite_refs = [r for r in outgoing[comp] if r['field']=='m_Sprite']
                        renderers.append({'game_object':describe(go), 'renderer':identity(SRC,comp),
                            'sprite_skin_components':[identity(SRC,x) for x in comps if by_instance.get(x,{}).get('class_name')=='SpriteSkin'],
                            'sprite_references':[{'file_id':r['file_id'],'path_id':r['path_id'],
                                'target_file':SRC if r['file_id']==0 else externals.get(r['file_id']),
                                'name':index.get(r['path_id'],{}).get('name') if r['file_id']==0 else None,
                                'status':r['status']} for r in sprite_refs]})
            pending.extend(r['path_id'] for r in outgoing[tid] if r['field'].startswith('m_Children[')
                and r['file_id']==0 and r['path_id'] in index and index[r['path_id']]['type'] in ('Transform','RectTransform'))
        rigs.append({'root':context['game_object'],'root_components':context['components'],
                     'transform_count':len(visited),'sprite_renderer_count':len(renderers),'renderers':renderers})
    counts = dict(collections.Counter(m['status'] for m in mappings))
    counts.setdefault('matched',0)
    summary = {'input':str(SOURCE),'size':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
        'unity_version':asset.unity_version,'UnityPy':UnityPy.__version__,'python':sys.version,
        'object_types':dict(collections.Counter(types.values())), 'embedded_type_tree_enabled':asset._enable_type_tree,
        'monoscript_count':sum(t=='MonoScript' for t in types.values()),'parsed_monoscripts':len(scripts),
        'baseline_input_sha256':old['sha256'],'baseline_report_hashes':hashes,
        'mapping_count':len(mappings),'mapping_status_counts':counts,
        'unmatched_count':len(mappings)-counts['matched'],
        'match_rate':counts.get('matched',0)/len(mappings) if mappings else None,
        'beard_18776':next((m for m in mappings if m['source']['path_id']==18776),None),
        'target_2862_type':types.get(2862),'target_2862_script':scripts.get(2862),
        'opened_game_files':sorted(opened),'blocked_accesses':blocked,
        'source_externals':external_rows,'target_externals':[{'file_id':i+1,'path':x.path} for i,x in enumerate(asset.externals)],
        'baseline_unchanged':all(hashlib.sha256((BASE/name).read_bytes()).hexdigest()==digest for name,digest in hashes.items()),
        'limitations':['resources.assets instance coverage only, not whole-game coverage',
            'No DLL read or custom type tree generation','Graph uses Task 005 structural references, not custom fields',
            'Ancestor traversal capped at 8; child nodes may be boundary-only; no inferred edges']}
    for name,value in [('summary.json',summary),('monoscripts.json',list(scripts.values())),
        ('mapping.json',mappings),('appearance.json',{'types':relevant,'contexts':contexts,'rigs':rigs}),
        ('local-graph.json',{'nodes':[describe(pid) for pid in sorted(graph_nodes)],'edges':graph_edges,
            'script_nodes':[s for s in scripts.values() if s['identity']['path_id'] in by_script]}),('errors.json',errors)]:
        write_json(out/name,value)
    print(json.dumps({'mapping_count':len(mappings),'statuses':counts,'monoscripts':len(scripts),
                     'relevant_types':[(s['class_name'],s['instance_count']) for s in relevant]},ensure_ascii=True))


if __name__=='__main__':
    main()
