"""Synthetic file-local ID tests plus read-only checks of a Task 006 report."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_crossfile import resolve_script, SRC, DST, ROOT


def main():
    out = Path(sys.argv[1]).resolve()
    if out.parent != (ROOT/'reports/task006').resolve():
        raise ValueError('Expected Task 006 run directory')
    r = {'file_id':1,'path_id':2862,'source_path_id':18776,'field':'m_Script'}
    script = {'class_name':'Beard'}
    checks = {}
    def check(name, value):
        checks[name] = bool(value)
        assert value, name
    types = {2862:'MonoScript',100:'Material'}
    scripts = {2862:script}
    cases = [
        ('matched',r,{1:DST},'matched'),
        ('same_path_id_other_file',r,{1:'sharedassets0.assets'},'target_file_not_loaded'),
        ('local_id_collision',dict(r,file_id=0),{1:DST},'target_file_not_loaded'),
        ('file_id_is_source_local',dict(r,file_id=2),{1:'other.assets',2:DST},'matched'),
        ('invalid_file_id',dict(r,file_id=9),{1:DST},'invalid_file_id'),
        ('null',dict(r,path_id=0),{1:DST},'null_pointer'),
        ('missing_target',dict(r,path_id=999),{1:DST},'missing_target_path_id'),
        ('wrong_type',dict(r,path_id=100),{1:DST},'target_not_monoscript'),
    ]
    for name,ref,external,status in cases:
        check(name,resolve_script(ref,external,types,scripts)['status']==status)
    check('parse_failure_preserved',resolve_script(r,{1:DST},types,{})['status']=='script_parse_failed')
    def read(name): return json.loads((out/name).read_text(encoding='utf-8'))
    summary, mappings, appearance, graph, monitor = [read(n) for n in
        ('summary.json','mapping.json','appearance.json','local-graph.json','monitor.json')]
    check('monitor_success',monitor['reports_complete'] and monitor['worker_exit_code']==0 and monitor['exit_code']==0)
    check('coverage',len(mappings)==4247 and summary['mapping_count']==4247 and summary['unmatched_count']==0)
    check('unique_sources',len({(m['source']['file'],m['source']['path_id']) for m in mappings})==4247)
    scripts_by_id={s['identity']['path_id']:s for s in read('monoscripts.json')}
    check('all_matches_exact',all(m['target']['file']==DST and m['script']==scripts_by_id[m['target']['path_id']] for m in mappings))
    check('beard',summary['beard_18776']['script']['class_name']=='Beard' and summary['target_2862_type']=='MonoScript')
    check('single_input',len(summary['opened_game_files'])==1 and summary['opened_game_files'][0].endswith('globalgamemanagers.assets') and not summary['blocked_accesses'])
    check('baseline_hashes',all(hashlib.sha256((ROOT/'reports/task005'/name).read_bytes()).hexdigest()==digest
        for name,digest in summary['baseline_report_hashes'].items()))
    original_refs=json.loads((ROOT/'reports/task005/references.json').read_text())
    ref_keys={(r['source_path_id'],r['field'],r['file_id'],r['path_id']) for r in original_refs}
    check('graph_edges_have_baseline_evidence',all((e['source']['path_id'],e['field'],e['file_id'],e['target']['path_id']) in ref_keys for e in graph['edges']))
    check('rig_count',len(appearance['rigs'])==8)
    check('rig_component_coexistence',all({'BattleCharacter','AppearanceManager'} <= {c['script_class'] for c in rig['root_components']}
        and any(c['type']=='Animator' for c in rig['root_components']) for rig in appearance['rigs']))
    check('report_hashes',all(hashlib.sha256((out/name).read_bytes()).hexdigest()==digest for name,digest in monitor['report_hashes'].items()))
    report={'checks':checks,'passed':all(checks.values()),'count':len(checks),
            'note':'Synthetic resolver cases do not access game files; report checks read metadata only'}
    (out/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__': main()
